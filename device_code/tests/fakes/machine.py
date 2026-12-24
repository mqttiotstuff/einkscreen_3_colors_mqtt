# Replaces the machine module on a computer: understands the bytes sent to the
# SSD1683 controller and keeps the picture that the real panel would show.
import time

FULL_MS = 300  # shortened: the real panel needs about 25 s
FAST_MS = 50


class Panel:
    def __init__(self):
        self.ram = {0x24: bytearray(15000), 0x26: bytearray(15000)}
        self.black = bytearray(15000)  # 1 = black
        self.red = bytearray(15000)  # 1 = red
        self.sequence = 0
        self.command = None
        self.asleep = True
        self.busy_until = time.ticks_ms()
        self.log = []  # "full", "fast", "sleep"
        self.on_refresh = None

    def busy(self):
        return time.ticks_diff(self.busy_until, time.ticks_ms()) > 0

    def receive(self, data, is_data):
        assert not self.busy(), "command sent while the panel is busy"
        assert not self.asleep, "command sent while the panel sleeps"
        if not is_data:
            assert len(data) == 1
            self.command = data[0]
            if self.command == 0x20:
                self.activate()
        elif self.command in self.ram:
            assert len(data) == 15000
            self.ram[self.command][:] = data
        elif self.command == 0x22:
            self.sequence = data[0]
        elif self.command == 0x10:
            self.asleep = True
            self.log.append("sleep")

    def activate(self):
        new, other = self.ram[0x24], self.ram[0x26]
        duration = 0
        if self.sequence == 0xF7:
            for i in range(15000):
                self.red[i] = other[i]
                self.black[i] = ~new[i] & ~other[i] & 0xFF
            self.log.append("full")
            duration = FULL_MS
        elif self.sequence == 0xDC:
            for i in range(15000):  # only the pixels that differ are driven
                changed = new[i] ^ other[i]
                self.red[i] &= ~changed & 0xFF
                self.black[i] = (self.black[i] & ~changed | ~new[i] & changed) & 0xFF
            self.log.append("fast")
            duration = FAST_MS
        self.busy_until = time.ticks_add(time.ticks_ms(), duration)
        if duration and self.on_refresh:
            self.on_refresh(self)

    def pixel(self, x, y):
        i, bit = y * 50 + x // 8, 0x80 >> (x % 8)
        return "R" if self.red[i] & bit else "B" if self.black[i] & bit else "."

    def save(self, path):
        with open(path, "wb") as f:
            f.write(b"P6 400 300 255\n")
            for y in range(300):
                f.write(b"".join({"R": b"\xc8\x10\x10", "B": b"\0\0\0", ".": b"\xff\xff\xff"}[self.pixel(x, y)] for x in range(400)))


panel = Panel()


class Pin:
    IN = 0
    OUT = 1
    level = {}

    def __init__(self, number):
        self.number = number

    def init(self, mode, value=None):
        if value is not None:
            Pin.level[self.number] = value

    def value(self):
        assert self.number == 9, "only BUSY is read"
        return 1 if panel.busy() else 0

    def __call__(self, value):
        if self.number == 14 and value == 1 and Pin.level.get(14) == 0:
            panel.asleep = False
            panel.busy_until = time.ticks_ms()
        Pin.level[self.number] = value


class SPI:
    def __init__(self, id, **kw):
        assert kw["miso"] is None  # else pin 13, D/C, would become an input

    def write(self, data):
        assert Pin.level[10] == 0, "CS is not active"
        panel.receive(data, Pin.level[13] == 1)


def unique_id():
    return b"\x01\x02\x03\x04\x05\x06"
