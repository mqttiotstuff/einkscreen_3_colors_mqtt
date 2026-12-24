#!/usr/bin/env python3
"""Runs the real main.py against a real MQTT server, with a simulated panel. Needs Docker.

    uv run --with paho-mqtt --with pillow device_code/tests/test_mqtt.py

The device connects through a small relay in this script, which can also fail like a
network does: stop in the middle of a message, or stay silent without closing.
Takes about one minute.
"""
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import paho.mqtt.client as mqtt
from PIL import Image, ImageChops, ImageDraw

CODE = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parents[1]).resolve()
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "examples"))
import send_picture

MICROPYTHON = "micropython/unix:v1.29.0"
MOSQUITTO = "eclipse-mosquitto:2"
BASE = "test/epaper"
COMMANDS = BASE + "/actuators/epaper4"
COLORS = {"white": (255, 255, 255), "black": (0, 0, 0), "red": (200, 16, 16)}


def docker(*args):
    return subprocess.run(["docker", *args], check=True, capture_output=True, text=True).stdout.strip()


class Relay:
    """Between the device and the server."""

    def __init__(self, port):
        self.server_port = port
        self.limit = None  # bytes still sent to the device. None = no limit
        self.connections = 0
        self.listener = socket.create_server(("127.0.0.1", 0))
        self.port = self.listener.getsockname()[1]
        threading.Thread(target=self.accept, daemon=True).start()

    def accept(self):
        while True:
            device, _ = self.listener.accept()
            self.connections += 1
            self.limit = None  # a new connection works again
            server = socket.create_connection(("127.0.0.1", self.server_port))
            threading.Thread(target=self.copy, args=(device, server, False), daemon=True).start()
            threading.Thread(target=self.copy, args=(server, device, True), daemon=True).start()

    def copy(self, source, target, limited):
        broken = False
        try:
            while data := source.recv(4096):
                if limited and not broken and self.limit is not None:
                    data, broken = data[: self.limit], len(data) > self.limit
                    self.limit -= len(data)
                    target.sendall(data)
                elif not broken:
                    target.sendall(data)
        except OSError:
            pass
        if not broken:
            for s in (source, target):
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass


class Bench:
    def __init__(self, out):
        self.out = Path(out)
        self.received = []
        self.names = []
        (self.out / "mosquitto.conf").write_text("listener 1883\nallow_anonymous true\n")
        server = self.start("-p", "127.0.0.1::1883", "-v", f"{out}/mosquitto.conf:/mosquitto/config/mosquitto.conf:ro", MOSQUITTO)
        port = int(docker("port", server, "1883").splitlines()[0].rsplit(":", 1)[1])
        self.relay = Relay(port)
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.on_message = lambda c, u, m: self.received.append((m.topic, m.payload.decode()))
        self.client.on_connect = lambda c, *a: c.subscribe([(BASE, 1), (BASE + "/errors", 1), (BASE + "/sensors/health", 1)])
        for _ in range(50):
            try:
                self.client.connect("127.0.0.1", port)
                break
            except OSError:
                time.sleep(0.1)
        self.client.loop_start()
        time.sleep(0.5)
        self.device = self.start(
            "--network", "host", "-e", f"MQTT_PORT={self.relay.port}", "-v", f"{CODE}:/code:ro", "-v", f"{out}:/out", "-w", "/code", "--entrypoint", "sh",
            MICROPYTHON, "-c", "micropython -m mip install --target /tmp/lib umqtt.simple && exec micropython tests/run_device.py")

    def start(self, *args):
        self.names.append(docker("run", "-d", *args))
        return self.names[-1]

    def stop(self):
        self.client.loop_stop()
        for name in self.names:
            docker("rm", "-f", name)

    def send(self, *messages):
        for m in messages:
            self.client.publish(COMMANDS, m, qos=1).wait_for_publish(10)

    def wait(self, topic, start, timeout, text=""):
        """The first message of a topic after position start."""
        end = time.time() + timeout
        while time.time() < end:
            for t, payload in self.received[start:]:
                if t == topic and text in payload:
                    return payload
            time.sleep(0.05)
        raise AssertionError(f"nothing on {topic} after {timeout} s")

    def wait_screen(self, expected, timeout=8):
        end = time.time() + timeout
        while time.time() < end:
            if (self.out / "screen.ppm").exists():
                shown = Image.open(self.out / "screen.ppm").convert("RGB")
                if ImageChops.difference(shown, expected).getbbox() is None:
                    return
            time.sleep(0.1)
        raise AssertionError("the screen does not show the expected picture")


def page(text):
    image = Image.new("RGB", (400, 300), COLORS["white"])
    d = ImageDraw.Draw(image)
    d.fontmode = "1"
    d.rectangle([20, 20, 180, 120], fill=COLORS["red"])
    d.ellipse([90, 60, 330, 280], outline=COLORS["black"], width=9)
    d.text((200, 30), text, fill=COLORS["black"], font_size=40)
    return image


def test_connection(b):
    assert b.wait(BASE, 0, 40) == "epaper4"
    assert int(b.wait(BASE + "/sensors/health", 0, 5)) > 0


def test_whole_page(b):
    b.send(*send_picture.commands(page("one")))
    b.wait_screen(page("one"))


def test_black_change_keeps_red(b):
    b.send(*send_picture.commands(page("two")))
    b.wait_screen(page("two"))
    assert "fast refresh" in docker("logs", b.device)


def test_error_is_published(b):
    n = len(b.received)
    b.send("d.clear()\np")
    assert b.wait(BASE + "/errors", n, 5) == "NameError: name 'p' isn't defined"


def test_message_of_a_whole_screen(b):
    # 20 KB in one message, the limit given in doc/mqtt.md
    import base64
    b.send('d.picture(p64("%s", 400, 300), 0, 0)\nd.update()' % base64.b64encode(bytes(15000)).decode())
    b.wait_screen(Image.new("RGB", (400, 300), COLORS["black"]))


def test_wifi_cut(b):
    n = len(b.received)
    b.send("import network, time\nnetwork.WLAN.down_until = time.ticks_add(time.ticks_ms(), 2000)")
    b.wait(BASE, n, 12)


def test_network_stops_inside_a_message(b):
    n = len(b.received)
    b.relay.limit = 500
    b.client.publish(COMMANDS, "#" * 5000, qos=1)
    b.wait(BASE, n, 40)
    b.send(*send_picture.commands(page("three")))
    b.wait_screen(page("three"))


def test_silent_server(b):
    n = len(b.received)
    b.relay.limit = 0
    b.wait(BASE, n, 45)


with tempfile.TemporaryDirectory() as out:
    Path(out).chmod(0o777)
    bench = Bench(out)
    failed = 0
    try:
        for name, f in list(globals().items()):
            if name.startswith("test_"):
                t = time.time()
                try:
                    f(bench)
                    print(f"ok   {name} ({time.time() - t:.0f} s)", flush=True)
                except AssertionError as e:
                    failed += 1
                    print(f"FAIL {name}: {e}", flush=True)
        if failed:
            print(docker("logs", "--tail", "30", bench.device))
    finally:
        bench.stop()
print(failed, "failed")
sys.exit(1 if failed else 0)
