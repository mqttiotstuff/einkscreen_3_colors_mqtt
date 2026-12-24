# Wiring of the screen. The full table is in doc/wiring.md.
from machine import SPI, Pin

import epaper4in2bwr

BUSY = 9
CS = 10
SDA = 11
SCL = 12
DC = 13
RES = 14


def screen():
    # miso=None is needed: by default MicroPython takes pin 13, which is D/C here
    spi = SPI(1, baudrate=4_000_000, polarity=0, phase=0, sck=Pin(SCL), mosi=Pin(SDA), miso=None)
    return epaper4in2bwr.EPD(spi, cs=Pin(CS), dc=Pin(DC), rst=Pin(RES), busy=Pin(BUSY))
