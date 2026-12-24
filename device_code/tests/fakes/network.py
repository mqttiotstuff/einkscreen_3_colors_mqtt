# Replaces the network module on a computer, which is already connected
import time

STA_IF = 0


class WLAN:
    down_until = None  # a test can cut the WiFi for a moment

    def __init__(self, interface):
        pass

    def active(self, on):
        pass

    def connect(self, ssid, password):
        pass

    def isconnected(self):
        if WLAN.down_until is not None and time.ticks_diff(WLAN.down_until, time.ticks_ms()) <= 0:
            WLAN.down_until = None
        return WLAN.down_until is None
