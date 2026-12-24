# Display server over MQTT, for the ESP32-S3. Started by MicroPython at power-up.
# See doc/mqtt.md for the messages and doc/implementation.md for this program.
import gc
import time

import machine
import network
import ubinascii
from umqtt.simple import MQTTClient

import board
import config
import display
import epaper4in2bwr

TOPIC_COMMANDS = config.BASE_TOPIC + "/actuators/epaper4"
TOPIC_ERRORS = config.BASE_TOPIC + "/errors"
TOPIC_HEALTH = config.BASE_TOPIC + "/sensors/health"

HEALTH_PERIOD = 2_000  # ms, also between two pings
SILENT_PINGS = 10  # pings without any answer, then the connection is considered lost
RETRY_PERIOD = 5_000  # ms between two connection attempts
SOCKET_TIMEOUT = 10  # s

client = None

d = display.DisplayServer(board.screen(), epaper4in2bwr.WIDTH, epaper4in2bwr.HEIGHT, fast=config.FAST_REFRESH)


class BoundedSocket:
    # umqtt removes the timeout of its socket as soon as a message starts to arrive.
    # If the network stopped in the middle, the device would then wait forever.
    def __init__(self, sock):
        self.sock = sock
        self.write = sock.write
        self.close = sock.close
        self.unanswered = 0  # pings sent since the server was last heard

    def setblocking(self, on):
        self.sock.settimeout(SOCKET_TIMEOUT if on else 0)

    def read(self, size):
        data = self.sock.read(size)
        if data:
            self.unanswered = 0
        return data


def report(e):
    text = "%s: %s" % (type(e).__name__, e)
    print(text)
    if client:
        client.publish(TOPIC_ERRORS, text)


def on_message(topic, message):
    try:
        d.execute(message)
    except Exception as e:
        report(e)
    gc.collect()


def connect():
    c = MQTTClient(
        ubinascii.hexlify(machine.unique_id()),
        config.MQTT_HOST,
        port=config.MQTT_PORT,
        user=config.MQTT_USER,
        password=config.MQTT_PASSWORD,
        keepalive=60,
    )
    c.set_callback(on_message)
    try:
        c.connect(timeout=SOCKET_TIMEOUT)
        c.sock = BoundedSocket(c.sock)
        c.subscribe(TOPIC_COMMANDS, qos=1)
        c.publish(config.BASE_TOPIC, "epaper4")
    except Exception:
        if c.sock:
            c.sock.close()
        raise
    print("MQTT connected, commands on", TOPIC_COMMANDS)
    return c


def send_health():
    if client.sock.unanswered >= SILENT_PINGS:
        raise OSError("the server does not answer")
    client.sock.unanswered += 1
    client.ping()
    gc.collect()
    client.publish(TOPIC_HEALTH, str(gc.mem_free()))


def main():
    global client
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(config.WIFI_SSID, config.WIFI_PASSWORD)  # then reconnects by itself

    next_try = next_health = time.ticks_ms()
    while True:
        # Also without network: a refresh must always be finished, and the panel put to sleep
        try:
            d.poll()
        except Exception as e:
            try:
                report(e)
            except Exception:
                pass  # connection lost, seen just below

        now = time.ticks_ms()
        if client:
            try:
                if not wlan.isconnected():
                    raise OSError("no WiFi")
                client.check_msg()
                if time.ticks_diff(now, next_health) >= 0:
                    next_health = time.ticks_add(now, HEALTH_PERIOD)
                    send_health()
            except Exception as e:
                print("MQTT connection lost:", repr(e))
                client.sock.close()
                client = None
                next_try = time.ticks_add(now, RETRY_PERIOD)
        elif not wlan.isconnected():
            next_try = now  # kept recent: ticks_diff is wrong after 6 days
        elif time.ticks_diff(now, next_try) >= 0:
            try:
                client = connect()
                next_health = now
            except Exception as e:
                print("MQTT connection failed:", repr(e))
                next_try = time.ticks_add(time.ticks_ms(), RETRY_PERIOD)
        time.sleep_ms(10)


main()
