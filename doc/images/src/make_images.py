#!/usr/bin/env python3
"""Draws the wiring diagram and the dimension drawings. Needs Pillow and OpenSCAD.

    python3 doc/images/src/make_images.py
"""
import re
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "doc/images"
S = 2
INK, GREY, DIM, BG = "#22272e", "#8a9099", "#2c5d9b", "#ffffff"


def font(size, bold=False):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf", size * S)


class Page:
    def __init__(self, w, h):
        self.size = (w, h)
        self.im = Image.new("RGB", (w * S, h * S), BG)
        self.d = ImageDraw.Draw(self.im)

    def line(self, pts, c=INK, w=2):
        self.d.line([(x * S, y * S) for x, y in pts], fill=c, width=int(w * S), joint="curve")

    def rect(self, x, y, w, h, fill=None, c=INK, lw=2, r=0):
        self.d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], r * S, fill=fill, outline=c, width=int(lw * S))

    def circle(self, x, y, r, fill=None, c=INK, lw=2):
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill, outline=c, width=int(lw * S))

    def text(self, x, y, s, size=14, c=INK, anchor="mm", bold=False, bg=None):
        f = font(size, bold)
        if bg:
            b = self.d.textbbox((x * S, y * S), s, font=f, anchor=anchor)
            self.d.rectangle([b[0] - 6, b[1] - 4, b[2] + 6, b[3] + 4], fill=bg)
        self.d.text((x * S, y * S), s, font=f, fill=c, anchor=anchor)

    def tip(self, x, y, dx, dy):
        a, b = 8, 3
        self.d.polygon([(x * S, y * S), ((x - a * dx + b * dy) * S, (y - a * dy + b * dx) * S), ((x - a * dx - b * dy) * S, (y - a * dy - b * dx) * S)], fill=DIM)

    def hdim(self, x0, x1, y, label, ref=None):
        if ref is not None:
            for x in (x0, x1):
                self.line([(x, ref), (x, y + (6 if y > ref else -6))], DIM, 0.7)
        self.line([(x0, y), (x1, y)], DIM, 1.2)
        self.tip(x0, y, -1, 0)
        self.tip(x1, y, 1, 0)
        self.text((x0 + x1) / 2, y, label, 13, DIM, bg=BG)

    def vdim(self, y0, y1, x, label, ref=None):
        if ref is not None:
            for y in (y0, y1):
                self.line([(ref, y), (x + (6 if x > ref else -6), y)], DIM, 0.7)
        self.line([(x, y0), (x, y1)], DIM, 1.2)
        self.tip(x, y0, 0, -1)
        self.tip(x, y1, 0, 1)
        self.text(x, (y0 + y1) / 2, label, 13, DIM, bg=BG)

    def save(self, name):
        self.im.resize(self.size, Image.LANCZOS).save(OUT / name, optimize=True)
        print(name)


def scad_values(**defs):
    names = "out_w out_h depth wall in_w in_h act active window_margin pad_x pad_y pad_d pad_pitch case_screws mod_screws key_x key_y esp_y esp_z esp mod_z face_in front_t split mod_pos mod glass glass_pos".split()
    f = ROOT / "case/_values.scad"
    f.write_text("include <case.scad>\npart = \"\";\n" + "\n".join(f"echo({n}={n});" for n in names))
    try:
        log = subprocess.run(["openscad", "-o", str(ROOT / "case/_values.echo"), *[f"-D{k}={v}" for k, v in defs.items()], str(f)], capture_output=True, text=True)
        text = (ROOT / "case/_values.echo").read_text()
    finally:
        f.unlink()
        (ROOT / "case/_values.echo").unlink(missing_ok=True)
    return {n: eval(re.search(rf"^ECHO: {n} = (.*)$", text, re.M)[1]) for n in names}


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def front_view(v):
    k, ox, oy = 6, 130, 110
    p = Page(1060, 760)
    X = lambda x: ox + (x + v["wall"]) * k
    Y = lambda y: oy + (v["in_h"] + v["wall"] - y) * k
    left, right, top, bottom = X(-v["wall"]), X(v["in_w"] + v["wall"]), Y(v["in_h"] + v["wall"]), Y(-v["wall"])
    p.text(530, 26, "Front view, in mm", 20, bold=True)
    p.rect(left, top, right - left, bottom - top, "#f3efe4", r=4 * k)
    m = v["window_margin"]
    a, s = v["act"], v["active"]
    wx0, wx1, wy0, wy1 = X(a[0] - m), X(a[0] + s[0] + m), Y(a[1] + s[1] + m), Y(a[1] - m)
    p.rect(wx0, wy0, wx1 - wx0, wy1 - wy0, "#fff")
    p.text((wx0 + wx1) / 2, (wy0 + wy1) / 2 - 12, "window", 16)
    p.text((wx0 + wx1) / 2, (wy0 + wy1) / 2 + 14, f"picture: {n(s[0])} × {n(s[1])}, 400 × 300 pixels", 13, GREY)
    for i, y in enumerate(v["pad_y"]):
        p.circle(X(v["pad_x"]), Y(y), v["pad_d"] / 2 * k, "#fff")
        p.text(X(v["pad_x"]), Y(y), str(i + 1), 18)
    for x, y in v["case_screws"]:
        p.circle(X(x), Y(y), 1.7 * k, None, GREY, 1)
    for x, y in v["mod_screws"]:
        p.circle(X(x), Y(y), 1.25 * k, None, GREY, 1)
    p.hdim(left, right, bottom + 90, n(v["out_w"]), bottom)
    p.hdim(left, wx0, bottom + 40, n((wx0 - left) / k), bottom)
    p.hdim(wx0, wx1, bottom + 40, n((wx1 - wx0) / k), bottom)
    p.hdim(X(v["pad_x"]), right, bottom + 40, n((right - X(v["pad_x"])) / k), bottom)
    p.vdim(top, bottom, left - 90, n(v["out_h"]), left)
    p.vdim(wy0, wy1, left - 40, n((wy1 - wy0) / k), left)
    p.vdim(wy1, bottom, left - 40, n((bottom - wy1) / k), left)
    p.vdim(Y(v["pad_y"][0]), Y(v["pad_y"][1]), right + 40, n(v["pad_pitch"]), right)
    p.vdim(top, Y(v["pad_y"][0]), right + 40, n((Y(v["pad_y"][0]) - top) / k), right)
    ms = v["mod_screws"]
    p.hdim(X(ms[0][0]), X(ms[2][0]), top - 28, f"module screws {n(ms[2][0] - ms[0][0])}", top)
    p.text(530, 742, "Grey circles: screws, hidden behind the front (2 × M3 on the right, 4 × M2.5 for the module)", 12, GREY)
    p.save("dimensions-front.png")


def back_view(v, w):
    k, ox, oy = 5, 110, 90
    p = Page(1060, 640)
    p.text(400, 26, "Back view, in mm", 20, bold=True)
    X = lambda x: ox + (v["in_w"] + v["wall"] - x) * k
    Y = lambda y: oy + (v["in_h"] + v["wall"] - y) * k
    left, right, top, bottom = X(v["in_w"] + v["wall"]), X(-v["wall"]), Y(v["in_h"] + v["wall"]), Y(-v["wall"])
    p.rect(left, top, right - left, bottom - top, "#e6ebef", r=4 * k)
    ky = v["key_y"]
    for x in v["key_x"]:
        p.rect(X(x) - 2.2 * k, Y(ky + 8.2), 4.4 * k, 8.2 * k, "#fff", r=2.2 * k)
        p.circle(X(x), Y(ky), 4.5 * k, "#fff")
    for x, y in v["case_screws"]:
        p.circle(X(x), Y(y), 3.2 * k, "#fff")
    kx = sorted(X(x) for x in v["key_x"])
    p.hdim(kx[0], kx[1], Y(ky) + 60, n((kx[1] - kx[0]) / k), Y(ky))
    p.vdim(top, Y(ky + 6), right + 40, n((Y(ky + 6) - top) / k), right)
    p.text((left + right) / 2, Y(20), "2 slots for wall screws: head 5 to 8.5, body 4 at most", 13, GREY)
    p.hdim(left, right, bottom + 40, n(v["out_w"]), bottom)
    # side views
    x = 880
    p.text(x + 60, 26, "Side", 20, bold=True)
    for i, (q, label) in enumerate(((v, "soldered"), (w, "jumpers"))):
        y0 = 90 + i * 270
        kk = 2.4
        h, d = q["out_h"] * kk, q["depth"] * kk
        p.rect(x, y0, d, h, "#e6ebef", r=4)
        p.rect(x + q["split"] * kk, y0, (q["depth"] - q["split"]) * kk, h, "#f3efe4", r=2)
        zc = q["esp_z"] + q["esp"][2] + 1.6
        yc = y0 + (q["in_h"] + q["wall"] - q["esp_y"]) * kk
        p.rect(x + (zc - 4) * kk, yc - 13.5 * kk, 8 * kk, 27 * kk, "#fff")
        p.hdim(x, x + d, y0 + h + 22, n(q["depth"]), y0 + h)
        p.text(x + d / 2, y0 - 12, label, 13, GREY)
    p.text(530, 622, "Left side seen from the front: opening 27 × 8 for the USB-C cable", 12, GREY)
    p.save("dimensions-back.png")


# One side of the DevKitC-1, from the antenna to the USB ports
PINS = "3V3 3V3 RST 4 5 6 7 15 16 17 18 8 3 46 9 10 11 12 13 14 5V G".split()
EPD = [("VCC", 0, "#c0392b"), ("GND", 21, "#333333"), ("DIN", 16, "#2c5d9b"), ("CLK", 17, "#d4a017"), ("CS", 15, "#e07b1a"), ("DC", 18, "#2e7d4f"), ("RST", 19, "#8a8f98"), ("BUSY", 14, "#7a4fb0")]


def wiring():
    p = Page(800, 880)
    p.text(400, 28, "Wiring", 22, bold=True)
    bx, by, step = 520, 110, 31
    Y = lambda i: by + 25 + i * step
    h = step * 21 + 50
    p.rect(bx + 40, by - 45, 120, 60, "#555", r=3)
    p.text(bx + 100, by - 22, "antenna", 12, "#fff")
    p.rect(bx, by, 200, h + 14, "#23272d", r=6)
    p.text(bx + 125, by + 200, "ESP32-S3", 16, "#fff", bold=True)
    p.text(bx + 125, by + 224, "DevKitC-1", 14, "#fff")
    p.text(bx + 125, by + 262, "parts side", 12, "#bbb")
    for i, name in enumerate(("UART", "USB")):
        p.rect(bx + 25 + i * 85, by + h - 6, 65, 32, "#c8c8c8", r=4)
        p.text(bx + 57 + i * 85, by + h + 10, name, 12)
    used = {i for _, i, _ in EPD} | {3, 4, 5, 6}
    for i, name in enumerate(PINS):
        p.circle(bx + 14, Y(i), 5, "#d4af37" if i in used else "#666", "#111", 1)
        p.text(bx + 28, Y(i), name, 13, "#fff" if i in used else "#8a8f98", "lm", bold=i in used)
    # screen, on the left
    mx, my = 60, 400
    p.rect(mx, my, 190, 330, "#1d4e9e", r=6)
    p.text(mx + 75, my + 150, "Screen", 16, "#fff", bold=True)
    p.text(mx + 75, my + 176, "module", 14, "#fff")
    order = sorted(range(8), key=lambda j: EPD[j][1])
    ends = {}
    for j, (name, pin, c) in enumerate(EPD):
        y = my + 35 + j * 37
        p.circle(mx + 176, y, 5, "#fff", "#111", 1)
        p.text(mx + 164, y, name, 13, "#fff", "rm", bold=True)
        ends[j] = y
    # vertical part of each wire in its own lane, so that none is hidden by another
    lanes = {0: 290, 7: 315, 4: 340, 2: 365, 3: 390, 5: 415, 6: 440, 1: 465}
    for j in order:
        name, pin, c = EPD[j]
        p.line([(mx + 181, ends[j]), (lanes[j], ends[j]), (lanes[j], Y(pin)), (bx + 9, Y(pin))], c, 3.5)
    # pads, above the screen
    c = "#b5652b"
    for i in range(4):
        px, py = 90, 92 + i * 72
        lane = 490 - i * 14  # one lane per wire: two wires must never look joined
        p.line([(px + 28, py), (lane, py), (lane, Y(3 + i)), (bx + 9, Y(3 + i))], c, 2.5)
        p.circle(px, py, 28, "#e3a36f", c, 2)
        p.text(px, py, str(i + 1), 18, bold=True)
        p.text(px + 38, py - 13, f"button {i + 1}: GPIO {4 + i}", 13, anchor="lm")
    p.text(60, 352, "Copper discs, 13 mm, glued inside the front", 10, GREY, "lm")
    p.text(400, 862, "Pins shown: the row marked 3V3, 3V3, RST, 4… on the board. The other row stays empty.", 12, GREY)
    p.save("wiring.png")


a, b = scad_values(pin_space=10), scad_values(pin_space=20)
front_view(a)
back_view(a, b)
wiring()
