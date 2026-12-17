"""Kodi adapter for the Complete Edition installation transaction."""
from contextlib import contextmanager
import platform
from pathlib import Path
import shutil
import struct
import time
import xml.etree.ElementTree as ET

from .bundle import ADDON_ID, SKIN, Placement, ordered_selection, read_bundle, stage_bundle
from .state import read_json, write_json

SKIN_SETTING = "lookandfeel.skin"
LANGUAGE_SETTING = "locale.language"


def architecture(os_name, machine=None, bits=None):
    machine = (machine or platform.machine()).lower()
    bits = bits or struct.calcsize("P") * 8
    if os_name == "Windows" and machine in {"amd64", "x86_64"} and bits == 64:
        return "windows-x64"
    if os_name == "Android / Fire OS" and machine.startswith(("arm", "aarch64")):
        return "android-arm64" if bits == 64 else "android-armv7"
    return None


@contextmanager
def install_lock(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as lock:
        lock.seek(0)
        if not lock.read(1):
            lock.write(b"1")
            lock.flush()
        lock.seek(0)
        try:
            import msvcrt
        except ImportError:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        else:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        yield


def addon_enabled(rpc, addon_id):
    try:
        details = rpc("Addons.GetAddonDetails", addonid=addon_id, properties=["enabled"])
    except RuntimeError:
        return False
    return details["addon"]["enabled"] is True


def setting(rpc, key):
    return rpc("Settings.GetSettingValue", setting=key)["value"]


def apply_setting(rpc, key, value):
    if setting(rpc, key) == value:
        return
    if rpc("Settings.SetSettingValue", setting=key, value=value) is not True:
        raise RuntimeError(f"Kodi hat die Einstellung {key} abgelehnt.")
    if setting(rpc, key) != value:
        raise RuntimeError(f"Kodi hat die Einstellung {key} nicht übernommen.")


def capture_files(snapshot, profile, skin, addon_ids):
    paths = [Path(name) for name in ("guisettings.xml", "favourites.xml", "sources.xml")]
    paths.append(Path("addon_data") / skin / "settings.xml")
    paths.extend(Path("addon_data") / addon_id / "settings.xml" for addon_id in addon_ids)
    target = snapshot.with_suffix(".files")
    for relative in dict.fromkeys(paths):
        source = profile / relative
        if source.is_file() and not source.is_symlink() and profile.resolve() in source.resolve().parents:
            output = target / relative
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, output)


def kodi_snapshot(profile, rpc, kodi_profile, addon_ids):
    original_language = setting(rpc, LANGUAGE_SETTING)
    skin = setting(rpc, SKIN_SETTING)
    if not isinstance(skin, str) or not ADDON_ID.fullmatch(skin):
        raise ValueError("Aktiver Skin konnte nicht gesichert werden.")
    result = profile.backup(original_language)
    data = read_json(result)
    data["skin"] = skin
    preferences = profile.path / "personal-sources.json"
    if preferences.is_file():
        data["personal_sources"] = read_json(preferences)
    write_json(result, data)
    capture_files(result, kodi_profile, skin, addon_ids)
    return result


def acquire_skin(rpc, skin, xbmc=None):
    if not isinstance(skin, str) or not ADDON_ID.fullmatch(skin):
        raise ValueError("Ungültige Skin-ID")
    apply_setting(rpc, SKIN_SETTING, skin)
    if xbmc is None:
        return
    deadline = time.monotonic() + 24
    monitor = xbmc.Monitor()
    monitor.waitForAbort(0.35)
    while xbmc.getCondVisibility("Window.IsVisible(10100)") and time.monotonic() < deadline:
        if monitor.waitForAbort(0.15):
            raise RuntimeError("Kodi beendet den Skin-Wechsel.")
    if xbmc.getSkinDir() != skin or setting(rpc, SKIN_SETTING) != skin:
        raise RuntimeError("Der Skin-Wechsel wurde von Kodi oder im Bestätigungsdialog abgelehnt.")


def install_complete(app, rpc, xbmc, vfs, root, keys, german, operation):
    edition = root / "resources/build"
    packages = read_bundle(edition)
    chosen = [entry["id"] for entry in app.catalog if entry["key"] in keys]
    repos = [item["id"] for item in packages.values() if item.get("category") == "repository"]
    selected = ordered_selection(packages, repos + [SKIN] + [item for item in chosen if item in packages])
    home = Path(vfs.translatePath("special://home/"))
    addons = home / "addons"
    profile = Path(vfs.translatePath("special://profile/"))
    skin_manifest = addons / SKIN / "addon.xml"
    try:
        existing_skin_version = ET.parse(skin_manifest).getroot().get("version")
    except (OSError, ET.ParseError):
        existing_skin_version = None
    repair = operation in {"repair", "skin"} or (
        (addons / SKIN).is_dir() and existing_skin_version != packages[SKIN]["version"]
    )
    before_skin = setting(rpc, SKIN_SETTING)
    before_language = app.language()
    if not addons.is_dir() or addons.is_symlink():
        raise OSError("Kodi-Add-on-Verzeichnis ist nicht verfügbar.")
    app.log.info("Paketprüfung: %s (%s Komponenten)", operation, len(selected))
    with install_lock(app.profile.path / "operation.lock"):
        with stage_bundle(edition, home, selected) as stage:
            backup = kodi_snapshot(app.profile, rpc, profile, chosen)
            placement = Placement(addons, stage)
            enabled_by_nova = []
            issues = []
            try:
                # Close the currently loaded Nova skin before its folder is replaced.
                if repair and before_skin == SKIN:
                    acquire_skin(rpc, "skin.estuary", xbmc)
                for item in selected:
                    placement.put(item["id"], repair=repair)
                xbmc.executebuiltin("UpdateLocalAddons", True)
                for item in selected:
                    addon_id = item["id"]
                    if addon_enabled(rpc, addon_id):
                        continue
                    try:
                        rpc("Addons.SetAddonEnabled", addonid=addon_id, enabled=True)
                    except RuntimeError:
                        app.log.exception("Aktivierung gescheitert: %s", addon_id)
                    if addon_enabled(rpc, addon_id):
                        if addon_id not in placement.created:
                            enabled_by_nova.append(addon_id)
                    elif addon_id == SKIN:
                        raise RuntimeError("Kodi hat den Nova-Skin nicht registriert.")
                    else:
                        issues.append(addon_id)

                for addon_id in dict.fromkeys(chosen):
                    if addon_id in packages:
                        continue
                    try:
                        if app.ensure_addon(addon_id):
                            continue
                    except RuntimeError:
                        app.log.exception("Optionale Installation gescheitert: %s", addon_id)
                    issues.append(addon_id)
                if german and before_language != app.config["language"]:
                    if app.ensure_addon(app.config["language"]):
                        app.set_language(app.config["language"])
                    else:
                        issues.append("Deutsch (Sprachpaket aus dem Kodi-Repository)")
                acquire_skin(rpc, SKIN, xbmc)
                actual_skin = xbmc.getSkinDir()
                if actual_skin != SKIN:
                    raise RuntimeError(f"Nova-Skin ist nicht aktiv (Kodi meldet {actual_skin}).")
                baseline = app.profile.path / "original.json"
                if not baseline.exists():
                    shutil.copyfile(backup, baseline)
                app.profile.apply({"version": app.version, "german": german, "addons": keys})
            except Exception:
                app.log.exception("Complete-Installation fehlgeschlagen; Kodi-Einstellungen werden zurückgesetzt")
                # Restore the previous active skin before rolling back its files.
                try:
                    if xbmc.getSkinDir() == SKIN:
                        acquire_skin(rpc, "skin.estuary", xbmc)
                    app.set_language(before_language)
                except RuntimeError:
                    app.log.exception("Kodi hat die Rücksetzung einer Einstellung abgelehnt")
                for addon_id in reversed(enabled_by_nova + placement.created):
                    try:
                        rpc("Addons.SetAddonEnabled", addonid=addon_id, enabled=False)
                    except RuntimeError:
                        app.log.exception("Deaktivierung bei Rücksetzung nicht möglich: %s", addon_id)
                placement.rollback()
                xbmc.executebuiltin("UpdateLocalAddons", True)
                if before_skin == SKIN and not addon_enabled(rpc, SKIN):
                    rpc("Addons.SetAddonEnabled", addonid=SKIN, enabled=True)
                acquire_skin(rpc, before_skin, xbmc)
                raise
            app.log.info("Complete-Installation: %s, offene Komponenten: %s", app.version, issues)
            text = f"Nova {app.version} ist als Kodi-Skin aktiv.\nSicherung: {backup.name}"
            if issues:
                text += "\n\nOffen: " + ", ".join(issues)
            app.message(text)
