#!/usr/bin/env python3
"""Turn the checked-in skin zip into a Kodi repository Kodi can update from."""
import base64
import hashlib
import io
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = ROOT / "payload"
REPO = ROOT / "repo"


def skin_zip_bytes():
    parts = sorted(PAYLOAD.glob("part*.b64"))
    if not parts:
        raise SystemExit("payload/part*.b64 is missing")
    blob = "".join(part.read_text() for part in parts)
    return base64.b64decode(blob)


def addon_xml_from_zip(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        name = next(n for n in zf.namelist() if n.endswith("addon.xml"))
        return zf.read(name).decode("utf-8")


def main():
    raw = skin_zip_bytes()
    skin_xml = addon_xml_from_zip(raw)
    root = ET.fromstring(skin_xml)
    version = root.attrib["version"]
    REPO.mkdir(parents=True, exist_ok=True)
    skin_dir = REPO / "skin.lumen"
    skin_dir.mkdir(parents=True, exist_ok=True)
    (skin_dir / f"skin.lumen-{version}.zip").write_bytes(raw)

    repo_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<addon id="repository.lumen" name="Lumen Repository" version="1.0.0" provider-name="Lumen">
  <extension point="xbmc.addon.repository" name="Lumen Repository">
    <info compressed="false">https://raw.githubusercontent.com/unknownvampyre/lumen/main/repo/addons.xml</info>
    <checksum>https://raw.githubusercontent.com/unknownvampyre/lumen/main/repo/addons.xml.md5</checksum>
    <datadir zip="true">https://raw.githubusercontent.com/unknownvampyre/lumen/main/repo/</datadir>
  </extension>
  <extension point="xbmc.addon.metadata">
    <summary lang="en_GB">Updates for Lumen, the Silo skin</summary>
    <description lang="en_GB">Install this once. Kodi then updates the Lumen skin by itself.</description>
    <platform>all</platform>
  </extension>
</addon>
"""
    repo_dir = REPO / "repository.lumen"
    repo_dir.mkdir(parents=True, exist_ok=True)
    repo_zip = repo_dir / "repository.lumen-1.0.0.zip"
    with zipfile.ZipFile(repo_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("repository.lumen/addon.xml", repo_xml)

    addons = "<addons>\n" + skin_xml.strip() + "\n" + repo_xml.strip() + "\n</addons>\n"
    (REPO / "addons.xml").write_text(addons)
    (REPO / "addons.xml.md5").write_text(hashlib.md5(addons.encode()).hexdigest() + "\n")

    pack = ROOT / "install-pack.zip"
    with zipfile.ZipFile(pack, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(repo_zip, "repository.lumen-1.0.0.zip")
        zf.write(skin_dir / f"skin.lumen-{version}.zip", f"skin.lumen-{version}.zip")
    print("published", version, pack.stat().st_size)


if __name__ == "__main__":
    main()
