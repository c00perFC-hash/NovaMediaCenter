"""Read local Kodi add-on metadata without changing the user profile."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET


def public_endpoint(value):
    try:
        parts = urlsplit(value or "")
    except ValueError:
        return None
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
        return None
    # Paths and query strings can contain credentials. Keep only the HTTPS origin.
    return "https://" + parts.hostname


def snapshot(profile, system):
    databases = sorted((profile / "userdata/Database").glob("Addons*.db"),
                       key=lambda p: p.stat().st_mtime, reverse=True)
    enabled, available = {}, {}
    if databases:
        with sqlite3.connect(databases[0].as_uri() + "?mode=ro&immutable=1", uri=True) as db:
            enabled = {key: (bool(state), origin or None) for key, state, origin
                       in db.execute("SELECT addonID,enabled,origin FROM installed")}
            for key, version, repo in db.execute(
                "SELECT addons.addonID, addons.version, repo.addonID "
                "FROM addons JOIN addonlinkrepo ON addons.id=addonlinkrepo.idAddon "
                "JOIN repo ON repo.id=addonlinkrepo.idRepo"
            ):
                available.setdefault(repo, []).append({"id": key, "version": version})
    settings = profile / "userdata/guisettings.xml"
    skin = None
    if settings.is_file():
        skin = ET.parse(settings).getroot().findtext('.//setting[@id="lookandfeel.skin"]')
    rows = {}
    for location in (system / "addons", profile / "addons"):
        for path in sorted(location.glob("*/addon.xml")):
            payload = path.read_bytes()
            try:
                root = ET.fromstring(payload)
            except ET.ParseError:
                continue
            key = root.get("id")
            if key != path.parent.name:
                continue
            meta = root.find("./extension[@point='xbmc.addon.metadata']")
            seen, origin = enabled.get(key, (None, None))
            row = {"id": key, "name": root.get("name"), "version": root.get("version"),
                   "provider": root.get("provider-name"), "enabled": seen, "origin": origin,
                   "sha256_addon_xml": hashlib.sha256(payload).hexdigest(),
                   "dependencies": [node.attrib for node in root.findall("./requires/import")],
                   "entry_points": [{"point": node.get("point"), "library": node.get("library"),
                                     "provides": node.findtext("provides")}
                                    for node in root.findall("extension")
                                    if node.get("point") != "xbmc.addon.metadata"]}
            if meta is not None:
                row.update(license=meta.findtext("license"), platform=meta.findtext("platform"),
                           source_origin=public_endpoint(meta.findtext("source")))
            repository = root.find("./extension[@point='xbmc.addon.repository']")
            if repository is not None:
                row["repository_origins"] = {name: sorted({endpoint for node in repository.iter(name)
                    if (endpoint := public_endpoint(node.text))}) for name in ("info", "checksum", "datadir")}
                row["cached_addons"] = available.get(key, [])
            rows[key] = row
    return {"schema": 1, "checked": "2026-12-17", "skin": skin, "addons": list(rows.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("program", type=Path)
    args = parser.parse_args()
    output = Path(__file__).resolve().parents[1] / "private-builds" / "kodi-inventory.json"
    output.parent.mkdir(exist_ok=True)
    inventory = snapshot(args.profile.resolve(), args.program.resolve())
    output.write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(inventory['addons'])} add-ons inventoried locally")
