"""Check Nova releases from the published Pages origin."""
from contextlib import closing
import hashlib
import json
from urllib.parse import urljoin

from .state import VERSION_PATTERN

BASE = "https://c00perfc-hash.github.io/NovaMediaCenter/"
INSTALLER = "script.novamedia.installer"
MAX_MANIFEST = 128 * 1024
MAX_BUNDLE = 64 * 1024 * 1024


def release(vfs, installed_version):
    with closing(vfs.File(BASE + "version.json")) as source:
        payload = bytes(source.readBytes(MAX_MANIFEST + 1))
    if not payload or len(payload) > MAX_MANIFEST:
        raise ValueError("Versionsmanifest leer oder zu groß.")
    data = json.loads(payload)
    version = data.get("version", "")
    if not isinstance(version, str) or not VERSION_PATTERN.fullmatch(version) or data.get("kodi_major") != 21:
        raise ValueError("Versionsmanifest passt nicht zu Kodi 21.")
    if tuple(map(int, version.split("."))) <= tuple(map(int, installed_version.split("."))):
        return None
    item = next((p for p in data.get("packages", []) if p.get("id") == INSTALLER), None)
    if item is None:
        raise ValueError("Installer fehlt im Versionsmanifest.")
    expected_path = f"addons/{INSTALLER}/{INSTALLER}-{version}.zip"
    if (item.get("path") != expected_path or item.get("url") != urljoin(BASE, expected_path)
            or type(item.get("bytes")) is not int or not 0 < item["bytes"] <= MAX_BUNDLE
            or not isinstance(item.get("sha256"), str) or len(item["sha256"]) != 64):
        raise ValueError("Unzulässige Paketangaben im Versionsmanifest.")
    return version, item


def verify_release(vfs, item):
    digest = hashlib.sha256()
    size = 0
    with closing(vfs.File(item["url"])) as source:
        while True:
            block = source.readBytes(64 * 1024)
            if not block:
                break
            size += len(block)
            if size > item["bytes"]:
                raise ValueError("Update-Paket ist größer als angekündigt.")
            digest.update(block)
    if size != item["bytes"] or digest.hexdigest() != item["sha256"]:
        raise ValueError("Update-Paket stimmt nicht mit der veröffentlichten SHA-256 überein.")
