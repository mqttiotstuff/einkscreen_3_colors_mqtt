# 4.2" black, white and red e-paper panel, 400 x 300, SSD1683 controller
# (WeAct Studio 4.2" Epaper Module, panel E042A88).
# The command sequences follow GxEPD2_420c_GDEY042Z98, from the library
# https://github.com/ZinggJM/GxEPD2, used for panels with the same controller.
from time import sleep_ms, ticks_diff, ticks_ms

WIDTH = 400
HEIGHT = 300


class EPD:
    # Pins are machine.Pin objects
    def __init__(self, spi, cs, dc, rst, busy):
        self.spi = spi
        self.cs = cs
        self.dc = dc
        self.rst = rst
        self._busy = busy
        cs.init(cs.OUT, value=1)
        dc.init(dc.OUT, value=0)
        rst.init(rst.OUT, value=1)
        busy.init(busy.IN)

    # The start_ methods return at once. Wait until busy() is False, then call sleep().

    def start_full(self, bw, red):
        # bw: 1 = white, 0 = black. red: 1 = red
        self._wake()
        self._write_ram(0x24, bw)
        self._write_ram(0x26, red)
        self._activate(0xF7)

    def start_fast(self, old_bw, new_bw):
        # Black and white only. The controller compares both pictures and drives
        # only the pixels that differ: red pixels, white in both, stay red.
        self._wake()
        self._write_ram(0x26, old_bw)
        self._write_ram(0x24, new_bw)
        self._activate(0xDC)

    def busy(self):
        return self._busy.value() == 1

    def sleep(self):
        # Leaving the panel powered would damage it
        if self.busy():  # stuck: no command is allowed before a reset
            self._reset()
        self._activate(0xC3)  # voltages off
        self._wait(1000)
        self._command(0x10, b"\x11")  # deep sleep, until the next reset

    def _reset(self):
        self.rst(0)
        sleep_ms(10)
        self.rst(1)
        sleep_ms(10)

    def _wake(self):
        self._reset()
        self._command(0x12)  # software reset
        sleep_ms(10)
        self._wait(1000)
        self._command(0x01, bytes([(HEIGHT - 1) & 0xFF, (HEIGHT - 1) >> 8, 0]))  # number of lines
        self._command(0x3C, b"\x05")  # border
        self._command(0x18, b"\x80")  # built-in temperature sensor

    def _write_ram(self, command, data):
        last = HEIGHT - 1
        self._command(0x11, b"\x03")  # left to right, top to bottom
        self._command(0x44, bytes([0, WIDTH // 8 - 1]))
        self._command(0x45, bytes([0, 0, last & 0xFF, last >> 8]))
        self._command(0x4E, b"\x00")
        self._command(0x4F, b"\x00\x00")
        self._command(command, data)

    def _activate(self, sequence):
        self._command(0x22, bytes([sequence]))
        self._command(0x20)
        sleep_ms(2)  # time for BUSY to rise

    def _wait(self, timeout):
        start = ticks_ms()
        while self.busy() and ticks_diff(ticks_ms(), start) < timeout:
            sleep_ms(5)

    def _command(self, command, data=None):
        self.cs(0)
        self.dc(0)
        self.spi.write(bytes([command]))
        if data is not None:
            self.dc(1)
            self.spi.write(data)
        self.cs(1)
