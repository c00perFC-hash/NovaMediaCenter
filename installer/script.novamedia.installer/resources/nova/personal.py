"""Profile-local selection of verified film and series entry points."""
from .state import read_json, write_json

LIBRARY = {
    "movies": ("Filme", "videodb://movies/titles/"),
    "series": ("Serien", "videodb://tvshows/titles/"),
}
PROVIDERS = {
    "library": ("Eigene Kodi-Bibliothek", None),
    "tmdb": ("TMDb Helper · Beliebt (Metadaten)", "plugin.video.themoviedb.helper"),
}
TMDB_KIND = {"movies": "movie", "series": "tv"}


class PersonalSources:
    def __init__(self, path):
        self.path = path

    def current(self):
        try:
            values = read_json(self.path)
        except (OSError, ValueError):
            return {}
        return values if isinstance(values, dict) else {}

    def configure(self, kind, dialog, installed):
        keys = [key for key, (_, addon) in PROVIDERS.items() if addon is None or installed(addon)]
        current = self.current()
        old = current.get(kind, "library")
        chosen = dialog.select(f"{LIBRARY[kind][0]} · Quelle",
                               [PROVIDERS[key][0] for key in keys],
                               preselect=keys.index(old) if old in keys else 0)
        if chosen >= 0:
            current[kind] = keys[chosen]
            write_json(self.path, current)

    def open(self, kind, xbmc, dialog, installed):
        label, local = LIBRARY[kind]
        choice = self.current().get(kind, "library")
        if not isinstance(choice, str) or choice not in PROVIDERS:
            choice = "unknown"
        provider = PROVIDERS.get(choice)
        if choice == "library":
            destination = local
        elif provider and installed(provider[1]):
            destination = f"plugin://{provider[1]}/?info=popular&tmdb_type={TMDB_KIND[kind]}"
        else:
            dialog.notification("NovaMediaCenter", f"{label}: Quelle fehlt. Die Kodi-Bibliothek wird geöffnet.")
            destination = local
        xbmc.executebuiltin(f"ActivateWindow(Videos,{destination},return)", True)
        if destination == local:
            xbmc.executebuiltin("Container.SetViewMode(51)", True)
