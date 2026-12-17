"""Kodi-facing installer and Estuary dashboard."""
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import time

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

from .state import Profile, read_json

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


class Dashboard(xbmcgui.WindowXMLDialog):
    def onInit(self):
        self.target = None
        self.setFocusId(100)

    def onClick(self, control_id):
        if 100 <= control_id < 100 + self.menu_size:
            self.target = control_id - 100
            self.close()

    def onAction(self, action):
        if action.getId() in (9, 10, 92):
            self.close()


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
        path = self.profile.backup(self.language())
        self.log.info("Sicherung erstellt: %s", path.name)
        return path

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
        if self.dialog.yesno(TITLE, "Nova-Profil sichern und gewählte Konfiguration anwenden?"):
            self.apply_build(keys, german, mode)

    def update(self):
        if not self.compatible():
            return
        if not installed(REPOSITORY):
            self.message("Bitte zuerst das NovaMediaCenter Repository installieren.")
            return
        self.log.info("Kodi-Prüfung auf Repository-Updates angestoßen")
        xbmc.executebuiltin("UpdateAddonRepos", True)
        self.message("Im Nova-Repository NovaMediaCenter öffnen und bei verfügbarer Version "
                     "Aktualisieren wählen. Nova erneut öffnen und das Profil aktualisieren.")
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
        try:
            if language != previous_language:
                if not self.ensure_addon(language):
                    raise RuntimeError("Gesichertes Sprachpaket nicht aktiv")
                self.set_language(language)
            self.profile.apply(build)
        except (OSError, RuntimeError, ValueError):
            if self.language() != previous_language:
                self.set_language(previous_language)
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
            ("Kompatibilität prüfen", lambda: self.compatible(explain=True)),
            ("Kodi-Einstellungen", lambda: xbmc.executebuiltin("ActivateWindow(Settings)")),
            ("Offizielles Kodi-Repository", lambda: repository_window(OFFICIAL)),
        ]
        kodi_windows = {3, 10, 11}
        if installed(KODINERDS):
            kodi_windows.add(len(actions))
            actions.append(("Kodinerds-Repository öffnen", lambda: repository_window(KODINERDS)))
        while True:
            selected = self.dialog.select("Nova Installer", [label for label, _ in actions])
            if selected < 0:
                return
            try:
                actions[selected][1]()
            except (OSError, ValueError, RuntimeError) as error:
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

    def run(self):
        try:
            build = self.profile.current()
        except ValueError:
            self.message("Das Nova-Profil ist beschädigt. Bitte Installation reparieren.")
            self.actions()
            return
        if build is None:
            if self.dialog.yesno(TITLE, "Nova Installer für die Ersteinrichtung öffnen?"):
                self.actions()
        elif build["version"] != self.version and self.compatible():
            if self.dialog.yesno(TITLE, f"Nova-Profil auf Installer-Version {self.version} anwenden?"):
                self.apply_build(build["addons"], build["german"], "update")
        dashboard = Dashboard("NovaHome.xml", self.root, "default", "1080i")
        dashboard.menu_size = len(self.config["menu"])
        dashboard.target = None
        dashboard.doModal()
        target = dashboard.target
        del dashboard
        if target is not None:
            self.navigate(self.config["menu"][target]["action"])


def main():
    installer = Installer()
    handler = None
    try:
        handler = installer.start_log()
        installer.run()
    except (OSError, ValueError, RuntimeError) as error:
        installer.log.exception("Nova konnte nicht fortfahren")
        installer.message(f"Nova konnte nicht fortfahren.\n{error}")
    finally:
        if handler is not None:
            installer.log.removeHandler(handler)
            handler.close()
