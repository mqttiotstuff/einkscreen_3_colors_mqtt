# The sockets of MicroPython on a computer, with one behaviour of the ESP32:
# setblocking(True) removes the timeout. On Linux, the timeout would stay.
import usocket

getaddrinfo = usocket.getaddrinfo


class socket:
    def __init__(self):
        s = self.s = usocket.socket()
        self.connect = s.connect
        self.read = s.read
        self.write = s.write
        self.close = s.close
        self.settimeout = s.settimeout

    def setblocking(self, on):
        self.s.settimeout(None if on else 0)
