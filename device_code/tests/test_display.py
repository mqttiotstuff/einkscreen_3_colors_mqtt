# Runs with MicroPython for Linux, from the device_code/ folder:
#     micropython tests/test_display.py
import sys

sys.path[:0] = ["tests/fakes", "."]

import time

now = 1000


class FakeTime:  # lets the tests jump in time
    ticks_ms = staticmethod(lambda: now)
    ticks_diff = time.ticks_diff


import board
import display
import machine
import ubinascii

display.time = FakeTime
panel = machine.panel


def server(fast=True):
    global now
    now = 1000
    panel.__init__()
    return display.DisplayServer(board.screen(), 400, 300, fast)


def refresh(d):
    # Until the refresh is over, if one starts
    d.poll()
    while d._running:
        time.sleep_ms(5)
        d.poll()


def show(d, code):
    global now
    now += 200_000
    d.execute(code + "\nd.update()")
    refresh(d)


def tile(rows, w):
    return ubinascii.b2a_base64(bytes(rows)).decode().strip(), w, len(rows) // ((w + 7) // 8)


def test_original_messages():
    # Exactly what epaper_info.py sends: bytes, one variable, two lines
    d = server()
    d.execute(b"d.clear()")
    d.execute(b'p = p64("%s", %d, %d)\nd.picture(p, 350, 250)' % tile([0x7F, 0xFF] * 2, 16))
    d.execute(b"d.update()")
    refresh(d)
    assert panel.log == ["full", "sleep"], panel.log
    assert panel.pixel(350, 250) == "B" and panel.pixel(351, 250) == "." and panel.pixel(350, 252) == "."


def test_black_picture_is_opaque():
    d = server()
    show(d, 'd.picture(p64("%s", %d, %d), 8, 0, color=red)\n' % tile([0x00], 8) + 'd.picture(p64("%s", %d, %d), 8, 0)' % tile([0xF0], 8))
    assert "".join(panel.pixel(x, 0) for x in range(6, 18)) == "......BBBB.."


def test_red_picture_keeps_the_rest():
    d = server()
    show(d, 'd.picture(p64("%s", %d, %d), 8, 0)\n' % tile([0x0F], 8) + 'd.picture(p64("%s", %d, %d), 8, 0, color=2)' % tile([0xC3], 8))
    assert "".join(panel.pixel(x, 0) for x in range(8, 16)) == "BBRRRR.."


def test_picture_partly_outside():
    d = server()
    show(d, 'p = p64("%s", %d, %d)\nd.picture(p, -4, 0, color=red)\nd.picture(p, 396, 299)' % tile([0, 0], 8))
    assert panel.pixel(3, 0) == "R" and panel.pixel(4, 0) == "." and panel.pixel(396, 299) == "B"


def ink(x0, y0, w, h):
    return {panel.pixel(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)} - {"."}


def test_text():
    d = server()
    show(d, 'd.text(d.box(10, 10, 16, 24), "ABC\\nD\\nEEEE", border=red, color=black)')
    assert panel.pixel(10, 33) == "R"  # border
    assert "B" in ink(10, 10, 8, 8) and "B" in ink(18, 10, 8, 8)  # A, B
    assert "B" in ink(10, 18, 8, 8) and "B" not in ink(18, 18, 8, 8)  # C, alone, not lost
    assert "B" in ink(10, 26, 8, 8) and not ink(0, 34, 400, 20)  # D, then the box is full
    show(d, 'd.clear()\nd.text(d.box(0, 0, 80, 8), "red", color=2)')
    assert ink(0, 0, 400, 300) == {"R"}
    show(d, 'd.text(d.box(0, 0, 80, 8), "red", color=1)')
    assert ink(0, 0, 400, 300) == set()
    show(d, 'd.text(d.box(0, 0, 80, 8), "\u00e9")')  # one replacement, not two
    assert ink(0, 0, 8, 8) == {"B"} and ink(8, 0, 80, 8) == set()


def test_errors():
    d = server()
    for code in (
        'd.picture(p64("AAAA", 50, 50), 0, 0)',
        "d.text(d.box(0, 0, 8, 8), 'a', color=3)",
        'd.picture(p64("AA==", 8, 1), 0, 0, color=1)',
        "d.unknown()",
        "d.clear(",
        "p",
    ):
        try:
            d.execute(code)
        except Exception as e:
            print("   ", type(e).__name__ + ":", e)
        else:
            assert False, code


def test_variables_do_not_survive():
    d = server()
    d.execute("p = 1")
    try:
        d.execute("p")
        assert False
    except NameError:
        pass


def test_nothing_without_update():
    d = server()
    d.execute("d.clear()\nd.fb.pixel(0, 0, 0)")
    refresh(d)
    assert panel.log == []


def dot(d, x, color=0):
    d.execute('d.text(d.box(%d, 0, 8, 8), "X", color=%d)\nd.update()' % (x, color))


def test_fast_and_full():
    global now
    d = server()
    dot(d, 0, 2)
    refresh(d)
    dot(d, 8)
    refresh(d)
    assert panel.log == ["full", "sleep"] and 0 < d.wait_ms() <= 5000
    now += 5000
    refresh(d)
    assert panel.log[2:] == ["fast", "sleep"], panel.log
    assert ink(0, 0, 8, 8) == {"R"} and ink(8, 0, 8, 8) == {"B"}
    dot(d, 16, 2)  # red: waits 180 s after the full refresh
    now += 174_000
    refresh(d)
    assert len(panel.log) == 4 and d.wait_ms() == 1000
    now += 1000
    refresh(d)
    assert panel.log[4:] == ["full", "sleep"] and ink(16, 0, 8, 8) == {"R"}


def test_no_change_no_refresh():
    global now
    d = server()
    dot(d, 0)
    refresh(d)
    now += 200_000
    dot(d, 0)
    refresh(d)
    assert panel.log == ["full", "sleep"]


def test_waiting_update_is_a_snapshot():
    global now
    d = server()
    dot(d, 0)
    refresh(d)
    dot(d, 8)
    d.execute("d.clear()")  # the next page starts to arrive
    now += 5000
    refresh(d)
    assert ink(0, 0, 8, 8) and ink(8, 0, 8, 8)


def test_update_during_a_refresh():
    global now
    d = server()
    dot(d, 0)
    d.poll()
    dot(d, 8)
    refresh(d)
    assert not ink(8, 0, 8, 8)
    now += 5000
    refresh(d)
    assert ink(8, 0, 8, 8)


def test_cleaning_and_daily():
    global now
    d = server()
    for i in range(33):
        dot(d, 0, i % 2)
        refresh(d)
        now += 10_000
    kinds = [k for k in panel.log if k != "sleep"]
    assert kinds == ["full"] + ["fast"] * 30 + ["full", "fast"], kinds
    del panel.log[:]
    for i in range(25):  # nothing received for a day
        now += 3600_000
        refresh(d)
    assert panel.log == ["full", "sleep"]


def test_fast_refresh_disabled():
    global now
    d = server(fast=False)
    for x in (0, 8):
        dot(d, x)
        now += 180_000
        refresh(d)
    assert panel.log == ["full", "sleep"] * 2


def test_panel_stuck():
    global now
    d = server()
    dot(d, 0)
    d.poll()
    now += 60_001
    try:
        d.poll()
        assert False
    except OSError as e:
        print("   ", e)
    # The screen may show anything: the same picture is sent again, 180 s later
    assert d.pending() and 179_000 < d.wait_ms() <= 180_000
    del panel.log[:]
    now += 180_000
    refresh(d)
    assert panel.log == ["full", "sleep"] and ink(0, 0, 8, 8) == {"B"} and not d.pending()


def test_screen_test_program():
    # screen_test.py, with the real clock
    display.time = time
    panel.__init__()
    try:
        import screen_test
    finally:
        display.time = FakeTime
    assert panel.log == ["full", "sleep", "fast", "sleep"], panel.log
    assert ink(20, 60, 100, 100) == {"R"} and ink(150, 60, 100, 100) == {"B"} and "B" in ink(20, 200, 200, 8)


failed = 0
for name, f in sorted(globals().items()):
    if name.startswith("test_"):
        try:
            f()
            print("ok  ", name)
        except Exception as e:
            failed += 1
            print("FAIL", name)
            sys.print_exception(e)
print("%d failed" % failed)
sys.exit(1 if failed else 0)
