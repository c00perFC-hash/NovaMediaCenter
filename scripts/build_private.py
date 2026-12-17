"""Create the local-only Nova universal installer with the verified Nova repository."""
import hashlib
import io
import json
from pathlib import Path
import zipfile

from build_release import ROOT, INSTALLER, REPO, FIXED_DATE, build


def main():
    version = (ROOT / "VERSION.txt").read_text().strip()
    local = ROOT / "private-builds"
    local.mkdir(exist_ok=True)
    public = ROOT / "builds" / version
    build(public)
    manifest = json.loads((public / "version.json").read_bytes())
    indexed = {record["id"]: record for record in manifest["packages"]}
    installer = indexed[INSTALLER]
    repo = indexed[REPO]
    source = (public / installer["path"]).read_bytes()
    repository = (public / repo["path"]).read_bytes()
    with zipfile.ZipFile(io.BytesIO(source)) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    prefix = f"{INSTALLER}/resources/build/"
    lock_name = prefix + "bundle.lock.json"
    lock = json.loads(files[lock_name])
    filename = Path(repo["path"]).name
    lock["packages"].append({"id": REPO, "filename": filename, "version": version,
                             "sha256": repo["sha256"], "bytes": len(repository), "platform": "all",
                             "license": "MIT", "category": "repository", "dependencies": []})
    files[lock_name] = (json.dumps(lock, indent=2, ensure_ascii=False) + "\n").encode()
    files[prefix + filename] = repository
    target = local / f"NovaMediaCenter-Build-{version}-Private-Universal.zip"
    with zipfile.ZipFile(target, "w") as archive:
        for name, payload in sorted(files.items()):
            entry = zipfile.ZipInfo(name, FIXED_DATE)
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, payload, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        for item in lock["packages"]:
            assert hashlib.sha256(archive.read(prefix + item["filename"])).hexdigest() == item["sha256"]
    checksum = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".zip.sha256").write_text(checksum + "\n", encoding="ascii")
    print(f"{target}: {target.stat().st_size} bytes, SHA-256 {checksum}")


if __name__ == "__main__":
    main()
