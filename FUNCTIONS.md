# Functions

What the [e-ink display server](README.md) does, what is still to write, and the [open decisions](#open-decisions).

Status:

- **written**: exists in MicroPython, in `device_code/`. Tested on a computer, not yet on the device
- **to write**: wanted, but does not exist yet
- **proposed**: suggestion to accept, change or delete

## Drawing protocol

| ID | Function | Status |
| --- | --- | --- |
| P1 | Commands received as text on one MQTT topic, executed by MicroPython. See the [protocol](README.md#protocol) | written |
| P2 | `d.clear()`: fills the picture with white | written |
| P3 | `d.picture(p, x, y)`: places a bitmap made with `p64(...)` | written |
| P4 | `d.text(box, text, border, color)`: text in a box, with an optional border | written |
| P5 | `d.update()`: shows the picture on the screen. Nothing is shown before it | written |
| P6 | Several commands in one message, one per line | written |
| P7 | An error in a message is published on the error topic | written |
| P8 | Red, with `color=red` in `d.picture` and `d.text`. The messages of the original project still work | written |

## Refresh of the screen

| ID | Function | Status |
| --- | --- | --- |
| R1 | Only `d.update()` asks for a refresh | written |
| R2 | No refresh when the picture has not changed | written |
| R3 | Fast refresh for black and white changes, at least 5 s apart | written |
| R4 | Full refresh as soon as red is involved, at least 180 s apart | written |
| R5 | An update that must wait is kept. The screen then shows the picture as it was at the last `d.update()`, never a half-received one | written |
| R6 | Full refresh after 30 fast ones, to clean the shadows, and at least once every 24 h | written |
| R7 | Panel put to sleep after each refresh | written |
| R8 | Messages are still received during a refresh | written |

## Touch

| ID | Function | Status |
| --- | --- | --- |
| T1 | Four [TTP223 touch modules](https://fr.aliexpress.com/item/1005004539945651.html), read by the ESP32-S3 | to write |
| T2 | Short press and long press (0.8 s), sent over MQTT | to write |
| T3 | Changes of temperature and humidity are followed by the modules. A button already touched at start is ignored until released | to write |
| T4 | Buttons 1 and 4 held for 5 s: opens the setup page | to write |

## Device

| ID | Function | Status |
| --- | --- | --- |
| S1 | WiFi and MQTT setup from a phone, with the instructions shown on the screen | to write. For now, the settings are in `config.py` |
| S2 | Settings kept after a power cut | written |
| S3 | Automatic reconnection to WiFi and MQTT, also when the server falls silent. The picture stays on the screen meanwhile | written |
| S4 | Last picture saved in flash memory and restored after a restart | to write |
| S5 | State of the device published: online or offline, WiFi signal, last refresh, time before the next one | to write. For now, free memory every 2 s |
| S6 | Drawing code that also runs on a computer, for tests | written |
| S7 | Firmware update over WiFi | proposed |

## Open decisions

| ID | Question | Working assumption |
| --- | --- | --- |
| D1 | How is red requested? | **Decided: added to the protocol**, as `color=red` or `color=2` |
| D2 | Firmware that reads only the listed commands, or MicroPython, which executes any Python code? | **Decided: MicroPython.** The access to the command topic must be [protected](doc/mqtt.md#safety) |
| D3 | Which base topic? | `home/<device name>`, set in `config.py`. `esp27` directly replaces the original screen |
| D4 | Topic of the touch buttons? | `<base>/sensors/touch` |
| D5 | Text: only the 8 × 8 characters of the original, without accents, or also larger fonts? | 8 × 8 only. Larger text is sent as a picture |
| D6 | Shapes, areas and JSON messages of the earlier protocol: keep or delete? | **Decided: deleted**, with the C++ firmware |
| D7 | In the original, the character at the right edge is lost and the following lines are shifted by one character. Reproduce this? | No, treat it as a defect |
| D8 | Is a 3D-printed case part of this project? | Yes, two first designs, not printed yet: a [box](doc/support/README.md) and a [tree](doc/tree/tree.scad) |
