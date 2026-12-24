#!/usr/bin/env python3
"""Draws the pictures of the documentation from the case model.

    make pictures        (needs OpenSCAD and Pillow, and the files of stl/)

All positions and dimensions come from case.scad.
"""
import math
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "images"
TMP = Path(tempfile.mkdtemp(prefix="tmp_", dir=HERE))  # OpenSCAD as a snap cannot see /tmp
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def scad(out, *options, **defs):
    cmd = ["openscad", "-o", str(out), "-D", 'part="none"']
    for k, v in defs.items():
        cmd += ["-D", f'{k}="{v}"']
    r = subprocess.run([*cmd, *options, str(HERE / "scenes.scad")], capture_output=True, text=True)
    return out.exists(), r.stderr


def values():
    f = TMP / "values.echo"
    ok, log = scad(f, scene="values")
    assert ok, log
    return {k: float(v) for k, v in re.findall(r"^ECHO: (\w+) = ([-\d.e]+)$", f.read_text(), re.M)}


V = values()
STAND = lambda x, y, z: (x, z, -y)       # part standing, as in stand_up()
OPEN_UP = lambda x, y, z: (x, -y, -z)    # back shell lying, opening upwards
FLAT = lambda x, y, z: (x, y, z)


# ---------- pictures with numbers ----------

def picture(name, scene, rot, centre, dist, labels=(), arrows=(), place=STAND, size=(1800, 1300)):
    """labels: (text, 3D point, offset of the label in pixels). arrows: (3D point, 3D point)."""
    w, h = size
    raw = TMP / "raw.png"
    raw.unlink(missing_ok=True)
    c = place(*centre)
    cam = ",".join(str(v) for v in (*c, *rot, dist))
    ok, log = scad(raw, f"--camera={cam}", f"--imgsize={w},{h}", "--projection=ortho", "--colorscheme=Tomorrow", scene=scene)
    assert ok, log
    im = Image.open(raw).convert("RGB")
    w, h = im.size
    scale = h / (2 * dist * math.tan(math.radians(22.5 / 2)))
    rx, _, rz = (math.radians(a) for a in rot)

    def at(p):
        x, y, z = (a - b for a, b in zip(place(*p), c))
        x, y = x * math.cos(rz) + y * math.sin(rz), -x * math.sin(rz) + y * math.cos(rz)
        y = y * math.cos(rx) + z * math.sin(rx)
        return w / 2 + x * scale, h / 2 - y * scale

    d = ImageDraw.Draw(im)
    for a, b in arrows:
        (ax, ay), (bx, by) = at(a), at(b)
        n = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / n, (by - ay) / n
        d.line([(ax, ay), (bx - 20 * ux, by - 20 * uy)], fill="#c0392b", width=9)
        d.polygon([(bx, by), (bx - 32 * ux + 17 * uy, by - 32 * uy - 17 * ux), (bx - 32 * ux - 17 * uy, by - 32 * uy + 17 * ux)], fill="#c0392b")
    f = ImageFont.truetype(FONT, 30)
    for text, p, (dx, dy) in labels:
        x, y = at(p)
        lx, ly = x + dx, y + dy
        for colour, width in (("white", 9), ("#c0392b", 4)):
            d.line([(x, y), (lx, ly)], fill=colour, width=width)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill="#c0392b", outline="white", width=2)
        d.ellipse([lx - 27, ly - 27, lx + 27, ly + 27], fill="#c0392b", outline="white", width=3)
        d.text((lx, ly), text, font=f, fill="white", anchor="mm")
    bg = Image.new("RGB", im.size, im.getpixel((2, 2)))
    x0, y0, x1, y1 = ImageChops.difference(im, bg).getbbox()
    im = im.crop((max(0, x0 - 30), max(0, y0 - 30), min(w, x1 + 30), min(h, y1 + 30)))
    im.thumbnail((1200, 1200), Image.LANCZOS)
    im.save(OUT / f"{name}.png", optimize=True)
    print(f"{name}.png")


# ---------- dimension drawings ----------

INK, DIM = "#22272e", "#2c5d9b"


def num(v):
    return f"{v + 1e-6:.1f}".rstrip("0").rstrip(".")


class Drawing:
    def __init__(self, w, h):
        self.w, self.h, self.items = w, h, []

    def add(self, s):
        self.items.append(s)

    def text(self, x, y, s, size=14, colour=INK, anchor="middle", bold=False):
        weight = ' font-weight="bold"' if bold else ""
        # white outline first, then the text: works in every viewer
        for paint in ('fill="#fff" stroke="#fff" stroke-width="5" stroke-linejoin="round"', f'fill="{colour}"'):
            self.add(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}"{weight} {paint}>{s}</text>')

    def line(self, x0, y0, x1, y1, colour=INK, width=1.5, dash=""):
        dash = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="{colour}" stroke-width="{width}"{dash}/>')

    def rect(self, x0, y0, x1, y1, fill="none", r=0, dash=""):
        dash = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" rx="{r}" fill="{fill}" stroke="{INK}" stroke-width="1.5"{dash}/>')

    def circle(self, x, y, r, fill="none", dash=""):
        dash = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{INK}" stroke-width="1.2"{dash}/>')

    def tip(self, x, y, dx, dy):
        self.add(f'<path d="M{x:.1f} {y:.1f}l{-8 * dx + 3 * dy:.1f} {-8 * dy + 3 * dx:.1f}l{-6 * dy:.1f} {-6 * dx:.1f}z" fill="{DIM}"/>')

    # The label goes beside the line when there is no room on it
    def hdim(self, x0, x1, y, value, ref):
        for x in (x0, x1):
            self.line(x, ref, x, y + (6 if y > ref else -6), DIM, 0.7)
        self.line(x0, y, x1, y, DIM, 1.2)
        self.tip(x0, y, -1, 0)
        self.tip(x1, y, 1, 0)
        if x1 - x0 > 44:
            self.value((x0 + x1) / 2, y + 5, value)
        else:
            self.text((x0 + x1) / 2, y + (20 if y > ref else -8), num(value), 14, DIM)

    def vdim(self, y0, y1, x, value, ref):
        for y in (y0, y1):
            self.line(ref, y, x + (6 if x > ref else -6), y, DIM, 0.7)
        self.line(x, y0, x, y1, DIM, 1.2)
        self.tip(x, y0, 0, -1)
        self.tip(x, y1, 0, 1)
        if y1 - y0 > 30:
            self.value(x, (y0 + y1) / 2 + 5, value)
        else:
            right = x > ref
            self.text(x + (10 if right else -10), (y0 + y1) / 2 + 5, num(value), 14, DIM, "start" if right else "end")

    def value(self, x, y, v):
        s = num(v)
        self.add(f'<rect x="{x - 4.8 * len(s) - 3:.1f}" y="{y - 13:.1f}" width="{9.6 * len(s) + 6:.1f}" height="17" fill="#fff"/>')
        self.text(x, y, s, 14, DIM)

    def note(self, x, y, tx, ty, s):
        self.line(x, y, tx, ty, "#666", 0.9)
        self.circle(x, y, 2, "#666")
        anchor = "middle" if abs(tx - x) < 25 else "start" if tx > x else "end"
        self.text(tx + {"start": 5, "end": -5, "middle": 0}[anchor], ty + (5 if anchor != "middle" else 16 if ty > y else -6), s, 13, "#444", anchor)

    def save(self, name):
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'font-family="DejaVu Sans, Arial, sans-serif" fill="none">\n<rect width="{self.w}" height="{self.h}" fill="#fff"/>\n'
            + "\n".join(self.items) + "\n</svg>\n")
        print(f"{name}.svg")


COLOURS = {"front": "#e9e4d6", "back": "#b9c9de", "display": "#7fa3e0", "esp32": "#8b8f96", "touch": "#e58a8a", "plugs": "#d5d5d5"}


def cut(dr, scene, objects, place):
    for o in objects:
        f = TMP / "cut.svg"
        f.unlink(missing_ok=True)
        ok, log = scad(f, scene=scene, object=o)
        assert ok, log
        d = ""
        for loop in re.findall(r"M ([^zM]+)", re.search(r' d="([^"]+)"', f.read_text())[1]):
            pts = [place(*map(float, p.split(","))) for p in loop.replace("L", " ").split()]
            d += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "z"
        dr.add(f'<path d="{d}" fill="{COLOURS[o]}" fill-rule="evenodd" stroke="{INK}" stroke-width="1"/>')


def button_x(i):
    return V["disp_w"] / 2 + (i - (V["touch_buttons"] - 1) / 2) * V["touch_pitch"]


def draw_front():
    k = 5
    dr = Drawing(850, 0)
    X, Y = lambda x: 130 + (x - V["x0"] + V["wall"]) * k, lambda y: 125 + (y - V["y0"] + V["wall"]) * k
    l, r, t, b = X(V["x0"] - V["wall"]), X(V["x1"] + V["wall"]), Y(V["y0"] - V["wall"]), Y(V["y1"] + V["wall"])
    dr.text(425, 28, "Front view, in mm", 19, bold=True)
    dr.rect(l, t, r, b, COLOURS["front"], 4 * k)
    m = V["window_margin"]
    wl, wr = X(V["active_x"] - m), X(V["active_x"] + V["active_w"] + m)
    wt, wb = Y(V["active_y"] - m), Y(V["active_y"] + V["active_h"] + m)
    dr.rect(wl, wt, wr, wb, "#fff")
    dr.text((wl + wr) / 2, (wt + wb) / 2 - 8, "window", 16)
    dr.text((wl + wr) / 2, (wt + wb) / 2 + 16, f"picture {num(V['active_w'])} × {num(V['active_h'])}, 400 × 300 pixels", 13, "#666")
    s, h = V["screw_in"], V["hole_inset"]
    for x in (V["x0"] + s, V["x1"] - s):
        for y in (V["y0"] + s, V["y1"] - s):
            dr.circle(X(x), Y(y), 1.5 * k, dash="4 3")
    for x in (h, V["disp_w"] - h):
        for y in (h, V["disp_h"] - h):
            dr.circle(X(x), Y(y), 1.25 * k, dash="4 3")
    bx = [X(button_x(i)) for i in range(int(V["touch_buttons"]))]
    for i, x in enumerate(bx):
        dr.line(x, t - 12, x, t + 8, DIM, 2)
        dr.text(x, t - 48, f"button {i + 1}", 13)
    dr.hdim(l, bx[0], t - 26, (bx[0] - l) / k, t)
    for a, c in zip(bx, bx[1:]):
        dr.hdim(a, c, t - 26, (c - a) / k, t)
    dr.hdim(l, wl, b + 36, (wl - l) / k, b)
    dr.hdim(wl, wr, b + 36, (wr - wl) / k, b)
    dr.hdim(wr, r, b + 36, (r - wr) / k, b)
    dr.hdim(l, r, b + 72, (r - l) / k, b)
    dr.vdim(t, wt, l - 36, (wt - t) / k, l)
    dr.vdim(wt, wb, l - 36, (wb - wt) / k, l)
    dr.vdim(wb, b, l - 36, (b - wb) / k, l)
    dr.vdim(t, b, l - 82, (b - t) / k, l)
    dr.h = b + 125
    dr.text(425, b + 110, "Dashed, behind the front: M3 screws in the corners, pins of the screen module next to them", 12, "#666")
    dr.save("dim_front")


def draw_side():
    k = 5
    dr = Drawing(520, 0)
    X, Y = lambda z: 150 + z * k, lambda y: 90 + (y - V["y0"] + V["wall"]) * k
    t, b, D = Y(V["y0"] - V["wall"]), Y(V["y1"] + V["wall"]), V["depth"]
    dr.text(260, 28, "Left side, in mm", 19, bold=True)
    dr.rect(X(V["seam"]), t, X(D), b, COLOURS["back"], 3)
    dr.rect(X(0), t, X(V["seam"]), b, COLOURS["front"], 3)
    dr.text(X(V["seam"] / 2), t - 10, "front", 13)
    dr.text(X((V["seam"] + D) / 2), t - 10, "back", 13)
    ya, yb = V["esp_y"] - V["usb_slot_w"] / 2, V["esp_y"] + V["usb_slot_w"] / 2
    zb = V["usb_z"] + V["usb_slot_h"] / 2
    dr.rect(X(V["seam"]), Y(ya), X(zb), Y(yb), "#fff")
    for s in (-1, 1):
        y = V["esp_y"] + s * V["usb_pitch"] / 2
        dr.rect(X(V["usb_z"] - 1.6), Y(y - 4.47), X(V["usb_z"] + 1.6), Y(y + 4.47), "#bbb", 7)
    dr.vdim(t, Y(ya), X(D) + 40, (Y(ya) - t) / k, X(D))
    dr.vdim(Y(ya), Y(yb), X(D) + 40, yb - ya, X(D))
    dr.vdim(Y(yb), b, X(D) + 40, (b - Y(yb)) / k, X(D))
    dr.vdim(t, b, X(0) - 60, (b - t) / k, X(0))
    dr.hdim(X(0), X(V["seam"]), b + 34, V["seam"], b)
    dr.hdim(X(V["seam"]), X(zb), b + 34, zb - V["seam"], b)
    dr.hdim(X(0), X(D), b + 76, D, b)
    dr.h = b + 105
    dr.save("dim_side")


def draw_cut_board():
    k = 7
    dr = Drawing(1130, 500)
    X, Y = lambda x: 190 + (x - V["x0"] + V["wall"]) * k, lambda z: 110 + z * k
    dr.text(565, 28, "Cut through a USB port of the ESP32 board, front at the top, in mm", 19, bold=True)
    cut(dr, "cut_board", ("front", "back", "display", "esp32"), lambda x, y: (X(x), Y(y)))
    l, r = X(V["x0"] - V["wall"]), X(V["x1"] + V["wall"])
    dr.vdim(Y(0), Y(V["depth"]), l - 110, V["depth"], l)
    dr.vdim(Y(0), Y(V["seam"]), l - 50, V["seam"], l)
    dr.vdim(Y(V["pcb_back"]), Y(V["esp_top"]), r + 40, V["esp_top"] - V["pcb_back"], X(V["disp_w"]))
    dr.vdim(Y(V["esp_bottom"]), Y(V["floor_in"]), r + 40, V["floor_in"] - V["esp_bottom"], X(V["esp_x1"]))
    dr.vdim(Y(V["floor_in"]), Y(V["depth"]), r + 40, V["wall"], r)
    tip = V["esp_x1"] + V["antenna_l"]
    dr.note(X(45), Y(V["pcb_front"] + 0.7), X(45), 78, "screen")
    dr.note(X(-6), Y(V["usb_z"]), X(-2), Y(24), "USB port")
    dr.note(X(tip - 2), Y(V["esp_top"] - 0.4), X(tip + 8), Y(10.6), "antenna")
    dr.note(X(tip + 1.4), Y(24), X(tip + 9), Y(24), "clip")
    dr.note(X(V["esp_x1"] + 2), Y(30), X(tip + 9), Y(30), "end stop")
    dr.note(X(2), Y(V["esp_bottom"] - 0.8), X(12), Y(20), "ESP32 board")
    y = Y(V["depth"])
    dr.hdim(l, X(V["esp_x0"]), y + 36, V["esp_x0"] - V["x0"] + V["wall"], y)
    dr.hdim(X(V["esp_x0"]), X(V["esp_x1"]), y + 36, V["esp_x1"] - V["esp_x0"], y)
    dr.hdim(X(V["esp_x1"]), X(tip), y + 36, V["antenna_l"], y)
    dr.hdim(l, r, y + 84, (r - l) / k, y)
    dr.save("cut_board")


def draw_cut_touch():
    k = 11
    top = V["y0"] - V["wall"]
    limit = 20  # only the top of the case is drawn
    dr = Drawing(760, 420)
    X, Y = lambda z: 150 + z * k, lambda y: 120 + (y - top) * k
    dr.text(380, 28, "Cut through touch button 1, front on the left, in mm", 18, bold=True)
    dr.add(f'<clipPath id="c"><rect x="0" y="0" width="760" height="{Y(limit):.0f}"/></clipPath><g clip-path="url(#c)">')
    cut(dr, "cut_touch", ("front", "back", "display", "touch"), lambda x, y: (X(x), Y(-y)))
    dr.add("</g>")
    dr.line(X(-1), Y(limit), X(V["depth"] + 1), Y(limit), "#888", 1.2, "10 5")
    z, w = V["touch_z"], V["ttp_w"]
    rest = V["wall"] - V["touch_pocket"]
    dr.hdim(X(z - w / 2 - 0.2), X(z + w / 2 + 0.2), Y(0) + 78, w + 0.4, Y(0) - 10)
    dr.hdim(X(0), X(z), Y(top) - 26, z, Y(top))
    dr.vdim(Y(top), Y(top + rest), X(V["depth"]) + 34, rest, X(z + w / 2))
    dr.vdim(Y(top), Y(top + V["wall"]), X(V["depth"]) + 84, V["wall"], X(V["depth"]))
    dr.note(X(z + 2), Y(top + rest + 0.6), X(z + 8.5), Y(8.4), "TTP223, TOUCH face up")
    dr.note(X(z), Y(top) + 2, X(z + 7), Y(top) - 26, "ring, where to press")
    dr.note(X(V["pcb_front"] + 0.8), Y(14), X(10.5), Y(14), "screen module")
    dr.text(380, 405, "Lower part of the case not drawn", 12, "#666")
    dr.save("cut_touch")


# ---------- all ----------

def main():
    x0, x1, y0, y1, w, D = (V[n] for n in ("x0", "x1", "y0", "y1", "wall", "depth"))
    seam, floor, ey, si = V["seam"], V["floor_in"], V["esp_y"], V["screw_in"]
    ex0, ex1, et, eb = V["esp_x0"], V["esp_x1"], V["esp_top"], V["esp_bottom"]
    dw, dh, h, tz = V["disp_w"], V["disp_h"], V["hole_inset"], V["touch_z"]
    mid = ((x0 + x1) / 2, (y0 + y1) / 2, D / 2)
    tip = ex1 + V["antenna_l"]
    rail = V["pin_rows"] / 2 - 2.87

    picture("elements_front", "front", (58, 0, 160), (mid[0], mid[1], 4), 330, [
        ("1", (V["active_x"] + 45, V["active_y"] + V["active_h"] + 0.7, 2.4), (0, -110)),
        ("2", (dw - h, dh - h, V["pcb_back"] + 1), (90, -90)),
        ("3", (x0 + 3, y1 - 3, seam), (80, 70)),
        ("4", (-4.5, ey - V["usb_pitch"] / 2, et - 3.4), (-120, -40)),
        ("5", (dw / 2, y0 - 0.5, seam + 1.6), (60, -90)),
        ("6", (x0 - 0.5, ey - 6, seam), (110, 10))])
    picture("elements_back", "back", (128, 0, -14), mid, 390, [
        ("1", (dw - h, dh - h, V["pcb_back"] + 0.1), (-150, -20)),
        ("2", (x1 - 3, y0 + 3, seam), (90, -60)),
        ("3", (20, ey - rail, eb), (30, -110)),
        ("4", (ex0 + 6, ey, eb), (190, 130)),
        ("5", (ex1 + 2, ey - rail + 2, et + 0.4), (60, -100)),
        ("6", (tip + 0.5, ey + 2, et - 1), (120, 0)),
        ("7", (x0 - 1, ey - 5, seam + 4), (-120, 0)),
        ("8", (x1 + 0.6, 45, seam), (110, 0)),
        ("9", (dw / 2 + 21, 20, floor), (120, 40)),
        ("10", (button_x(1) + 3, y0 - 0.5, tz), (0, -190))])
    picture("elements_outside", "back", (55, 0, 155), mid, 390, [
        ("9", (dw / 2 - 7, 20, D), (-20, 130)),
        ("11", (button_x(2), y0 - w, tz), (0, -120)),
        ("12", (x1 - si, y1 - si, D), (-110, 40))])
    picture("step_touch", "step_touch", (128, 0, -14), mid, 390,
            [(str(i + 1), (button_x(i), y0 + 24.5, tz), (0, 85)) for i in range(4)],
            [((button_x(i), y0 + 19, tz), (button_x(i), y0 + 5, tz)) for i in range(4)])
    picture("step_board", "step_board", (52, 0, -28), (mid[0], mid[1], 0), 470, [],
            [((72, ey, et - 40), (72, ey, et - 5))], OPEN_UP)
    picture("step_screen", "step_screen", (50, 0, 25), (mid[0], mid[1], 18), 400, [],
            [((x, y, 27), (x, y, 12)) for x, y in ((h, dh + 6), (dw - h, dh + 6))], FLAT)
    picture("step_close", "step_close", (62, 0, 130), (mid[0], mid[1], 50), 480)
    draw_front()
    draw_side()
    draw_cut_board()
    draw_cut_touch()


try:
    main()
finally:
    for f in TMP.iterdir():
        f.unlink()
    TMP.rmdir()
