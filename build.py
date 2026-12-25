#!/usr/bin/env python3
"""Builds Speed Media 2 for Chrome/Edge and Firefox into dist/.
Usage: python3 build.py"""
import json, shutil, zipfile
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).parent; SRC = ROOT / "src"; DIST = ROOT / "dist"
VERSION = "2.1.2"
MATCHES = ["https://www.youtube.com/*", "https://music.youtube.com/*", "https://m.youtube.com/*"]

def icon(targets):
    import math
    S = 512; ac = (217, 13, 26, 255); w = (255, 255, 255, 255)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S-1, S-1], radius=110, fill=ac)
    c, r = 256, 170
    d.ellipse([c-r, c-r, c+r, c+r], outline=w, width=40)          # mostrador
    for a in (0, 90, 180, 270):                                     # marcas 12, 3, 6, 9
        x1, y1 = c + (r-58)*math.sin(math.radians(a)), c - (r-58)*math.cos(math.radians(a))
        x2, y2 = c + (r-32)*math.sin(math.radians(a)), c - (r-32)*math.cos(math.radians(a))
        d.line([(x1, y1), (x2, y2)], fill=w, width=22)
    d.line([(c, c), (c, c-112)], fill=w, width=34)                  # ponteiro dos minutos (12)
    d.line([(c, c), (c+78, c+40)], fill=w, width=34)                # ponteiro das horas (~4)
    d.ellipse([c-26, c-26, c+26, c+26], fill=w)                     # centro
    for p, s in targets: im.resize((s, s), Image.LANCZOS).save(p)

def manifest(firefox):
    icons = {str(k): f"icons/icon{k}.png" for k in (16, 32, 48, 128)}
    m = {"manifest_version": 3, "name": "Speed Media 2", "version": VERSION,
         "description": "Velocidade de 0,25x a 4x, inclusive por canal, e ajustes para o YouTube: sem Shorts, modo teatro, sem distrações. Leve e sem rede.",
         "permissions": ["storage"], "icons": icons,
         "content_scripts": [{"matches": MATCHES, "js": ["content.js"], "css": ["yt.css"], "run_at": "document_start", "all_frames": False}],
         "action": {"default_title": "Speed Media 2", "default_popup": "popup.html", "default_icon": icons}}
    if firefox:
        m["browser_specific_settings"] = {"gecko": {"id": "speed-media-2@magnogl.com", "strict_min_version": "140.0",
                                                    "data_collection_permissions": {"required": ["none"]}},
            "gecko_android": {"strict_min_version": "142.0"}}
    return m

def zipdir(folder, dest, prefix=None):
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob("*")):
            r = p.relative_to(folder); z.write(p, Path(prefix) / r if prefix else r)

if DIST.exists(): shutil.rmtree(DIST)
for ff in (False, True):
    name = "speed-media-2" + ("-firefox" if ff else "")
    out = DIST / name; shutil.copytree(SRC, out); (out / "icons").mkdir()
    for f in ("fx.js", "fx.css"): shutil.copy(ROOT / "fx" / f, out / f)
    icon([(out / f"icons/icon{k}.png", k) for k in (16, 32, 48, 128)])
    shutil.copy(ROOT / "docs" / "LEIA-ME.md", out / "LEIA-ME.md")
    (out / "manifest.json").write_text(json.dumps(manifest(ff), indent=2, ensure_ascii=False), encoding="utf-8")
    zipdir(out, DIST / f"{name}.zip", None if ff else name)
    print("ok", name)
