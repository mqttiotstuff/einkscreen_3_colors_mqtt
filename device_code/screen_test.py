# Tests the screen alone, without WiFi or MQTT. Not copied to the device:
#     uvx mpremote connect $PORT run screen_test.py
# Do not run it again within 3 minutes: full refreshes too close together wear the panel.
import time

import board
import display


def show(name, shortest):
    start = time.ticks_ms()
    d.update()
    while d.pending():
        d.poll()
        time.sleep_ms(10)
    if time.ticks_diff(time.ticks_ms(), start) < shortest:
        print("TOO FAST: the %s refresh did not really happen. Check BUSY, VCC and GND" % name)


epd = board.screen()
d = display.DisplayServer(epd, 400, 300)

print("1. Full refresh, 15 to 25 s: the screen blinks, then shows a red and a black square")
d.text(d.box(20, 20, 360, 16), "Screen test: red on the left, black on the right")
d.fb.fill_rect(150, 60, 100, 100, 0)
d.rfb.fill_rect(20, 60, 100, 100, 1)
show("full", 5_000)

print("2. Fast refresh, after a wait of 5 s: a line of text appears, without blinking")
d.text(d.box(20, 200, 360, 8), "Fast refresh. Is the square still red?")
show("fast", 5_300)

print("Done. If the red has changed, or if shadows remain, set FAST_REFRESH = False in config.py")
