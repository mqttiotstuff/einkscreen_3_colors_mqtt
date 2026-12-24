# Runs the real main.py on a computer, with a simulated panel. Started by test_mqtt.py.
# The picture on the panel is written to /out/screen.ppm after each refresh.
import os
import sys

sys.path[:0] = ["tests/fakes", ".", "/tmp/lib"]

import display
import machine

display.FULL_INTERVAL = 2_000  # shortened, to keep the test short
display.FAST_INTERVAL = 200


def save(panel):
    panel.save("/out/screen.tmp")
    os.rename("/out/screen.tmp", "/out/screen.ppm")


machine.panel.on_refresh = save

import main
