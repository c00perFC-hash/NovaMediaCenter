"""Profile-local entry points for installed, enabled Kodi video providers."""
import re

from .state import read_json, write_json

LIBRARY = {
    "movies": ("Filme", "videodb://movies/titles/"),
    "series": ("Serien", "videodb://tvshows/titles/"),
}
TMDB = "plugin.video.themoviedb.helper"
ADDON_ID = re.compile(r"[A-Za-z0-9_.-]+")


def video_entries(rpc):
    response = rpc("Addons.GetAddons", content="video", installed=True, enabled=True,
                   properties=["name"])
    result = {}
    for entry in response.get("addons", []):
        addon = entry["addonid"]
        if ADDON_ID.fullmatch(addon):
            result[addon] = (entry.get("name") or addon, entry["type"])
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

    def selected(self, kind, values):
        value = values.get(kind, "library")
        return TMDB if value == "tmdb" else value

    def configure(self, kind, dialog, entries):
        keys = {"library": "Eigene Kodi-Bibliothek"}
        for addon, (label, _) in sorted(entries.items(), key=lambda item: (item[1][0].casefold(), item[0])):
            keys[addon] = f"{label} ({addon})"
        order = list(keys)
        current = self.current()
        old = self.selected(kind, current)
        chosen = dialog.select(f"{LIBRARY[kind][0]} · Quelle", list(keys.values()),
                               preselect=order.index(old) if old in order else 0)
        if chosen >= 0:
            current[kind] = order[chosen]
            write_json(self.path, current)

    def open(self, kind, xbmc, dialog, entries):
        label, local = LIBRARY[kind]
        choice = self.selected(kind, self.current())
        if isinstance(choice, str) and choice in entries:
            _, addon_type = entries[choice]
            if addon_type == "xbmc.python.script":
                xbmc.executebuiltin(f"RunAddon({choice})", True)
            else:
                xbmc.executebuiltin(f"ActivateWindow(Videos,plugin://{choice}/,return)", True)
            return
        if choice != "library":
            dialog.notification("NovaMediaCenter", f"{label}: Quelle fehlt. Die Kodi-Bibliothek wird geöffnet.")
        xbmc.executebuiltin(f"ActivateWindow(Videos,{local},return)", True)
        xbmc.executebuiltin("Container.SetViewMode(51)", True)
