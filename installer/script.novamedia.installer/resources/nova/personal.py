"""Profile-local entry points for installed, enabled Kodi video providers."""
import re

from .state import read_json, write_json

LIBRARY = {
    "movies": ("Filme", "videodb://movies/titles/"),
    "series": ("Serien", "videodb://tvshows/titles/"),
}
TMDB = "plugin.video.themoviedb.helper"
TMDB_KIND = {"movies": "movie", "series": "tv"}
ADDON_ID = re.compile(r"[a-z0-9][a-z0-9_.-]+")
EXCLUDED = {"plugin.video.xstream", "plugin.video.xship", "plugin.video.xvault",
            "plugin.video.moviescout", "plugin.video.joyn", "plugin.video.rtlplus"}


def video_entries(rpc):
    response = rpc("Addons.GetAddons", type="xbmc.python.pluginsource", content="video",
                   enabled=True, properties=["name"])
    result = {}
    for entry in response.get("addons", []):
        addon = entry["addonid"]
        if ADDON_ID.fullmatch(addon) and addon not in EXCLUDED:
            result[addon] = entry.get("name") or addon
    return result


class PersonalSources:
    def __init__(self, path):
        self.path = path

    def current(self):
        try:
            values = read_json(self.path)
        except (OSError, ValueError):
            return {}
        return values if isinstance(values, dict) else {}

    def configure(self, kind, dialog, installed, entries=None):
        keys = {"library": "Eigene Kodi-Bibliothek"}
        for addon, label in sorted((entries or {}).items(), key=lambda item: item[1].casefold()):
            keys["tmdb" if addon == TMDB else addon] = (
                f"{label} · Metadaten" if addon == TMDB else f"{label} · Add-on-Startseite"
            )
        order = list(keys)
        current = self.current()
        old = current.get(kind, "library")
        chosen = dialog.select(f"{LIBRARY[kind][0]} · Quelle", list(keys.values()),
                               preselect=order.index(old) if old in order else 0)
        if chosen >= 0:
            current[kind] = order[chosen]
            write_json(self.path, current)

    def open(self, kind, xbmc, dialog, installed, entries=None):
        label, local = LIBRARY[kind]
        choice = self.current().get(kind, "library")
        destination = local
        if choice == "tmdb" and installed(TMDB):
            destination = f"plugin://{TMDB}/?info=popular&tmdb_type={TMDB_KIND[kind]}"
        elif isinstance(choice, str) and choice not in EXCLUDED and choice in (entries or {}) and installed(choice):
            destination = f"plugin://{choice}/"
        elif choice != "library":
            dialog.notification("NovaMediaCenter", f"{label}: Quelle fehlt. Die Kodi-Bibliothek wird geöffnet.")
        xbmc.executebuiltin(f"ActivateWindow(Videos,{destination},return)", True)
        if destination == local:
            xbmc.executebuiltin("Container.SetViewMode(51)", True)
