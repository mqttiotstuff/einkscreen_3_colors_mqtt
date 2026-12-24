# 4.2" e-ink display server over MQTT

> [!WARNING]
> **Work in progress: this project is not finished.** The program has been tested on a computer, but not yet on the real board and screen. The touch buttons are not programmed yet, and the cases have never been printed. See the [status of each function](FUNCTIONS.md) and the [next steps](#next-steps).

A 4.2" black, white and red e-paper screen driven by an ESP32-S3. The device has no pages of its own: any program on the network sends drawing commands over MQTT, and the device draws them and refreshes the panel. Four touch buttons are planned. The program is written in MicroPython.

The drawing protocol is the one of [mqtt-agent-epaper4](https://github.com/mqttiotstuff/mqtt-agent-epaper4), so that the existing agents can drive this screen.

**To build the device, start with the [documentation](doc/README.md).**

## The case

Two 3D-printed cases for the same electronics. Neither has been printed yet.

| Box | Tree |
| --- | --- |
| ![Box, front view](doc/support/images/assembly.png) | ![Tree, front view](doc/tree/images/assembly.png) |
| ![Box, exploded view](doc/support/images/exploded.png) | ![Tree, exploded view](doc/tree/images/exploded.png) |
| 117 × 97 × 38 mm, touch buttons on the top | 165 × 198 mm on its base of 150 × 100 mm, touch buttons under the picture |
| [Description, printing and assembly](doc/support/README.md) | [`tree.scad`](doc/tree/tree.scad), parts to print in [`doc/tree/stl/`](doc/tree/stl/) |

## Functions

- **Drawing over MQTT**: pictures and text in black, white and red
- **Refresh**: fast for black and white, full for red, and only when the picture has changed
- **Connection**: automatic reconnection to WiFi and MQTT, the picture stays on the screen meanwhile
- **Still to write**: touch buttons, setup from a phone, picture restored after a restart

The full list, with the status of each function and the open decisions, is in [FUNCTIONS.md](FUNCTIONS.md).

## Protocol

Commands are short lines of Python, sent to `<base>/actuators/epaper4`:

```python
d.clear()
d.text(d.box(10, 10, 200, 16), "Hello", color=red)
d.update()
```

| Page | Content |
| --- | --- |
| [MQTT commands](doc/mqtt.md) | topics, commands, colours, bitmaps, refresh rules, safety |
| [MicroPython and the screen](doc/micropython.md) | installation, test of the screen, how the screen is driven |
| [Implementation](doc/implementation.md) | how the program works, tests |

## Hardware

| Item | Value |
| --- | --- |
| Controller | YD-ESP32-23 (VCC-GND Studio, also sold as YD-ESP32-S3): ESP32-S3-WROOM-1 module, same pinout as the ESP32-S3-DevKitC-1 |
| Flash | 8 MB (N8R2) or 16 MB (N16R8). They need [different MicroPython files](doc/micropython.md#1-install-micropython) |
| Board outline | 57.15 × 27.94 mm, 63.4 mm long with the antenna |
| Screen | [WeAct Studio 4.2" Epaper Module](https://github.com/WeActStudio/WeActStudio.EpaperModule), black, white and red, E042A88 panel, SSD1683 controller |
| Active area | 84.8 × 63.6 mm, 400 × 300 pixels |
| Module outline | 91.8 × 89.8 mm, one 3.2 mm hole in each corner, 2.8 mm from the edges |
| Operating temperature | 0 to 40 °C |

Wiring, from `device_code/board.py`. These pins differ from those of the original project. Diagram, precautions and checks: [`doc/wiring.md`](doc/wiring.md).

| Signal | GPIO |
| --- | --- |
| BUSY, CS, DIN, CLK, DC, RST | 9, 10, 11, 12, 13, 14 |
| Touch buttons 1 to 4 (`I/O` of the modules) | 4, 5, 6, 7 |

The screen and the touch modules also need GND and VCC, on **3.3 V, never 5 V**.

Of the two USB-C ports, use the one marked `COM` (CH343 serial converter) to flash and to read the log. The other one is the native USB port of the ESP32-S3.

## Limits to know

- **No animation and no clock with seconds**: the screen is slow, and refreshing it too often wears it out.
- **Red is slow to appear**: a change that involves red can wait up to 3 minutes after the previous full refresh. In the original project, `d.update()` always refreshed at once.
- **The fast refresh must be tested on the real panel**, for its quality and its effect on the red already displayed.
- Avoid direct sunlight, high temperature and high humidity, as the panel datasheet asks.

## Project layout

```text
FUNCTIONS.md              functions, their status, open decisions
datasheets/               panel, module and board documents
doc/                      parts, build notice, wiring, MicroPython, MQTT messages: start with doc/README.md
doc/support/              3D-printed case, box
doc/tree/                 3D-printed case, tree
case/                     earlier case, for other parts. Do not print it
device_code/              program of the device, in MicroPython
device_code/tests/        its tests, for a computer
device_code/screen_test.py test of the screen alone, without WiFi
examples/send_picture.py  sends a picture to the screen
```

## Install

See [MicroPython and the screen](doc/micropython.md).

## Next steps

1. Install the program on the real board, and run the [screen test](doc/micropython.md#3-test-the-screen): full refresh, fast refresh, red kept intact.
2. Send a page with [`examples/send_picture.py`](examples/send_picture.py), then run `epaper_info.py` from the original project, unchanged.
3. Write the touch buttons, then the setup page and the saved picture.
