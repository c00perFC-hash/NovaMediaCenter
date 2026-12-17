"""Validate and package the first-party Nova add-ons and static Pages site."""
import argparse
import ast
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://c00perfc-hash.github.io/NovaMediaCenter/"
INSTALLER = "script.novamedia.installer"
REPO = "repository.novamedia"
SKIN = "skin.novamedia"
SOURCES = {SKIN: ROOT / "skins" / SKIN, INSTALLER: ROOT / "installer" / INSTALLER,
           REPO: ROOT / "repository" / REPO}
FIXED_DATE = (2026, 12, 17, 0, 0, 0)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data, algorithm="sha256"):
    if algorithm == "md5":
        return hashlib.md5(data, usedforsecurity=False).hexdigest()
    return hashlib.sha256(data).hexdigest()


def package_files(source):
    return {path.relative_to(source).as_posix(): path.read_bytes()
            for path in source.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"}


def validate_sources(version, documents, catalog, config):
    for addon_id, root in documents.items():
        require(root.tag == "addon" and root.get("id") == addon_id and root.get("version") == version,
                f"ID oder Version stimmt nicht: {addon_id}")
        require(root.find("./extension[@point='xbmc.addon.metadata']/license").text
                == ("GPL-2.0-only AND CC-BY-SA-4.0" if addon_id == SKIN else "MIT"),
                f"Lizenz fehlt: {addon_id}")
    program = documents[INSTALLER].find("./extension[@point='xbmc.python.script']")
    require(program.get("library") == "default.py" and (SOURCES[INSTALLER] / "default.py").is_file(),
            "Falscher Installer-Einstiegspunkt")
    directory = documents[REPO].find("./extension[@point='xbmc.addon.repository']/dir")
    for tag, suffix in (("info", "addons.xml"), ("checksum", "addons.xml.md5"), ("datadir", "")):
        require(directory.findtext(tag) == BASE + "addons/" + suffix, f"Falscher Repository-Link: {tag}")
    require(config["kodi_major"] == 21, "Ungültiges Omega-Profil")
    native_home = documents[SKIN].find("./extension[@point='xbmc.gui.skin']/res").get("folder")
    home = ET.parse(SOURCES[SKIN] / native_home / "Home.xml").getroot()
    tiles = home.findall(".//control[@type='button']")
    require([tile.findtext("label") for tile in tiles] == ["Filme", "Serien", "Favoriten", "System", "Beenden"],
            "Personal Edition benötigt fünf Hauptkacheln")
    require(tiles[-1].findtext("onclick") == "Quit()", "Beenden muss Kodi direkt schließen")
    ids = {tile.get("id") for tile in tiles}
    require(home.findtext("defaultcontrol") in ids, "Ungültiger Startfokus")
    for tile in tiles:
        require(tile.findtext("onclick") and all(tile.findtext(direction) in ids
                for direction in ("onleft", "onright", "onup", "ondown")), "Ungültige Kachelnavigation")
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
    config_path = ROOT / "configs" / "omega.json"
    catalog_path = ROOT / "addons" / "catalog.json"
    documents = {key: ET.parse(path / "addon.xml").getroot() for key, path in SOURCES.items()}
    validate_sources(version, documents, json.loads(catalog_path.read_bytes()),
                     json.loads(config_path.read_bytes()))
    output.mkdir(parents=True, exist_ok=True)
    packages = []
    locked = json.loads((ROOT / "addons" / "bundle.lock.json").read_bytes())["packages"]
    bundled_files = {}
    seen = {"xbmc.gui", "xbmc.python", "kodi.resource", "script.module.pil"}
    for record in locked:
        name = f"{record['id']}-{record['version']}.zip"
        require(record["filename"] == name and "/" not in name and "\\" not in name,
                f"Ungültiger Paketname: {name}")
        blob = (ROOT / "addons" / "vendor" / name).read_bytes()
        require(len(blob) == record["bytes"] and digest(blob) == record["sha256"],
                f"Originalpaket stimmt nicht mit Lock überein: {name}")
        require(record["license_files"] and record["platform"] == "all",
                f"Lizenztext oder Architekturfreigabe fehlt: {name}")
        with zipfile.ZipFile(ROOT / "addons" / "vendor" / name) as archive:
            require(set(record["license_files"]) <= set(archive.namelist()), f"Lizenz fehlt: {name}")
        require(all(dep["optional"] or dep["id"] in seen for dep in record["dependencies"]),
                f"Fehlende oder falsch sortierte Abhängigkeit: {name}")
        seen.add(record["id"])
        bundled_files[f"resources/build/{name}"] = blob
    for addon_id, location in SOURCES.items():
        files = package_files(location)
        if addon_id != SKIN:
            files["LICENSE"] = (ROOT / "LICENSE").read_text(encoding="utf-8").encode("utf-8")
        if addon_id == INSTALLER:
            files.update({
                "resources/omega.json": config_path.read_bytes(),
                "resources/catalog.json": catalog_path.read_bytes(),
            })
            files.update(bundled_files)
            skin = next(package for package in packages if package["id"] == SKIN)
            skin_path = output / skin["path"]
            files[f"resources/build/{skin_path.name}"] = skin_path.read_bytes()
            skin_record = {**skin, "filename": skin_path.name, "platform": "all",
                           "name": "Nova Skin", "category": "skin", "stable": version,
                           "license": "GPL-2.0-only AND CC-BY-SA-4.0",
                           "dependencies": [{"id": "xbmc.gui", "minimum": "5.17.0", "optional": False}]}
            files["resources/build/bundle.lock.json"] = (
                json.dumps({"schema": 1, "packages": locked + [skin_record]},
                           ensure_ascii=False, indent=2) + "\n").encode()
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
    installer_zip = next(item for item in packages if item["id"] == INSTALLER)
    build_name = installer_zip["path"]
    manifest = {"schema": 1, "version": version, "released": "2026-12-17", "kodi_major": 21,
                "platforms": ["windows-x64", "android-armv7", "android-arm64"],
                "packages": packages, "bundle": {"path": build_name, "url": BASE + build_name,
                  "bytes": installer_zip["bytes"], "sha256": installer_zip["sha256"],
                  "bundled_components": len(locked) + 1}}
    (output / "version.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode("utf-8"))
    for name in ("bundle.lock.json", "catalog-reviewed.json", "addon-catalog.json", "repository-catalog.json"):
        (output / name).write_bytes((ROOT / "addons" / name).read_bytes())
    checksum_paths = ["addons/addons.xml", "addons/addons.xml.md5", "version.json",
                      "bundle.lock.json", "catalog-reviewed.json", "addon-catalog.json", "repository-catalog.json", repo_zip_name]
    checksum_paths.extend(item["path"] for item in packages)
    for asset in documents[SKIN].findall("./extension/assets/*"):
        filename = asset.text
        if not filename:
            continue
        relative = f"addons/{SKIN}/{filename}"
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((SOURCES[SKIN] / filename).read_bytes())
        checksum_paths.append(relative)
    (output / "SHA256SUMS.txt").write_bytes(
        "".join(f"{digest((output / name).read_bytes())}  {name}\n"
                for name in sorted(checksum_paths)).encode("ascii")
    )
    template = (ROOT / "docs/site/index.html").read_text(encoding="utf-8")
    paths = {item["id"]: item["path"] for item in packages}
    page = (template.replace("@VERSION@", version)
            .replace("@REPO_ZIP@", repo_zip_name).replace("@INSTALLER_ZIP@", paths[INSTALLER]))
    page = (page.replace("@BUILD_ZIP@", build_name)
            .replace("@BUILD_SIZE@", f"{installer_zip['bytes'] / (1024 * 1024):.1f} MiB"))
    for name in ("CHANGELOG.md", "ADDON_COMPATIBILITY.md", "INSTALL.md"):
        (output / name).write_bytes((ROOT / name).read_bytes())
    screenshots = ROOT / "screenshots" / version
    if not screenshots.is_dir():
        screenshots = screenshots.parent
    cards = []
    for name in ("home", "movies", "series", "favorites", "system", "intro"):
        source = screenshots / f"{name}.png"
        if source.is_file():
            destination = output / "screenshots" / source.name
            destination.parent.mkdir(exist_ok=True)
            destination.write_bytes(source.read_bytes())
            cards.append(f'<a href="screenshots/{source.name}">{name}.png</a>')
    page = page.replace("@SCREENSHOTS@", '<p>' + ' · '.join(cards) + '</p>' if cards else '')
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
