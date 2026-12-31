#!/usr/bin/env python3
"""Build a Kodi repository from the text skin sources in this repo."""
import base64
import hashlib
import io
import json
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "skin-src"
REPO = ROOT / "repo"
FONTS = {
    "Inter-Regular.ttf": "https://cdn.jsdelivr.net/fontsource/fonts/inter@5.2.8/latin-400-normal.ttf",
    "Inter-Medium.ttf": "https://cdn.jsdelivr.net/fontsource/fonts/inter@5.2.8/latin-500-normal.ttf",
    "Inter-SemiBold.ttf": "https://cdn.jsdelivr.net/fontsource/fonts/inter@5.2.8/latin-600-normal.ttf",
    "Inter-Bold.ttf": "https://cdn.jsdelivr.net/fontsource/fonts/inter@5.2.8/latin-700-normal.ttf",
}


def assemble(dest: Path):
    manifest = json.loads((SRC / "manifest.json").read_text())
    for item in manifest:
        if "b64" in item:
            blob = "".join((SRC / name).read_text() for name in item["b64"])
            raw = base64.b64decode(blob)
        else:
            raw = "".join((SRC / name).read_text() for name in item["text"]).encode()
        target = dest / item["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    font_dir = dest / "fonts"
    font_dir.mkdir(parents=True, exist_ok=True)
    for name, url in FONTS.items():
        path = font_dir / name
        if path.exists() and path.stat().st_size > 1000:
            continue
        path.write_bytes(urllib.request.urlopen(url, timeout=60).read())

def main():
    skin = ROOT / ".skin-build" / "skin.lumen"
    if skin.exists():
        import shutil
        shutil.rmtree(skin.parent)
    assemble(skin)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in skin.rglob("*"):
            if path.is_file():
                zf.write(path, Path("skin.lumen") / path.relative_to(skin))
    raw = buf.getvalue()
    skin_xml = zipfile.ZipFile(io.BytesIO(raw)).read("skin.lumen/addon.xml").decode()
    version = skin_xml.split('<addon id="skin.lumen" version="', 1)[1].split('"', 1)[0]
    REPO.mkdir(parents=True, exist_ok=True)
    skin_dir = REPO / "skin.lumen"
    skin_dir.mkdir(parents=True, exist_ok=True)
    (skin_dir / f"skin.lumen-{version}.zip").write_bytes(raw)
    repo_xml = """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
<addon id=\"repository.lumen\" name=\"Lumen Repository\" version=\"1.0.0\" provider-name=\"Lumen\">
  <extension point=\"xbmc.addon.repository\" name=\"Lumen Repository\">
    <info compressed=\"false\">https://raw.githubusercontent.com/unknownvampyre/lumen/main/repo/addons.xml</info>
    <checksum>https://raw.githubusercontent.com/unknownvampyre/lumen/main/repo/addons.xml.md5</checksum>
    <datadir zip=\"true\">https://raw.githubusercontent.com/unknownvampyre/lumen/main/repo/</datadir>
  </extension>
  <extension point=\"xbmc.addon.metadata\">
    <summary lang=\"en_GB\">Updates for Lumen, the Silo skin</summary>
    <description lang=\"en_GB\">Install this once. Kodi then updates the Lumen skin by itself.</description>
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
    write_install_page(version, repo_zip, skin_dir / f"skin.lumen-{version}.zip")
    print("published", version, pack.stat().st_size)


def write_install_page(version, repo_zip, skin_zip):
    """HTML index Kodi can browse. Link text must match the href or Kodi hides the file.

    skin.lumen.zip and repository.lumen.zip never change names. Kodi on the box
    fails a github.com/raw link because that address bounces once, and it fails
    the previous version the moment that file is deleted.
    """
    docs = ROOT / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    (docs / ".nojekyll").write_text("")
    previous = None
    for path in sorted(docs.glob("skin.lumen-*.zip")):
        if path.name != f"skin.lumen-{version}.zip":
            previous = (path.name, path.read_bytes())
    for old in docs.glob("*.zip"):
        old.unlink()
    repo_raw = Path(repo_zip).read_bytes()
    skin_raw = Path(skin_zip).read_bytes()
    files = [
        ("repository.lumen.zip", repo_raw),
        ("skin.lumen.zip", skin_raw),
        ("repository.lumen-1.0.0.zip", repo_raw),
        (f"skin.lumen-{version}.zip", skin_raw),
    ]
    if previous:
        files.append(previous)
    lines = []
    for name, raw in files:
        (docs / name).write_bytes(raw)
        lines.append(f'<a href="{name}">{name}</a>  {len(raw)}')
    page = (
        "<html>\n<head><title>Index of /lumen/</title></head>\n<body>\n"
        "<h1>Index of /lumen/</h1>\n<pre>\n"
        + "\n".join(lines)
        + "\n</pre>\n</body>\n</html>\n"
    )
    (docs / "index.html").write_text(page)


if __name__ == "__main__":
    main()
