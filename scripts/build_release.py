"""Validate and package the first-party Nova add-ons and static Pages site."""
import argparse
import ast
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re
import struct
import xml.etree.ElementTree as ET
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://c00perfc-hash.github.io/NovaMediaCenter/"
INSTALLER = "script.novamedia.installer"
REPO = "repository.novamedia"
SOURCES = {INSTALLER: ROOT / "installer" / INSTALLER, REPO: ROOT / "repository" / REPO}
FIXED_DATE = (2026, 12, 17, 0, 0, 0)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data, algorithm="sha256"):
    if algorithm == "md5":
        return hashlib.md5(data, usedforsecurity=False).hexdigest()
    return hashlib.sha256(data).hexdigest()


def pixel_png():
    def chunk(name, data):
        payload = name + data
        return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\xff\xff\xff"))
            + chunk(b"IEND", b""))


def package_files(source):
    return {path.relative_to(source).as_posix(): path.read_bytes()
            for path in source.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"}


def validate_sources(version, documents, layout, catalog, config):
    for addon_id, root in documents.items():
        require(root.tag == "addon" and root.get("id") == addon_id and root.get("version") == version,
                f"ID oder Version stimmt nicht: {addon_id}")
        require(root.find("./extension[@point='xbmc.addon.metadata']/license").text == "MIT",
                f"Lizenz fehlt: {addon_id}")
    program = documents[INSTALLER].find("./extension[@point='xbmc.python.script']")
    require(program.get("library") == "default.py" and (SOURCES[INSTALLER] / "default.py").is_file(),
            "Falscher Installer-Einstiegspunkt")
    directory = documents[REPO].find("./extension[@point='xbmc.addon.repository']/dir")
    for tag, suffix in (("info", "addons.xml"), ("checksum", "addons.xml.md5"), ("datadir", "")):
        require(directory.findtext(tag) == BASE + "addons/" + suffix, f"Falscher Repository-Link: {tag}")
    require(layout.tag == "window" and config["kodi_major"] == 21, "Ungültiges Omega-Layout")
    buttons = layout.findall("./controls/control[@type='button']")
    require(len(buttons) == len(config["menu"]) == 12, "Nova benötigt zwölf Menüpunkte")
    valid_ids = {str(i) for i in range(100, 100 + len(buttons))}
    require({button.get("id") for button in buttons} == valid_ids, "Ungültige Menü-IDs")
    require(layout.findtext("defaultcontrol") in valid_ids, "Ungültiger Startfokus")
    for index, (button, item) in enumerate(zip(buttons, config["menu"])):
        require(button.get("id") == str(100 + index) and button.findtext("label") == item["label"],
                "Menütexte oder Reihenfolge weichen vom Profil ab")
        for direction in ("onup", "ondown", "onleft", "onright"):
            require(button.findtext(direction) in valid_ids, "Fokus verweist außerhalb des Menüs")
    for field in ("id", "key"):
        require(len(catalog) == len({item[field] for item in catalog}), f"Doppelter Katalogwert: {field}")
    for item in catalog:
        require(re.fullmatch(r"[a-z0-9][a-z0-9_.-]+", item["id"]), "Ungültige Add-on-ID")
        require(item["section"] in {"mediathek", "radio", "tool"}, "Ungültiger Katalogbereich")
    for folder in ("installer", "repository", "skins", "scripts", "tests"):
        for path in (ROOT / folder).rglob("*.py"):
            source = path.read_bytes()
            compile(source, str(path), "exec")
            ast.parse(source, filename=str(path), feature_version=(3, 8))
        for path in (ROOT / folder).rglob("*.xml"):
            ET.parse(path)


def pack(output, addon_id, version, files):
    destination = output / "addons" / addon_id / f"{addon_id}-{version}.zip"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w") as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(f"{addon_id}/{name}", FIXED_DATE)
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(destination) as archive:
        require(archive.testzip() is None, f"Beschädigtes Paket: {destination.name}")
        require(set(archive.namelist()) == {f"{addon_id}/{name}" for name in files},
                "Falscher ZIP-Inhalt")
        require(all(archive.read(f"{addon_id}/{name}") == data for name, data in files.items()),
                "ZIP-Inhalt weicht von den Quellen ab")
    data = destination.read_bytes()
    checksum = digest(data)
    destination.with_suffix(".zip.sha256").write_bytes((checksum + "\n").encode("ascii"))
    relative = destination.relative_to(output).as_posix()
    return {"id": addon_id, "version": version, "path": relative, "url": BASE + relative,
            "sha256": checksum, "bytes": len(data)}


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag in {"a", "link"}:
            self.links.extend(value for key, value in attrs if key == "href" and value)


def build(output):
    version = (ROOT / "VERSION.txt").read_text(encoding="ascii").strip()
    require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version), "Ungültige Release-Version")
    layout_path = ROOT / "skins" / "estuary" / "NovaHome.xml"
    config_path = ROOT / "configs" / "omega.json"
    catalog_path = ROOT / "addons" / "catalog.json"
    documents = {key: ET.parse(path / "addon.xml").getroot() for key, path in SOURCES.items()}
    validate_sources(version, documents, ET.parse(layout_path).getroot(),
                     json.loads(catalog_path.read_bytes()), json.loads(config_path.read_bytes()))
    output.mkdir(parents=True, exist_ok=True)
    packages = []
    for addon_id, location in SOURCES.items():
        files = package_files(location)
        files["LICENSE"] = (ROOT / "LICENSE").read_text(encoding="utf-8").encode("utf-8")
        if addon_id == INSTALLER:
            files.update({
                "resources/omega.json": config_path.read_bytes(),
                "resources/catalog.json": catalog_path.read_bytes(),
                "resources/skins/default/1080i/NovaHome.xml": layout_path.read_bytes(),
                "resources/skins/default/media/nova-pixel.png": pixel_png(),
            })
        packages.append(pack(output, addon_id, version, files))

    feed = ET.Element("addons")
    feed.extend(documents[key] for key in sorted(documents))
    ET.indent(feed)
    feed_bytes = ET.tostring(feed, encoding="utf-8", xml_declaration=True) + b"\n"
    (output / "addons/addons.xml").write_bytes(feed_bytes)
    (output / "addons/addons.xml.md5").write_bytes((digest(feed_bytes, "md5") + "\n").encode("ascii"))
    repo_zip = next(item for item in packages if item["id"] == REPO)
    repo_zip_name = Path(repo_zip["path"]).name
    (output / repo_zip_name).write_bytes((output / repo_zip["path"]).read_bytes())
    repo_zip["bootstrap_url"] = BASE + repo_zip_name
    manifest = {"schema": 1, "version": version, "kodi_major": 21, "packages": packages}
    (output / "version.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode("utf-8"))
    checksum_paths = ["addons/addons.xml", "addons/addons.xml.md5", "version.json", repo_zip_name]
    checksum_paths.extend(item["path"] for item in packages)
    (output / "SHA256SUMS.txt").write_bytes(
        "".join(f"{digest((output / name).read_bytes())}  {name}\n"
                for name in sorted(checksum_paths)).encode("ascii")
    )
    template = (ROOT / "docs/site/index.html").read_text(encoding="utf-8")
    paths = {item["id"]: item["path"] for item in packages}
    page = (template.replace("@VERSION@", version)
            .replace("@REPO_ZIP@", repo_zip_name).replace("@INSTALLER_ZIP@", paths[INSTALLER]))
    (output / "index.html").write_bytes(page.encode("utf-8"))
    (output / "install.txt").write_bytes((ROOT / "INSTALL.md").read_bytes())
    (output / ".nojekyll").touch()
    links = PageLinks()
    links.feed(page)
    for link in links.links:
        if ":" not in link and not link.startswith("#"):
            relative = PurePosixPath(link)
            require(not relative.is_absolute() and ".." not in relative.parts
                    and (output / relative).is_file(), f"Defekter Download-Link: {link}")
    print(f"NovaMediaCenter {version}: {len(packages)} geprüfte ZIPs und Pages-Site in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Ausgabeverzeichnis außerhalb der Add-on-Quellen")
    args = parser.parse_args()
    default_version = (ROOT / "VERSION.txt").read_text(encoding="ascii").strip()
    build(args.output or ROOT / "builds" / default_version)
