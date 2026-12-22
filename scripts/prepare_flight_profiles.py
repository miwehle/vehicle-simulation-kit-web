"""Publish the Lake Tekapo package and flight profiles for the experimental app."""
import hashlib
from html import escape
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


def latest_tekapo_assets(pages):
    releases = sorted(
        (release for page in pages for release in page
         if release["tag_name"].startswith(RELEASE_PREFIX) and release["published_at"] and not release["draft"]),
        key=lambda item: item["published_at"], reverse=True,
    )
    if not releases:
        raise ValueError("No published Tekapo streaming release found")
    for release in releases:
        assets = [asset for asset in release["assets"]
                  if re.fullmatch(rf"{LANDSCAPE}-[0-9]+\.zip", asset["name"])]
        if assets:
            if len(assets) != 1 or assets[0]["state"] != "uploaded":
                raise ValueError(f"{release['tag_name']} must contain one uploaded Tekapo streaming ZIP")
            jpeg = assets[0]
            break
        if not any(re.fullmatch(rf"{LANDSCAPE}-[0-9]+-bc1-web-update\.zip", asset["name"])
                   and asset["state"] == "uploaded" for asset in release["assets"]):
            raise ValueError(f"{release['tag_name']} has neither a Tekapo streaming ZIP nor a web update")
    else:
        raise ValueError("No complete Tekapo JPEG package found for the flight profiles")
    def latest_bc1(suffix):
        versions = []
        for candidate in releases:
            for asset in candidate["assets"]:
                match = re.fullmatch(rf"{LANDSCAPE}-([0-9]+)-bc1{suffix}\.zip", asset["name"])
                if match and asset["state"] == "uploaded":
                    versions.append((int(match[1]), asset))
        return max(versions, key=lambda version: version[0], default=(0, None))

    _, bc1 = latest_bc1("")
    web_version, web = latest_bc1("-web")
    update_version, update = latest_bc1("-web-update")
    return jpeg, bc1, web, update if update_version >= web_version else None


def prepare(site, asset, bc1=None, bc1_web=None, bc1_update=None):
    extensions = site / "experimental/extensions"
    catalog_path = extensions / "catalog.yaml"
    if catalog_path.is_file():
        features = json.loads(catalog_path.read_text(encoding="utf-8"))
        catalog = {entry["id"]: entry for feature in features for entry in feature["extensions"]}
    else:
        # Already published exports still carry the previous catalog format.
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

    description = dict(id=LANDSCAPE, url=package.name, bytes=asset["size"], sha256=actual, texture_format="jpeg")
    for filename, aircraft, title in FLIGHTS:
        profile = dict(api=1, title=title, vehicle=aircraft, extension=aircraft, base=LANDSCAPE, package=description)
        (area / filename).write_text(json.dumps(profile) + "\n", encoding="utf-8", newline="\n")
    write_downloads(site, asset, bc1, bc1_web, bc1_update)


def write_downloads(site, jpeg, bc1, bc1_web, bc1_update=None):
    def download(format_id, name, asset):
        if asset is None:
            return f'<p id="{format_id}">{name} ist noch nicht veröffentlicht.</p>'
        url = escape(asset["browser_download_url"], quote=True)
        size = f'{round(asset["size"] / 1_000_000):,}'.replace(",", ".")
        return f'<p id="{format_id}"><a href="{url}">{name} herunterladen</a> ({size} MB)</p>'

    web = ""
    if bc1_web:
        link = download("bc1-web", "Tekapo-Paket für Web und Desktop (BC1)", bc1_web)
        web = f"{link}<p>Öffne in VeSKi die Workbench → Erweiterungen → Basisszenen-Installer. Wähle im Browser „Tekapo-Webpaket aus Datei installieren …“ und in der aktuellen Desktop-App „Aus Datei installieren …“.</p>"

    update = ""
    if bc1_update:
        update = download("bc1-update", "Kleines Tekapo-Update für Web und Desktop", bc1_update)
        update += "<p>Voraussetzung ist ein passendes installiertes Tekapo-Web-/Desktop-Paket und ein VeSKi-Installer mit Update-Unterstützung. Verwende denselben Datei-Dialog wie für das vollständige Paket.</p>"

    text = f"""<!doctype html>
<html lang="de">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lake Tekapo herunterladen</title>
<style>
body {{ font: 1.1rem/1.5 system-ui; max-width: 42rem; margin: 3rem auto; padding: 0 1rem; color-scheme: dark; background: #101923; color: #eef4fa; }}
a {{ color: #65d8ff; }} p:target {{ border-inline-start: .2rem solid #65d8ff; padding-inline-start: .75rem; }}
</style>
<h1>Lake Tekapo herunterladen</h1>
{web}
{update}
{download("bc1", "BC1 · Komplettpaket für ältere Desktop-Versionen", bc1)}
{download("jpeg", "JPEG", jpeg)}
<p>Wähle das Komplettpaket oder das JPEG-Paket in VeSKi unter Workbench → Erweiterungen → Basisszenen-Installer → Aus Datei installieren aus.</p>
</html>
"""
    (site / "tekapo-downloads.html").write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    prepare(Path("site"), *latest_tekapo_assets(json.load(sys.stdin)))
