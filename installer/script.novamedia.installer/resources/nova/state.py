"""Local backups of Nova preferences and the one Kodi setting Nova manages."""
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

VERSION_PATTERN = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
LANGUAGE_PATTERN = re.compile(r"resource\.language\.[a-z0-9_]+")


def read_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        "w", encoding="utf-8", dir=path.parent, delete=False, suffix=".tmp"
    ) as file:
        temporary = Path(file.name)
        try:
            with file:
                json.dump(data, file, ensure_ascii=False, indent=2)
                file.write("\n")
                file.flush()
                os.fsync(file.fileno())
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


class Profile:
    def __init__(self, path, known_keys):
        self.path = Path(path)
        self.selection = self.path / "build.json"
        self.backups = self.path / "backups"
        self.known_keys = set(known_keys)

    def validate(self, data):
        if data is None:
            return None
        if not isinstance(data, dict):
            raise ValueError("Ungültiges Nova-Profil")
        version = data.get("version")
        keys = data.get("addons")
        if (
            not isinstance(version, str)
            or not VERSION_PATTERN.fullmatch(version)
            or type(data.get("german")) is not bool
            or not isinstance(keys, list)
            or any(not isinstance(key, str) for key in keys)
        ):
            raise ValueError("Ungültiges Nova-Profil")
        # A previous release may have listed add-ons that are no longer offered.
        return {
            "version": version,
            "german": data["german"],
            "addons": sorted(set(keys) & self.known_keys),
        }

    def current(self):
        if not self.selection.exists():
            return None
        return self.validate(read_json(self.selection))

    def apply(self, build):
        if build is None:
            self.selection.unlink(missing_ok=True)
        else:
            write_json(self.selection, self.validate(build))

    def backup(self, language):
        if not isinstance(language, str) or not LANGUAGE_PATTERN.fullmatch(language):
            raise ValueError("Kodi-Sprache konnte nicht gesichert werden")
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%SZ")
        destination = self.backups / f"{stamp}-{uuid4().hex[:8]}.json"
        data = {"schema": 1, "language": language}
        # Preserve the original even if repair is recovering a damaged profile.
        data["build_raw"] = (
            self.selection.read_text(encoding="utf-8") if self.selection.exists() else None
        )
        write_json(destination, data)
        return destination

    def load_backup(self, path):
        data = read_json(path)
        if not isinstance(data, dict) or data.get("schema") != 1 or "build_raw" not in data:
            raise ValueError("Unbekanntes Sicherungsformat")
        language = data.get("language")
        if not isinstance(language, str) or not LANGUAGE_PATTERN.fullmatch(language):
            raise ValueError("Ungültige Kodi-Sprache in der Sicherung")
        original = data["build_raw"]
        build = self.validate(json.loads(original)) if original is not None else None
        return language, build
