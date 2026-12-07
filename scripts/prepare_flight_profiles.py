"""Publish the Lake Tekapo package and flight profiles for the experimental app."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

LANDSCAPE = "tekapo_full_detail_streaming"
RELEASE_PREFIX = "bases-tekapo-full-detail-streaming-"
FLIGHTS = (
    ("flight.json", "cessna172", "Cessna 172P am Lake Tekapo"),
    ("f15-flight.json", "f15", "F-15C am Lake Tekapo"),
)


def latest_tekapo_asset(pages):
    releases = (release for page in pages for release in page
                if release["tag_name"].startswith(RELEASE_PREFIX) and release["published_at"] and not release["draft"])
    release = max(releases, key=lambda item: item["published_at"], default=None)
    if release is None:
        raise ValueError("No published Tekapo streaming release found")
    assets = [asset for asset in release["assets"]
              if re.fullmatch(rf"{LANDSCAPE}-[0-9]+\.zip", asset["name"])]
    if len(assets) != 1 or assets[0]["state"] != "uploaded":
        raise ValueError(f"{release['tag_name']} must contain one uploaded Tekapo streaming ZIP")
    return assets[0]


def prepare(site, asset):
    extensions = site / "experimental/extensions"
    catalog = json.loads((extensions / "catalog.json").read_text(encoding="utf-8"))
    for extension in ("base_scene_installer", *(id for _, id, _ in FLIGHTS)):
        package = catalog.get(extension, {}).get("url")
        if not package or not (extensions / package).is_file():
            raise ValueError(f"The experimental build is missing the {extension} package")

    digest = asset.get("digest") or ""
    if not re.fullmatch(r"sha256:[a-f0-9]{64}", digest):
        raise ValueError("The Tekapo release asset has no SHA-256 digest")
    area = site / "experimental-landscape"
    area.mkdir(exist_ok=True)
    package = area / asset["name"]
    subprocess.run(["curl", "--fail", "--location", "--retry", "3", "--output", str(package),
                    asset["browser_download_url"]], check=True)
    with package.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if package.stat().st_size != asset["size"] or digest != "sha256:" + actual:
        raise ValueError("The Tekapo ZIP differs from the release metadata")
    with zipfile.ZipFile(package) as archive:
        manifest = json.loads(archive.read("manifest.json"))
    if manifest["api"] != 1 or manifest["id"] != LANDSCAPE or LANDSCAPE not in manifest["bases"]:
        raise ValueError("The Tekapo ZIP does not provide the expected landscape")

    description = dict(id=LANDSCAPE, url=package.name, bytes=asset["size"], sha256=actual)
    for filename, aircraft, title in FLIGHTS:
        profile = dict(api=1, title=title, vehicle=aircraft, extension=aircraft, base=LANDSCAPE, package=description)
        (area / filename).write_text(json.dumps(profile) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    prepare(Path("site"), latest_tekapo_asset(json.load(sys.stdin)))
