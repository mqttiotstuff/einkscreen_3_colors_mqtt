#!/usr/bin/env python3
"""Checks the case and exports the STL files and the pictures of the documentation.

    uv run --with trimesh --with numpy --with scipy --with networkx python case/build.py

Pictures need a display. Add --no-images without one.
"""
import subprocess
import sys
from pathlib import Path

import trimesh

HERE = Path(__file__).resolve().parent
SCAD = HERE / "case.scad"
STL = HERE / "stl"
IMAGES = HERE.parent / "doc/images"
VARIANTS = {"soldered": 10, "jumpers": 20}


def openscad(out, part, *args, **defs):
    d = [f'-Dpart="{part}"'] + [f"-D{k}={v}" for k, v in defs.items()]
    r = subprocess.run(["openscad", "-o", str(out), *d, *args, str(SCAD)], capture_output=True, text=True)
    return r.returncode, r.stderr


def export(name, part, **defs):
    out = STL / f"{name}.stl"
    code, log = openscad(out, part, **defs)
    if code or "WARNING" in log:
        sys.exit(f"{name}: {log}")
    m = trimesh.load(out)
    pieces = len(m.split(only_watertight=False))
    size = " x ".join(f"{v:.1f}" for v in m.extents)
    print(f"{name:16} {size:24} {m.volume / 1000:6.1f} cm3  closed: {m.is_watertight}  pieces: {pieces}")
    if not m.is_watertight or pieces != 1:
        sys.exit(f"{name}: not printable")


STL.mkdir(exist_ok=True)
IMAGES.mkdir(parents=True, exist_ok=True)
for name, space, part in [(n, s, p) for n, s in VARIANTS.items() for p in ("clash", "stand_clash")]:
    out = STL / "clash.stl"
    out.unlink(missing_ok=True)
    code, log = openscad(out, part, pin_space=space)
    empty = "Current top level object is empty" in log
    if not empty:
        if not out.exists():
            sys.exit(log)
        m = trimesh.load(out)
        for p in m.split(only_watertight=False):
            print("  touch:", p.bounds.round(2).tolist())
        sys.exit(f"{name}, {part}: parts touch each other")
    print(f"{name}, {part}: no contact")

export("front", "front")
for name, space in VARIANTS.items():
    export(f"back_{name}", "back", pin_space=space)
    export(f"stand_{name}", "stand", pin_space=space)
export("button_test", "button_test")

if "--no-images" not in sys.argv:
    def picture(name, part, camera, **defs):
        code, log = openscad(IMAGES / f"{name}.png", part, f"--camera={camera}", "--imgsize=1400,1000", "--colorscheme=Tomorrow", "--viewall", "--autocenter", **defs)
        print(name, "ok" if code == 0 else log)

    picture("case-front", "assembly", "0,0,0,25,15,0,500")
    picture("case-exploded", "exploded", "0,0,0,62,0,28,500")
    picture("case-back", "back", "0,0,0,35,0,20,500")
    picture("case-front-inside", "front", "0,0,0,35,0,20,500")
    picture("case-section", "section", "0,0,0,90,0,0,500")
    picture("case-table", "table", "0,0,0,72,0,-28,500")
