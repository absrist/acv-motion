#!/usr/bin/env python3
"""Make one HyperFrames project per shot from _src/<shot>.html, with the shared _kit copied in.
Usage: python3 build.py [shot ...]   (no names = every file in _src)
"""
import json, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT, SRC = HERE / "_kit", HERE / "_src"

def build(name):
    src = SRC / f"{name}.html"
    proj = HERE / name
    (proj / "assets").mkdir(parents=True, exist_ok=True)
    for sub, dst in (("fonts", "fonts"),):
        shutil.copytree(KIT / sub, proj / "assets" / dst, dirs_exist_ok=True)
    kit = proj / "assets" / "kit"
    kit.mkdir(exist_ok=True)
    for f in ("kit.css", "kit.js"):
        shutil.copy2(KIT / f, kit / f)
    shutil.copytree(KIT / "data", kit / "data", dirs_exist_ok=True)
    aud = HERE / "_audio" / f"{name}_keys.wav"
    if aud.exists():
        (proj / "assets" / "audio").mkdir(exist_ok=True); shutil.copy2(aud, proj / "assets" / "audio" / aud.name)
    shutil.copy2(src, proj / "index.html")
    (proj / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True}}, indent=2))
    (proj / "package.json").write_text(json.dumps({"name": name, "private": True, "type": "module"}, indent=2))
    meta = proj / "meta.json"
    if not meta.exists():
        meta.write_text(json.dumps({"id": name, "name": f"Remix film {name}", "createdAt": "2026-12-17T00:00:00.000Z"}, indent=2))
    print("built", proj)

names = sys.argv[1:] or [p.stem for p in sorted(SRC.glob("*.html"))]
for n in names:
    build(n)
