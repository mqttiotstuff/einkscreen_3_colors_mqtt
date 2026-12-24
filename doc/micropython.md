# MicroPython and the screen

[Documentation](README.md) · [Build notice](build.md) · [Wiring](wiring.md) · **MicroPython** · [MQTT commands](mqtt.md) · [Implementation](implementation.md)

How to install MicroPython on the ESP32-S3, install the program, test the screen, and how the screen is driven.

> The program is tested on a computer with a simulated panel. **It has not run on the real board and screen yet**: the [screen test](#3-test-the-screen) is the first thing to do.

| Step | Result |
| --- | --- |
| [1. Install MicroPython](#1-install-micropython) | the board answers with a Python prompt |
| [2. Copy the screen files](#2-copy-the-screen-files) | the driver is on the board |
| [3. Test the screen](#3-test-the-screen) | black, red and the fast refresh are checked, without WiFi |
| [4. Start the display server](#4-start-the-display-server) | the screen obeys the MQTT messages |

You need a USB-C **data** cable and [uv](https://docs.astral.sh/uv/), which runs `esptool` and `mpremote` without installing them. Connect the [screen](wiring.md#screen) first, with the USB cable unplugged. Then plug the cable into the port marked **COM**.

## 1. Install MicroPython

**Choose the file.** It depends on the reference engraved on the metal cover of the module. Download it from the [ESP32_GENERIC_S3 page](https://micropython.org/download/ESP32_GENERIC_S3/).

| Module | Section of the page | File, version 1.29.0 |
| --- | --- | --- |
| N8R2 | Firmware | [`ESP32_GENERIC_S3-20260824-v1.29.0.bin`](https://micropython.org/resources/firmware/ESP32_GENERIC_S3-20260824-v1.29.0.bin) |
| N16R8 | Firmware (Support for Octal-SPIRAM) | [`ESP32_GENERIC_S3-SPIRAM_OCT-20260824-v1.29.0.bin`](https://micropython.org/resources/firmware/ESP32_GENERIC_S3-SPIRAM_OCT-20260824-v1.29.0.bin) |

Version 1.29.0 is the one used for the tests. Take 1.26 or later.

**Install it.** This erases everything on the board.

```sh
ls /dev/ttyACM* /dev/ttyUSB*      # name of the port
PORT=/dev/ttyACM0

uvx esptool --chip esp32s3 -p $PORT erase-flash
uvx esptool --chip esp32s3 -p $PORT write-flash 0 ~/Downloads/ESP32_GENERIC_S3-20260824-v1.29.0.bin
```

The address is `0` on the ESP32-S3. Other ESP32 models use another one.

**Check it.**

```sh
uvx mpremote connect $PORT exec "import sys, gc; print(sys.version, gc.mem_free())"
```

The second number is the free memory: about 2 million for N8R2, 8 million for N16R8. A few hundred thousand means that the extra memory of the module was not found: install the other file.

| Problem | Solution |
| --- | --- |
| No port appears | try another cable: many only charge. Use the port marked COM |
| Permission refused, on Linux | `sudo usermod -aG dialout $USER`, then log out and in again |
| The board does not answer | hold **BOOT**, press **RST**, release **BOOT**, and start the command again |

## 2. Copy the screen files

From the `device_code/` folder:

```sh
uvx mpremote connect $PORT cp board.py epaper4in2bwr.py display.py :
```

| File | Role |
| --- | --- |
| `board.py` | the pins and the SPI bus |
| `epaper4in2bwr.py` | driver of the panel: the commands sent to its SSD1683 controller |
| `display.py` | the picture in memory, the drawing commands, the choice and the timing of the refresh |

Nothing else to install: `framebuf`, for the drawing, and `umqtt.simple`, for MQTT, are already in MicroPython.

## 3. Test the screen

```sh
uvx mpremote connect $PORT run screen_test.py
```

This runs the test from the computer, without copying it, and without WiFi or MQTT.

| Step | What you must see | Message |
| --- | --- | --- |
| 1. Full refresh | the screen blinks for 15 to 25 s, then shows a red square on the left, a black one on the right, and a line of text at the top | `full refresh: … ms` |
| 2. Fast refresh, 5 s later | a second line of text appears in about 1.5 s, without blinking. **The square stays red** | `fast refresh: … ms` |

Wait 3 minutes before you run it again: full refreshes too close together wear the panel.

| Result | Look at |
| --- | --- |
| `TOO FAST` | BUSY not connected, or no supply on the screen |
| `the screen stays busy`, after one minute | BUSY and RES |
| The times are right, but nothing changes | SDA, SCL, CS, D/C, and the jumper on 4-Lines SPI |
| Noise, or a wrong picture | wires too long, SDA, SCL and D/C |
| Step 2 changes the red, or leaves strong shadows | set `FAST_REFRESH = False` in `config.py`. Every change then takes a full refresh, 180 s apart |

## 4. Start the display server

```sh
cp config_example.py config.py      # then fill in config.py: WiFi, MQTT server, BASE_TOPIC
uvx mpremote connect $PORT cp config.py main.py :
uvx mpremote connect $PORT reset
uvx mpremote connect $PORT repl     # shows the messages. Ctrl-] to leave
```

MicroPython starts `main.py` at each power-up. `MQTT connected, commands on …` must appear. If you see nothing, press **RST**: the messages printed before the connection of `repl` are lost.

The screen does not change until the first `d.update()`. Send the [test message](mqtt.md#send-a-whole-page).

**After a change** in a file, copy this file again, then `reset`. MicroPython itself does not need to be installed again.

## How the screen is driven

### Connection

The screen uses SPI in one direction only, at 4 MHz, mode 0, with three more signals:

| Signal | Pin | Role |
| --- | --- | --- |
| SDA, SCL, CS | 11, 12, 10 | SPI |
| D/C | 13 | low for a command, high for its data |
| RES | 14 | reset, low for 10 ms. The only way to wake the panel |
| BUSY | 9 | high while the panel works. No command may be sent then |

The pins are at the top of `board.py`. If you change one, change [Wiring](wiring.md) too.

`miso=None` must stay in the creation of `SPI`: without it, MicroPython takes pin 13 as an input, and D/C no longer works.

### Picture

The controller has two memories of 15 000 bytes, 1 bit per pixel. `display.py` keeps the picture in the same format, so that it is sent as it is.

| Pixel | `buf` | `rbuf` |
| --- | --- | --- |
| white | 1 | 0 |
| black | 0 | 0 |
| red | 1 | 1 |

A red pixel is always white in `buf`. The fast refresh depends on it.

### Refresh

| | Full | Fast |
| --- | --- | --- |
| Function of the driver | `start_full(bw, red)` | `start_fast(old_bw, new_bw)` |
| Memory `0x24` | `buf` | new `buf` |
| Memory `0x26` | `rbuf` | `buf` on the screen now |
| Sequence, command `0x22` | `0xF7` | `0xDC` |
| Expected duration | 15 to 25 s, blinks | about 1.5 s |
| Can change red | yes | no |

One refresh goes through these steps:

1. **Wake**: reset with RES, software reset `0x12`, then the settings: 300 lines, border, built-in temperature sensor.
2. **Send** both memories, about 60 ms.
3. **Start** with commands `0x22` and `0x20`. The function returns at once, and BUSY goes high.
4. **Wait** for BUSY to go low. Meanwhile, the program keeps receiving messages.
5. **Sleep**: voltages off, then deep sleep. A panel left powered would be damaged.

In a fast refresh, the controller only drives the pixels that differ between the two memories. Red pixels are 1 in both, so they should stay red.

These sequences come from the class `GxEPD2_420c_GDEY042Z98` of the [GxEPD2](https://github.com/ZinggJM/GxEPD2) library, for a panel with the same controller. The rules on *when* to refresh are in [Implementation](implementation.md#the-refresh).

### Draw without MQTT

To try something directly on the board, open the prompt with `uvx mpremote connect $PORT repl`, and press Ctrl-C to stop `main.py` if it runs:

```python
import board, display
d = display.DisplayServer(board.screen(), 400, 300)
d.text(d.box(10, 10, 200, 16), "Hello", color=display.red)
d.update()
while d.pending(): d.poll()
```

`update()` only asks for the refresh. `poll()` does the work, and must be called until `pending()` is false: this is what puts the panel to sleep. The new `DisplayServer` does not know when the last refresh was: wait 3 minutes yourself between two tries. Press **RST** to start `main.py` again.
