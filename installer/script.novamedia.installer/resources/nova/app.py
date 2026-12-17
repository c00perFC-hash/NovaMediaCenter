"""Kodi-facing installer and Estuary dashboard."""
import json
import logging
import shutil
import sys
import zipfile
from logging.handlers import RotatingFileHandler
from pathlib import Path
import time

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

from .bundle import SKIN
from .edition import (SKIN_SETTING, acquire_skin, architecture, install_complete,
                      kodi_snapshot, setting)
from . import intro
from .personal import PersonalSources, video_entries
from .state import Profile, read_json, write_json
from .updates import release, verify_release

TITLE = "NovaMediaCenter"
REPOSITORY = "repository.novamedia"
OFFICIAL = "repository.xbmc.org"
KODINERDS = "repository.kodinerds"
TMDB = "plugin.video.themoviedb.helper"
LANGUAGE = "locale.language"
RESOURCES = Path(__file__).resolve().parents[1]
WINDOWS = {
    "home": "ActivateWindow(Home)",
    "video_addons": "ActivateWindow(Videos,addons://sources/video/,return)",
    "files": "ActivateWindow(Videos,sources://video/,return)",
    "favourites": "ActivateWindow(FavouritesBrowser)",
}


def rpc(method, **params):
    response = json.loads(xbmc.executeJSONRPC(json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": method, "params": params,
    })))
    if "error" in response:
        raise RuntimeError(f"{method}: Kodi-Fehler {response['error']['code']}")
    return response["result"]


def installed(addon_id):
    return xbmc.getCondVisibility(f"System.AddonIsEnabled({addon_id})")


def repository_window(addon_id):
    xbmc.executebuiltin(f"ActivateWindow(AddonBrowser,addons://{addon_id}/,return)")


class Installer:
    def __init__(self):
        addon = xbmcaddon.Addon()
        self.version = addon.getAddonInfo("version")
        self.root = addon.getAddonInfo("path")
        self.config = read_json(RESOURCES / "omega.json")
        self.catalog = read_json(RESOURCES / "catalog.json")
        self.profile = Profile(
            xbmcvfs.translatePath(addon.getAddonInfo("profile")),
            [entry["key"] for entry in self.catalog],
        )
        self.dialog = xbmcgui.Dialog()
        self.log = logging.getLogger("novamedia")
        self.log.setLevel(logging.INFO)
        self.log.propagate = False

    def start_log(self):
        self.profile.path.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            self.profile.path / "installer.log", maxBytes=256_000,
            backupCount=2, encoding="utf-8",
        )
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        self.log.addHandler(handler)
        return handler

    def message(self, text):
        self.dialog.ok(TITLE, text)

    def platform(self):
        version = rpc("Application.GetProperties", properties=["version"])["version"]
        if xbmc.getCondVisibility("System.Platform.Android"):
            return version, "Android / Fire OS"
        if xbmc.getCondVisibility("System.Platform.Windows"):
            return version, "Windows"
        return version, None

    def compatible(self, explain=False):
        version, platform = self.platform()
        required_major = self.config["kodi_major"]
        valid = version["major"] == required_major and platform is not None
        if explain or not valid:
            os_name = platform or "Nicht unterstütztes Betriebssystem"
            if valid:
                status = "Unterstützte Plattform"
            elif platform is None:
                status = "Unterstützt: Windows und Android / Fire OS"
            else:
                status = f"Dieses Nova-Build benötigt Kodi {required_major}."
            skin = ("Estuary aktiv" if xbmc.getSkinDir() == "skin.estuary"
                    else "Nova-Fenster auf diesem Skin nicht geprüft")
            details = {
                "Windows": "Entwicklungs- und Testumgebung. Kodi wählt die passenden Pakete.",
                "Android / Fire OS": "Fernbedienung und Wiedergabe am Zielgerät prüfen.",
            }.get(platform, "")
            self.message(
                f"Kodi {version['major']}.{version['minor']} · {os_name}\n"
                f"{status}\n{skin}\n"
                f"Nova-Repository: {'aktiv' if installed(REPOSITORY) else 'fehlt'}\n"
                f"{details}"
            )
        return valid

    def language(self):
        return rpc("Settings.GetSettingValue", setting=LANGUAGE)["value"]

    def set_language(self, target):
        if self.language() != target:
            result = rpc("Settings.SetSettingValue", setting=LANGUAGE, value=target)
            if result is not True:
                raise RuntimeError("Kodi hat die Spracheinstellung abgelehnt")
            # The GUI may still be reloading; confirm the setting was accepted.
            if self.language() != target:
                raise RuntimeError("Kodi meldet weiterhin die vorherige Sprache")

    def snapshot(self):
        path = kodi_snapshot(
            self.profile, rpc, Path(xbmcvfs.translatePath("special://profile/")),
            [entry["id"] for entry in self.catalog],
        )
        self.log.info("Sicherung erstellt: %s", path.name)
        return path

    def complete(self, keys, german, operation):
        _, os_name = self.platform()
        if not architecture(os_name):
            raise RuntimeError("Das Universalbuild unterstützt Windows x64, Android ARMv7 und ARM64.")
        install_complete(self, rpc, xbmc, xbmcvfs, Path(self.root), keys, german, operation)

    def select_entries(self, defaults):
        labels = [entry["label"] + (" ✓" if installed(entry["id"]) else "")
                  for entry in self.catalog]
        preselect = [i for i, entry in enumerate(self.catalog) if entry["key"] in defaults]
        items = self.dialog.multiselect("Add-ons aus dem Kodi-Repository", labels,
                                        preselect=preselect)
        return None if items is None else [self.catalog[i]["key"] for i in items]

    def official_only(self):
        repositories = rpc("Addons.GetAddons", type="xbmc.addon.repository", enabled=True)
        ids = {item["addonid"] for item in repositories.get("addons", [])}
        return OFFICIAL in ids and ids <= {OFFICIAL, REPOSITORY}

    def ensure_addon(self, addon_id):
        if installed(addon_id):
            self.log.info("%s: bereits aktiv", addon_id)
            return True
        if not self.official_only():
            self.log.warning("%s: Kodi-Repository nicht alleinige Fremdpaketquelle", addon_id)
            return False
        xbmc.executebuiltin(f"InstallAddon({addon_id})", True)
        success = installed(addon_id)
        self.log.info("%s: %s", addon_id, "aktiv" if success else "nicht aktiv")
        return success

    def apply_build(self, keys, german, operation):
        before = self.snapshot()
        self.log.info("%s gestartet, Installer %s, Auswahl %s", operation, self.version, keys)
        previous_language = self.language()
        issues = []
        try:
            if german and previous_language != self.config["language"]:
                try:
                    if not self.ensure_addon(self.config["language"]):
                        raise RuntimeError("Deutsches Sprachpaket nicht aktiv")
                    self.set_language(self.config["language"])
                except RuntimeError as error:
                    self.log.warning("Sprache: %s", error)
                    issues.append("Deutsch (Kodi-Sprache)")
            for entry in self.catalog:
                if entry["key"] not in keys:
                    continue
                try:
                    success = self.ensure_addon(entry["id"])
                except RuntimeError as error:
                    self.log.warning("%s: %s", entry["id"], error)
                    success = False
                if not success:
                    issues.append(entry["label"])
            self.profile.apply({"version": self.version, "german": german, "addons": keys})
        except (OSError, RuntimeError, ValueError):
            if self.language() != previous_language:
                self.set_language(previous_language)
            raise
        self.log.info("%s beendet, offene Einträge: %s", operation, issues)
        result = f"Nova-Profil {self.version} gespeichert.\nSicherung: {before.name}"
        if issues:
            result += ("\n\nOffen: " + ", ".join(issues)
                       + "\nIm offiziellen Kodi-Repository nachinstallieren oder Reparatur erneut starten.")
        self.message(result)

    def install(self, mode):
        if not self.compatible():
            return
        current = None
        try:
            current = self.profile.current()
        except ValueError:
            if mode != "repair":
                raise
            self.log.warning("Beschädigtes Nova-Profil wird bei der Reparatur gesichert")
        defaults = [entry["key"] for entry in self.catalog if entry["recommended"]]
        german = True
        if mode == "full":
            keys = defaults
        else:
            build = current or {"addons": defaults, "german": True}
            german = build["german"]
            keys = build["addons"]
            if mode in ("custom", "addons"):
                keys = self.select_entries(keys)
                if keys is None:
                    return
            if mode == "custom":
                choice = self.dialog.select("Kodi-Sprache", ["Deutsch anwenden", "Aktuelle Sprache behalten"],
                                            preselect=0 if german else 1)
                if choice < 0:
                    return
                german = choice == 0
            elif mode == "addons":
                german = bool(current and current["german"])
        if mode == "addons":
            if self.dialog.yesno(TITLE, "Nova-Profil sichern und die gewählten Add-ons ergänzen?"):
                if current is None or xbmc.getSkinDir() != SKIN:
                    self.apply_build(keys, german, mode)
                else:
                    self.complete(keys, german, mode)
            return
        if self.dialog.yesno(TITLE, "Nova sichert dein Profil, installiert die gewählten Pakete und "
                             "aktiviert den nativen Nova-Skin. Kodi kann einen Skin-Wechsel bestätigen lassen. Fortfahren?"):
            self.complete(keys, german, mode)
            xbmc.executebuiltin("ActivateWindow(Home)")
            return True

    def update(self):
        if not self.compatible():
            return
        update = release(xbmcvfs, self.version)
        if update is None:
            self.message(f"Nova {self.version} ist aktuell.")
            return
        version, item = update
        if not installed(REPOSITORY):
            self.message("Bitte zuerst das NovaMediaCenter Repository installieren.")
            return
        if not self.dialog.yesno(TITLE, f"Nova {version} ist verfügbar. Paket jetzt prüfen und den Kodi-Update-Dialog öffnen?"):
            return
        verify_release(xbmcvfs, item)
        self.log.info("Release %s per SHA-256 verifiziert", version)
        xbmc.executebuiltin("UpdateAddonRepos", True)
        self.message("Im Nova-Repository NovaMediaCenter öffnen und Aktualisieren wählen. "
                     "Danach im Installer Komplettinstallation oder Reparatur starten.")
        repository_window(REPOSITORY)

    def restore(self):
        files = sorted(self.profile.backups.glob("*.json"), reverse=True)
        options = [file.name for file in files] + ["Sicherungsdatei auswählen …"]
        choice = self.dialog.select("Nova-Sicherung wiederherstellen", options)
        if choice < 0:
            return
        if choice < len(files):
            path = files[choice]
        else:
            selected = self.dialog.browseSingle(1, "Nova-Sicherung auswählen", "files", ".json")
            if not selected:
                return
            path = Path(xbmcvfs.translatePath(selected))
        language, build = self.profile.load_backup(path)
        if not self.dialog.yesno(TITLE, "Nova-Profil und gespeicherte Kodi-Sprache wiederherstellen?"):
            return
        self.snapshot()
        previous_language = self.language()
        previous_skin = setting(rpc, SKIN_SETTING)
        try:
            if language != previous_language:
                if not self.ensure_addon(language):
                    raise RuntimeError("Gesichertes Sprachpaket nicht aktiv")
                self.set_language(language)
            snapshot_data = read_json(path)
            saved_skin = snapshot_data.get("skin")
            if saved_skin:
                acquire_skin(rpc, saved_skin, xbmc)
            self.profile.apply(build)
            if isinstance(snapshot_data.get("personal_sources"), dict):
                write_json(self.profile.path / "personal-sources.json", snapshot_data["personal_sources"])
        except (OSError, RuntimeError, ValueError):
            if self.language() != previous_language:
                self.set_language(previous_language)
            acquire_skin(rpc, previous_skin)
            raise
        self.log.info("Sicherung wiederhergestellt")
        self.message("Nova-Profil und Kodi-Sprache wiederhergestellt.")

    def clean_cache(self):
        if not self.dialog.yesno(TITLE, "Kodi-Download-ZIPs im Paketcache löschen, "
                                 "die älter als 14 Tage sind?"):
            return
        cache = Path(xbmcvfs.translatePath("special://home/addons/packages"))
        cutoff = time.time() - 14 * 86400
        count = errors = 0
        if not cache.is_symlink():
            for path in cache.glob("*.zip"):
                try:
                    if not path.is_symlink() and path.is_file() and path.stat().st_mtime < cutoff:
                        path.unlink()
                        count += 1
                except OSError:
                    self.log.warning("Cache-Datei konnte nicht gelöscht werden: %s", path.name)
                    errors += 1
        self.log.info("Paketcache: %d gelöscht, %d Fehler", count, errors)
        self.message(f"Gelöschte Paketdownloads: {count}\nFehler: {errors}")

    def version_info(self):
        current = self.profile.current()
        build = current["version"] if current else "noch nicht eingerichtet"
        self.message(f"Installer: {self.version}\nNova-Profil: {build}")

    def diagnostics(self):
        self.compatible(explain=True)
        version, os_name = self.platform()
        home = Path(xbmcvfs.translatePath("special://home/"))
        free = shutil.disk_usage(home).free // (1024 * 1024)
        self.message(f"Kodi {version['major']}.{version['minor']} · {architecture(os_name) or os_name or 'unbekannt'}"
                     f"\nSkin: {xbmc.getSkinDir()}\nFreier Speicher: {free} MiB"
                     f"\nProtokoll: {self.profile.path / 'installer.log'}")

    def reset(self):
        original = self.profile.path / "original.json"
        if not original.is_file():
            self.message("Es ist keine Ausgangssicherung vorhanden.")
            return
        language, build = self.profile.load_backup(original)
        skin = read_json(original)["skin"]
        if not self.dialog.yesno(TITLE, "Ursprünglichen Skin und Kodi-Sprache wieder aktivieren?"):
            return
        self.snapshot()
        before_skin = setting(rpc, SKIN_SETTING)
        before_language = self.language()
        try:
            self.set_language(language)
            acquire_skin(rpc, skin, xbmc)
            self.profile.apply(build)
        except (OSError, RuntimeError, ValueError):
            self.set_language(before_language)
            acquire_skin(rpc, before_skin, xbmc)
            raise
        self.message("Ursprünglicher Skin und Sprache wiederhergestellt.")

    def actions(self):
        actions = [
            ("Komplettinstallation", lambda: self.install("full")),
            ("Benutzerdefinierte Installation", lambda: self.install("custom")),
            ("Add-on-Auswahl", lambda: self.install("addons")),
            ("Build aktualisieren", self.update),
            ("Installation reparieren", lambda: self.install("repair")),
            ("Backup erstellen", lambda: self.message(f"Gesichert: {self.snapshot()}")),
            ("Backup wiederherstellen", self.restore),
            ("Cache bereinigen", self.clean_cache),
            ("Installierte Version anzeigen", self.version_info),
            ("Systemdiagnose und Kompatibilität prüfen", self.diagnostics),
            ("Skin und Menü wiederherstellen", lambda: self.install("repair")),
            ("Build zurücksetzen", self.reset),
            ("Add-ons aktualisieren", lambda: xbmc.executebuiltin("ActivateWindow(AddonBrowser,addons://outdated/,return)")),
            ("Kodi-Einstellungen", lambda: xbmc.executebuiltin("ActivateWindow(Settings)")),
            ("Offizielles Kodi-Repository", lambda: repository_window(OFFICIAL)),
        ]
        kodi_windows = {3, 12, 13, 14}
        if installed(KODINERDS):
            kodi_windows.add(len(actions))
            actions.append(("Kodinerds-Repository öffnen", lambda: repository_window(KODINERDS)))
        while True:
            selected = self.dialog.select("Nova Installer", [label for label, _ in actions])
            if selected < 0:
                return
            try:
                if actions[selected][1]() is True:
                    return
            except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as error:
                self.log.exception("Aktion fehlgeschlagen: %s", actions[selected][0])
                self.message(f"Aktion fehlgeschlagen.\n{error}\nDetails in installer.log.")
            if selected in kodi_windows:
                return

    def section(self, name):
        items = [entry for entry in self.catalog
                 if entry["section"] == name and installed(entry["id"])]
        targets = [(entry["label"], entry["id"]) for entry in items]
        if name == "radio":
            targets.insert(0, ("Musikbibliothek", None))
        if not targets:
            if self.dialog.yesno(TITLE, "Keine Mediathek aktiv. Add-on-Auswahl öffnen?"):
                self.install("addons")
            return
        selected = self.dialog.select("Mediatheken" if name == "mediathek" else "Musik und Radio",
                                      [label for label, _ in targets])
        if selected >= 0:
            addon_id = targets[selected][1]
            if addon_id:
                window = "Videos" if name == "mediathek" else "Music"
                xbmc.executebuiltin(f"ActivateWindow({window},plugin://{addon_id}/,return)")
            else:
                xbmc.executebuiltin("ActivateWindow(Music)")

    def library(self, action):
        movies = action == "movies"
        content = "Movies" if movies else "TVShows"
        if xbmc.getCondVisibility(f"Library.HasContent({content})"):
            xbmc.executebuiltin(f"ActivateWindow(Videos,videodb://{action}/titles/,return)")
            return

        label = "Film-" if movies else "Serien"
        if self.dialog.yesno(TITLE, f"Deine {label}bibliothek ist leer. Videoquellen öffnen?"):
            xbmc.executebuiltin(WINDOWS["files"])

    def navigate(self, action):
        if action in WINDOWS:
            xbmc.executebuiltin(WINDOWS[action])
        elif action in ("movies", "tvshows"):
            self.library(action)
        elif action == "discover":
            if installed(TMDB):
                xbmc.executebuiltin(f"ActivateWindow(Videos,plugin://{TMDB}/,return)")
            elif self.dialog.yesno(TITLE, "TMDb Helper fehlt. Add-on-Auswahl öffnen?"):
                self.install("addons")
        elif action == "settings":
            self.actions()
        elif action in ("media", "music"):
            self.section("mediathek" if action == "media" else "radio")
        elif action == "live":
            xbmc.executebuiltin("ActivateWindow(TVChannels)")
        elif action == "search":
            if installed("script.globalsearch"):
                xbmc.executebuiltin("RunScript(script.globalsearch)")
            elif self.dialog.yesno(TITLE, "Global Search fehlt. Add-on-Auswahl öffnen?"):
                self.install("addons")

    def open_entry(self, key):
        entry = next((item for item in self.catalog if item["key"] == key), None)
        if entry is None:
            return
        addon_id = entry["id"]
        if not installed(addon_id):
            if not self.dialog.yesno(TITLE, f"{entry['label']} aus dem Kodi-Repository installieren?"):
                return
            if not self.ensure_addon(addon_id):
                self.message("Das Add-on konnte nicht aktiviert werden. Bitte im Kodi-Repository prüfen.")
                return
        if addon_id.startswith("plugin.video."):
            xbmc.executebuiltin(f"ActivateWindow(Videos,plugin://{addon_id}/,return)")
        elif addon_id.startswith("plugin.audio."):
            xbmc.executebuiltin(f"ActivateWindow(Music,plugin://{addon_id}/,return)")
        else:
            xbmc.executebuiltin(f"RunScript({addon_id})")

    def repository_status(self):
        repos = rpc("Addons.GetAddons", type="xbmc.addon.repository", properties=["version", "enabled"])
        lines = [f"{item['addonid']} {item.get('version', '?')} · "
                 + ("aktiv" if item.get("enabled") else "deaktiviert")
                 for item in repos.get("addons", [])]
        self.dialog.textviewer("Kodi-Repositories", "\n".join(sorted(lines)) or "Keine Repositories gefunden.")

    def personal_system(self):
        sources = PersonalSources(self.profile.path / "personal-sources.json")
        def settings_window(command):
            xbmc.executebuiltin(command)
            return True

        options = [
            ("Build aktualisieren", self.update),
            ("Add-ons verwalten", lambda: settings_window("ActivateWindow(AddonBrowser,addons://user/,return)")),
            ("Filmquelle konfigurieren", lambda: sources.configure("movies", self.dialog, video_entries(rpc))),
            ("Serienquelle konfigurieren", lambda: sources.configure("series", self.dialog, video_entries(rpc))),
            ("Intro beim Start aktivieren/deaktivieren", lambda: intro.toggle(intro.DISABLED)),
            ("Intro erneut abspielen", intro.play),
            ("Introton ein-/ausschalten", lambda: intro.toggle(intro.SILENT)),
            ("Persönliche Begrüßung aktivieren/deaktivieren", lambda: intro.toggle(intro.HIDE_GREETING)),
            ("Repositories anzeigen", lambda: settings_window("ActivateWindow(AddonBrowser,addons://repos/,return)")),
            ("Repository-Status prüfen", self.repository_status),
            ("Add-ons aktualisieren", lambda: settings_window("ActivateWindow(AddonBrowser,addons://outdated/,return)")),
            ("Verfügbare Updates prüfen", self.update),
            ("Build reparieren", lambda: self.install("repair")),
            ("Cache bereinigen", self.clean_cache),
            ("Design-Einstellungen", lambda: settings_window("ActivateWindow(InterfaceSettings)")),
            ("Backup erstellen", lambda: self.message(f"Sicherung: {self.snapshot().name}")),
            ("Wiederherstellung", self.restore),
            ("Kodi-Einstellungen", lambda: settings_window("ActivateWindow(Settings)")),
            ("Systeminformationen", lambda: settings_window("ActivateWindow(SystemInfo)")),
            ("Kodi beenden", self.quit_kodi),
        ]
        while True:
            choice = self.dialog.select("Nova · System", [label for label, _ in options])
            if choice < 0:
                return
            try:
                if options[choice][1]() is True or choice == 0:
                    return
            except (OSError, ValueError, RuntimeError) as error:
                self.log.exception("Systemaktion fehlgeschlagen: %s", options[choice][0])
                self.message(str(error))

    def quit_kodi(self):
        if self.dialog.yesno(TITLE, "Kodi beenden?"):
            xbmc.executebuiltin("Quit")
            return True
        return False

    def route(self, key):
        if key == "intro_start":
            intro.play(startup=True)
            return
        if key == "personal_system":
            self.personal_system()
            return
        if key in {"personal_movies", "personal_series"}:
            sources = PersonalSources(self.profile.path / "personal-sources.json")
            sources.open(key.split("_")[1], xbmc, self.dialog, video_entries(rpc))
            return
        discover = {
            "discover": "",
            "popular_movies": "?info=popular&tmdb_type=movie",
            "new_movies": "?info=upcoming&tmdb_type=movie",
            "popular_series": "?info=popular&tmdb_type=tv",
            "new_series": "?info=on_the_air&tmdb_type=tv",
            "search_movies": "?info=search&tmdb_type=movie",
            "search_series": "?info=search&tmdb_type=tv",
        }
        if key == "presentation":
            premium = xbmc.getCondVisibility("Skin.HasSetting(nova_premium)")
            target = "Performance" if premium else "Premium"
            if self.dialog.yesno(TITLE, f"Darstellung auf {target} stellen? Premium ruft TMDb-Poster auf, wenn TMDb Helper aktiv ist."):
                xbmc.executebuiltin("Skin.ToggleSetting(nova_premium)")
                xbmc.executebuiltin("ReloadSkin()")
            return
        if key in discover:
            if installed(TMDB):
                xbmc.executebuiltin(f"ActivateWindow(Videos,plugin://{TMDB}/{discover[key]},return)")
            else:
                self.open_entry("tmdb")
        elif key == "iptv":
            if not installed("pvr.iptvsimple") and not self.ensure_addon("pvr.iptvsimple"):
                self.message("Bitte IPTV Simple aus dem offiziellen Kodi-Repository installieren.")
                return
            self.message("In der PVR-Instanz eigene M3U- und XMLTV-Adressen hinterlegen.")
            xbmcaddon.Addon("pvr.iptvsimple").openSettings()
        elif key == "catalogs":
            self.section("mediathek")
        elif key == "trailers":
            self.open_entry("youtube")
        elif key in ("servers", "television"):
            choices = (("Plex", "plex"), ("PM4K for Plex", "plexmod"),
                       ("Jellyfin / Emby und weitere aktive Video-Add-ons", "video_addons")) if key == "servers" else (
                           ("Pluto TV im Kodi-Add-on-Browser", "official"),
                           ("Live-TV-Sender", "live"), ("Eigene IPTV-Quellen", "iptv"))
            selected = self.dialog.select(TITLE, [label for label, _ in choices])
            if selected >= 0:
                target = choices[selected][1]
                if target == "official":
                    repository_window(OFFICIAL)
                elif target in {"plex", "plexmod"}:
                    self.open_entry(target)
                else:
                    self.route(target)
        elif key in {"home", "movies", "tvshows", "video_addons", "live", "media",
                     "files", "music", "favourites", "search", "settings"}:
            self.navigate(key)
        else:
            self.open_entry(key)

    def run(self):
        route = sys.argv[1] if len(sys.argv) > 1 else ""
        if route:
            self.route(route)
            return
        self.actions()


def main():
    installer = Installer()
    handler = None
    try:
        handler = installer.start_log()
        installer.run()
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as error:
        installer.log.exception("Nova konnte nicht fortfahren")
        installer.message(f"Nova konnte nicht fortfahren.\n{error}")
    finally:
        if handler is not None:
            installer.log.removeHandler(handler)
            handler.close()
