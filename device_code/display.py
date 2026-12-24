# Display server: executes the MQTT commands and decides when to refresh the panel.
# Same commands as https://github.com/mqttiotstuff/mqtt-agent-epaper4, plus red.
# The protocol is described in doc/mqtt.md.
import framebuf
import time
import ubinascii

black = 0
white = 1
red = 2

FULL_INTERVAL = 180_000  # ms between two full refreshes, to protect the panel
FAST_INTERVAL = 5_000  # ms between a refresh and the next fast one
FAST_LIMIT = 30  # fast refreshes in a row, then a full one cleans the shadows
DAILY = 24 * 3600_000  # ms: the panel must be refreshed once a day
BUSY_TIMEOUT = 60_000  # ms: a full refresh takes about 25 s


class Box:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h


class Picture:
    def __init__(self, buf, w, h):
        need = (w + 7) // 8 * h
        if len(buf) != need:
            raise ValueError("picture has %d bytes, expected %d" % (len(buf), need))
        self.fbImage = framebuf.FrameBuffer(buf, w, h, framebuf.MONO_HLSB)
        self.w = w
        self.h = h


def p64(base64string, w, h):
    return Picture(bytearray(ubinascii.a2b_base64(base64string)), w, h)


# Swaps 0 and 1 while copying a picture
_invert = framebuf.FrameBuffer(bytearray(1), 2, 1, framebuf.MONO_HLSB)
_invert.pixel(0, 0, 1)


class DisplayServer:
    # fast=False: every refresh is a full one
    def __init__(self, epd, width, height, fast=True):
        self.epd = epd
        self.width = width
        self.height = height
        self.fast = fast

        # Two planes, in the format of the panel controller.
        # buf: 1 = white, 0 = black. rbuf: 1 = red, whatever buf contains.
        # A red pixel is always white in buf.
        self.buf = bytearray(width * height // 8)
        self.rbuf = bytearray(width * height // 8)
        self.fb = framebuf.FrameBuffer(self.buf, width, height, framebuf.MONO_HLSB)
        self.rfb = framebuf.FrameBuffer(self.rbuf, width, height, framebuf.MONO_HLSB)
        self.clear()

        self._wanted = None  # (buf, rbuf) at the last update(), not on the screen yet
        self._shown = None  # (buf, rbuf) on the screen. None = unknown, after a start
        self._running = None  # (picture, full, start time) during a refresh
        self._full_at = None  # end of the last full refresh
        self._last_at = None  # end of the last refresh
        self._fast_count = 0

    # --- commands ---------------------------------------------------------

    def clear(self):
        self.fb.fill(1)
        self.rfb.fill(0)

    def box(self, x, y, w, h):
        return Box(x, y, w, h)

    def picture(self, picture, x, y, color=black):
        if color == black:
            self.fb.blit(picture.fbImage, x, y)
            self.rfb.fill_rect(x, y, picture.w, picture.h, 0)
        elif color == red:
            # Only the 0 bits are drawn: red in one plane, white in the other
            self.fb.blit(picture.fbImage, x, y, 0, _invert)
            self.rfb.blit(picture.fbImage, x, y, 0, _invert)
        else:
            raise ValueError("picture color must be 0 (black) or 2 (red)")

    def text(self, box, text, border=None, color=black):
        ink = self._planes(color)
        if border is not None:
            b = self._planes(border)
            self.fb.rect(box.x, box.y, box.w, box.h, b[0])
            self.rfb.rect(box.x, box.y, box.w, box.h, b[1])
        x = box.x
        y = box.y
        for c in text:
            if c == "\n":
                x = box.x
                y += 8
                continue
            if x >= box.x + box.w:
                x = box.x
                y += 8
            if y >= box.y + box.h:
                break
            if not 32 <= ord(c) < 127:
                c = "?"  # the built-in font has no other characters
            self.fb.text(c, x, y, ink[0])
            self.rfb.text(c, x, y, ink[1])
            x += 8

    def update(self):
        # Only remembers the picture: poll() refreshes the screen when it is allowed
        self._wanted = (bytes(self.buf), bytes(self.rbuf))

    @staticmethod
    def _planes(color):
        if color not in (black, white, red):
            raise ValueError("color must be 0 (black), 1 (white) or 2 (red)")
        return (0 if color == black else 1, 1 if color == red else 0)

    def execute(self, code):
        exec(code, {"d": self, "p64": p64, "black": black, "white": white, "red": red})

    # --- refresh ----------------------------------------------------------

    def poll(self):
        # To be called often. Never waits for the end of a refresh.
        now = time.ticks_ms()
        if self._running:
            late = time.ticks_diff(now, self._running[2]) > BUSY_TIMEOUT
            if self.epd.busy() and not late:
                return
            self._finish(now, late)
            if late:
                raise OSError("the screen stays busy, check the BUSY and RES wires")
            return

        if self._wanted is not None and self._wanted == self._shown:
            self._wanted = None  # nothing changed

        if self._full_at is not None and time.ticks_diff(now, self._full_at) >= DAILY:
            self._start(self._wanted or self._shown, True, now)
        elif self._wanted is not None and self.wait_ms(now) == 0:
            self._start(self._wanted, self._needs_full(), now)

    def pending(self):
        # True until the last update() is on the screen
        return self._running is not None or self._wanted is not None

    def wait_ms(self, now=None):
        # Time before the pending update can be shown
        if self._wanted is None or self._last_at is None:
            return 0
        if now is None:
            now = time.ticks_ms()
        if self._needs_full():
            since, interval = self._full_at, FULL_INTERVAL
        else:
            since, interval = self._last_at, FAST_INTERVAL
        return max(0, interval - time.ticks_diff(now, since))

    def _needs_full(self):
        return (
            not self.fast
            or self._shown is None
            or self._wanted[1] != self._shown[1]  # red appears, moves or disappears
            or self._fast_count >= FAST_LIMIT
        )

    def _start(self, picture, full, now):
        self._wanted = None
        self._running = (picture, full, now)
        if full:
            self.epd.start_full(picture[0], picture[1])
        else:
            self.epd.start_fast(self._shown[0], picture[0])

    def _finish(self, now, stuck):
        picture, full, started = self._running
        self._running = None
        self._last_at = now
        if stuck:
            # Nobody knows what the screen shows: full refresh again, after FULL_INTERVAL
            self._shown = None
            self._full_at = now
            if self._wanted is None:
                self._wanted = picture
        else:
            self._shown = picture
            if full:
                self._full_at = now
                self._fast_count = 0
            else:
                self._fast_count += 1
        self.epd.sleep()
        print("%s refresh: %d ms" % ("full" if full else "fast", time.ticks_diff(now, started)))
