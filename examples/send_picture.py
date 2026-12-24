#!/usr/bin/env python3
"""Sends a picture to the screen, in black, white and red, with the protocol of doc/mqtt.md.

    uv run --with paho-mqtt --with pillow examples/send_picture.py page.png --host 192.168.1.10

The picture is resized to 400 x 300, cut into 50 x 50 tiles, then shown with d.update().
"""
import argparse
import base64

import paho.mqtt.client as mqtt
from PIL import Image, ImageChops

WIDTH, HEIGHT, TILE = 400, 300, 50


def split_colors(image):
    """Two 1-bit pictures, where 0 = ink: one for black, one for red."""
    palette = Image.new("P", (1, 1))
    palette.putpalette([255, 255, 255, 0, 0, 0, 200, 0, 0])
    # Nearest colour, without dots. For a photo, use Image.Dither.FLOYDSTEINBERG
    colors = image.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE)
    return [colors.point([0 if i == n else 255 for i in range(256)], "1") for n in (1, 2)]


def commands(image):
    """The messages to send, in order."""
    black, red = split_colors(image.convert("RGB").resize((WIDTH, HEIGHT)))
    yield "d.clear()"
    for y in range(0, HEIGHT, TILE):
        for x in range(0, WIDTH, TILE):
            lines = []
            for plane, option in ((black, ""), (red, ", color=2")):
                tile = plane.crop((x, y, x + TILE, y + TILE))
                if ImageChops.invert(tile.convert("L")).getbbox() is None:
                    continue  # no ink here: already white after d.clear()
                data = base64.b64encode(tile.tobytes()).decode()
                lines.append(f'p = p64("{data}", {TILE}, {TILE})\nd.picture(p, {x}, {y}{option})')
            if lines:
                yield "\n".join(lines)
    yield "d.update()"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("picture")
    ap.add_argument("--host", required=True)
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--user")
    ap.add_argument("--password")
    ap.add_argument("--base", default="home/epaper1", help="BASE_TOPIC of the device")
    a = ap.parse_args()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if a.user:
        client.username_pw_set(a.user, a.password)
    client.connect(a.host, a.port)
    client.loop_start()
    sent = [client.publish(a.base + "/actuators/epaper4", c, qos=1) for c in commands(Image.open(a.picture))]
    for s in sent:
        s.wait_for_publish(10)
    print(len(sent), "messages sent")
    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()
