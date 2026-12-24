# Implementation in MicroPython

[Documentation](README.md) · [Build notice](build.md) · [Wiring](wiring.md) · [MicroPython](micropython.md) · [MQTT commands](mqtt.md) · **Implementation**

The program of the device, in [`device_code/`](../device_code/). It executes the [MQTT display commands](mqtt.md). Installation, first test and details of the screen: [MicroPython and the screen](micropython.md).

> Tested on a computer with MicroPython 1.29.0, a real MQTT server and a simulated panel. **Not yet tested on the ESP32-S3 with the real screen.**

## Files

| File | Role |
| --- | --- |
| `main.py` | Started at power-up. WiFi, MQTT, main loop |
| `board.py` | Pins and SPI bus of the screen |
| `display.py` | The commands (`d`, `p64`), the picture in memory, and the choice of the refresh |
| `epaper4in2bwr.py` | Driver of the panel (SSD1683 controller) |
| `config.py` | Your settings. Copy of `config_example.py`, never published |
| `screen_test.py` | [Test of the screen](micropython.md#3-test-the-screen) alone. Started from the computer, not copied |
| `tests/` | Tests for a computer. Not copied to the device |

## From a message to the screen

```mermaid
flowchart LR
    A[MQTT message] --> B["on_message()<br>main.py"]
    B --> C["execute()<br>display.py"]
    C -->|"d.clear, d.picture, d.text"| D[picture in memory]
    C -->|"d.update"| E[copy of the picture]
    D -.-> E
    E --> F["poll()<br>is it allowed yet?"]
    F -->|full or fast| G["epaper4in2bwr.py"]
    G --> H[panel]
```

1. `main.py` receives a message and gives it to `d.execute()`.
2. `execute()` runs it with Python's `exec()`. The message only sees `d`, `p64`, `black`, `white` and `red`, in a new space each time. This is why variables do not survive.
3. The drawing commands change the picture in memory. `update()` only makes a copy of it.
4. The main loop calls `poll()` about every 10 ms. It starts the refresh when the waiting times are over, and returns at once.
5. During the refresh, `poll()` watches the BUSY wire, and messages are still received. At the end, it puts the panel to sleep.

An error in a message is caught in `on_message()` and published on `<base>/errors`.

## The picture in memory

Two planes of 15 000 bytes, `buf` for black and white and `rbuf` for red, in the [format of the controller](micropython.md#picture).

**How red is drawn.** `d.picture(..., color=red)` copies the bitmap into both planes with MicroPython's `blit()`. A small palette swaps 0 and 1, and the value 0 is declared transparent. The 0 bits of the bitmap therefore become 1 in both planes, which is red, and the 1 bits change nothing. A black bitmap overwrites `buf`, and erases the same rectangle in `rbuf`.

## The refresh

`display.py` keeps the picture that is on the screen, and compares it with the one to show.

| Constant | Value | Role |
| --- | --- | --- |
| `FULL_INTERVAL` | 180 s | minimum between two full refreshes |
| `FAST_INTERVAL` | 5 s | minimum before a fast refresh |
| `FAST_LIMIT` | 30 | fast refreshes before a full one |
| `DAILY` | 24 h | maximum without a full refresh |
| `BUSY_TIMEOUT` | 60 s | then the panel is considered stuck. An error is published, and the same picture is sent again after `FULL_INTERVAL` |

The 180 s are a rule of Waveshare for a panel of the same type. The datasheet of the WeAct panel gives no minimum, so this cautious value is kept. It does recommend a refresh every 24 h.

What the driver sends for a full and for a fast refresh is described in [MicroPython and the screen](micropython.md#refresh).

## The connection

`main.py` must work for months without help. While it is offline, the picture stays on the screen, and a refresh that has started is finished.

| What happens | What the device does |
| --- | --- |
| WiFi lost | closes the MQTT connection at once, and opens a new one when the WiFi is back |
| Server stopped | tries again every 5 s |
| Server silent, without closing the connection | a ping leaves every 2 s. After 10 without any answer, the device connects again |
| Network cut in the middle of a message | gives up after 10 s, and connects again. The message is not executed |

The last case needs `BoundedSocket`: `umqtt.simple` removes the timeout of its socket as soon as a message starts to arrive, and the device would then wait forever.

## Tests on a computer

Both need Docker. Run them from the root of the project. The last line must be `0 failed`.

```sh
docker run --rm -v "$PWD/device_code:/code:ro" -w /code micropython/unix:v1.29.0 tests/test_display.py
uv run --with paho-mqtt --with pillow device_code/tests/test_mqtt.py
```

| Test | What it checks |
| --- | --- |
| `test_display.py` | the drawing commands, the choice of the refresh and the waiting times, the driver, `screen_test.py` |
| `test_mqtt.py`, about 1 min | the real `main.py` with a real Mosquitto server: a page sent by `send_picture.py`, errors, a message of 20 KB, and the network failures above |

`tests/fakes/` replaces what a computer does not have. `machine.py` is the panel: it reads the bytes sent to the controller, rebuilds the picture, and refuses a command sent while the panel is busy or asleep. The tests cannot show how the real panel reacts to the sequences.

## Add a command

1. Add a method to `DisplayServer` in `display.py`. It is available at once as `d.name(...)`.
2. Draw in **both** planes: `self._planes(color)` gives the value for each one.
3. Add a test in `tests/test_display.py`, and a line in [MQTT commands](mqtt.md#commands).

For example, a filled rectangle:

```python
    def fill(self, box, color=black):
        ink = self._planes(color)
        self.fb.fill_rect(box.x, box.y, box.w, box.h, ink[0])
        self.rfb.fill_rect(box.x, box.y, box.w, box.h, ink[1])
```

## Not done yet

- the four touch buttons, on pins 4 to 7
- a setup page on a phone: the settings are in `config.py`
- the picture saved in flash memory. After a restart, the screen keeps its picture, but the memory starts white: send the whole page again, not only a part
