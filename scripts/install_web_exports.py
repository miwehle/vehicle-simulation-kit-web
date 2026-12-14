"""Install the tested Web ZIPs in the Pages staging directory."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile


def install(archive_path, destination, build, expected_sha):
    with archive_path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected_sha:
            raise ValueError(f"{build}: web export checksum mismatch")
    with ZipFile(archive_path) as archive:
        index = archive.read("index.html")
        if f"build-{build}.js".encode() not in index:
            raise ValueError(f"{build}: inconsistent web entry point")
        if f"build-{build}.pck" not in archive.namelist():
            raise ValueError(f"{build}: missing Godot data package")
        for entry in archive.infolist():
            name = PurePosixPath(entry.filename)
            if set(name.parts) & {"..", ".git", ".gdmaim", "experimental"} or name.is_absolute() or "\\" in entry.filename:
                raise ValueError(f"{build}: unexpected exported path {entry.filename}")
            if name.suffix in {".gd", ".map"}:
                raise ValueError(f"{build}: unexpected source file {entry.filename}")
            if entry.is_dir():
                continue
            target = destination.joinpath(*name.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(entry) as source, target.open("wb") as file:
                shutil.copyfileobj(source, file)


def main(repository, manifests, site):
    for channel in ("stable", "experimental"):
        manifest = manifests / f"{channel}.json"
        if not manifest.is_file():
            continue
        data = json.loads(manifest.read_text(encoding="utf-8"))
        build = data["build"]
        digest = data["sha256"]
        if not re.fullmatch(r"[a-f0-9]{12}", build) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise ValueError(f"Invalid Web build manifest: {manifest}")
        tag = data["tag"]
        if not re.fullmatch(rf"web-{channel}-{build}-[0-9]+-[0-9]+", tag):
            raise ValueError(f"Invalid Web release tag: {manifest}")
        with tempfile.TemporaryDirectory(prefix="pages-web-") as directory:
            archive = Path(directory) / "web-export.zip"
            subprocess.run(
                ["curl", "--fail", "--location", "--retry", "3", "--output", str(archive),
                 f"https://github.com/{repository}/releases/download/{tag}/web-export.zip"],
                check=True,
            )
            install(archive, site if channel == "stable" else site / "experimental", build, digest)


if __name__ == "__main__":
    repository, manifests, site = sys.argv[1:]
    main(repository, Path(manifests), Path(site))
