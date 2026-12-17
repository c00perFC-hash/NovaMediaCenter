"""Verified local installation of the universal Nova bundle."""
from contextlib import contextmanager
import hashlib
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
import zipfile

from .state import read_json

SKIN = "skin.novamedia"
CORE = {"xbmc.python", "xbmc.gui", "kodi.resource", "script.module.pil"}
MIN_FREE = 32 * 1024 * 1024
MAX_COMPONENT = 64 * 1024 * 1024
ADDON_ID = re.compile(r"[a-z0-9][a-z0-9_.-]+")
RESERVED = {"CON", "PRN", "AUX", "NUL"} | {
    f"{prefix}{number}" for prefix in ("COM", "LPT") for number in range(1, 10)
}


def read_bundle(folder):
    document = read_json(folder / "bundle.lock.json")
    if document.get("schema") != 1:
        raise ValueError("Unbekanntes Nova-Paketformat")
    packages = {}
    for item in document["packages"]:
        addon_id = item["id"]
        if (not ADDON_ID.fullmatch(addon_id) or addon_id in packages
                or item["filename"] != f"{addon_id}-{item['version']}.zip"
                or not re.fullmatch(r"[a-zA-Z0-9.+_-]+", item["version"])
                or not re.fullmatch(r"[a-f0-9]{64}", item["sha256"])
                or not 0 < item["bytes"] <= MAX_COMPONENT
                or item["platform"] != "all"):
            raise ValueError(f"Unzulässiges Nova-Paket: {addon_id}")
        packages[addon_id] = item
    if SKIN not in packages:
        raise ValueError("Das Build enthält keinen Nova-Skin")
    return packages


def ordered_selection(packages, ids):
    selected = {}
    visiting = set()

    def visit(addon_id):
        if addon_id in CORE or addon_id in selected:
            return
        if addon_id in visiting or addon_id not in packages:
            raise ValueError(f"Fehlende oder zyklische Abhängigkeit: {addon_id}")
        visiting.add(addon_id)
        item = packages[addon_id]
        for dependency in item["dependencies"]:
            if not dependency["optional"]:
                visit(dependency["id"])
        visiting.remove(addon_id)
        selected[addon_id] = item

    for addon_id in ids:
        visit(addon_id)
    return list(selected.values())


def package_members(archive, addon_id):
    seen = set()
    size = 0
    members = []
    for member in archive.infolist():
        name = member.filename
        parts = name.rstrip("/").split("/")
        if (not parts or parts[0] != addon_id or
                (len(parts) < 2 and not member.is_dir()) or
                any(not part or part in (".", "..") or part[-1] in ". "
                    or part.split(".")[0].upper() in RESERVED
                    or any(char in part for char in '\\:*?"<>|') or "\x00" in part
                    for part in parts)):
            raise ValueError(f"Unzulässiger ZIP-Pfad: {name}")
        mode = stat.S_IFMT(member.external_attr >> 16)
        if mode not in (0, stat.S_IFREG, stat.S_IFDIR) or name.rstrip("/").casefold() in seen:
            raise ValueError(f"Unerwarteter ZIP-Eintrag: {name}")
        seen.add(name.rstrip("/").casefold())
        size += member.file_size
        if size > MAX_COMPONENT or len(seen) > 16000:
            raise ValueError(f"Entpacktes Paket zu groß: {addon_id}")
        if not member.is_dir():
            members.append((member, PurePosixPath(*parts)))
    return members, size


def fingerprint(path):
    with path.open("rb") as file:
        result = hashlib.sha256()
        for block in iter(lambda: file.read(65536), b""):
            result.update(block)
    return result.hexdigest()


@contextmanager
def stage_bundle(source, home, selection):
    archives = []
    total = MIN_FREE
    for item in selection:
        path = source / item["filename"]
        if path.stat().st_size != item["bytes"] or fingerprint(path) != item["sha256"]:
            raise ValueError(f"Prüfsumme oder Größe stimmt nicht: {item['id']}")
        with zipfile.ZipFile(path) as archive:
            members, size = package_members(archive, item["id"])
            paths = {name.as_posix() for _, name in members}
            manifest = f"{item['id']}/addon.xml"
            if manifest not in paths:
                raise ValueError(f"addon.xml fehlt: {item['id']}")
            addon = ET.fromstring(archive.read(manifest))
            if addon.get("id") != item["id"] or addon.get("version") != item["version"]:
                raise ValueError(f"Metadaten weichen vom Lock ab: {item['id']}")
            total += size
        archives.append((item, path))
    if shutil.disk_usage(home).free < total:
        raise OSError(f"Nicht genug freier Speicher (benötigt: {total // (1024 * 1024)} MiB)")
    with TemporaryDirectory(prefix="nova-stage-", dir=home) as folder:
        stage = Path(folder)
        for item, path in archives:
            with zipfile.ZipFile(path) as archive:
                members, _ = package_members(archive, item["id"])
                for member, relative in members:
                    destination = stage.joinpath(*relative.parts)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(member) as source_file, destination.open("xb") as target:
                        shutil.copyfileobj(source_file, target)
        yield stage


class Placement:
    """Track only directories placed by this installation for rollback."""

    def __init__(self, addons, stage):
        self.addons = addons
        self.stage = stage
        self.created = []
        self.previous_skin = None

    def put(self, addon_id, repair=False):
        target = self.addons / addon_id
        if target.is_symlink():
            raise OSError(f"Add-on-Pfad ist eine symbolische Verknüpfung: {addon_id}")
        if target.exists():
            if addon_id != SKIN or not repair:
                return False
            if not (target / "NOVA-ORIGIN.txt").is_file():
                raise OSError("Unbekannter vorhandener Skin-Ordner")
            self.previous_skin = self.stage / "nova-previous-skin"
            target.replace(self.previous_skin)
        (self.stage / addon_id).replace(target)
        self.created.append(addon_id)
        return True

    def rollback(self):
        for addon_id in reversed(self.created):
            (self.addons / addon_id).replace(self.stage / addon_id)
        if self.previous_skin is not None and self.previous_skin.is_dir():
            self.previous_skin.replace(self.addons / SKIN)
