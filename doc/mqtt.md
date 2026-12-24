# MQTT display commands

[Documentation](README.md) · [Build notice](build.md) · [Wiring](wiring.md) · [MicroPython](micropython.md) · **MQTT commands** · [Implementation](implementation.md)

A program draws on the screen by sending short lines of Python over MQTT. The commands are those of [mqtt-agent-epaper4](https://github.com/mqttiotstuff/mqtt-agent-epaper4), so its messages work unchanged. This version adds **red**.

## In short

```python
d.clear()
d.text(d.box(10, 10, 200, 16), "Hello")
d.text(d.box(10, 30, 200, 16), "in red", color=red)
d.update()
```

Send this text to `<base>/actuators/epaper4`. The commands draw in memory, and `d.update()` shows the result.

## Topics

`<base>` is `BASE_TOPIC` in `config.py`, for example `home/epaper1`. Each screen has its own.

| Topic | Direction | Content |
| --- | --- | --- |
| `<base>/actuators/epaper4` | to the screen | commands |
| `<base>/errors` | from the screen | why a message failed, for example `NameError: name 'p' isn't defined` |
| `<base>/sensors/health` | from the screen | free memory in bytes, every 2 s. No message for 10 s means that the screen is offline |
| `<base>` | from the screen | `epaper4`, at each connection |

- Send with **QoS 1** if you can: the server then sends a message again if it was not received. QoS 0 also works.
- Do **not** set the retain flag: the message would be executed again at each reconnection.
- What is sent while the screen is offline is lost. Send the page again when `<base>` says `epaper4`.

## Coordinates and colours

The screen has 400 × 300 pixels. `x` goes to the right and `y` goes **down**, from the top left corner. What goes beyond the edges is cut.

| Value | Name | Colour |
| --- | --- | --- |
| `0` | `black` | black |
| `1` | `white` | white |
| `2` | `red` | red, added to the original protocol |

The names can be used directly in the messages: `color=red` and `color=2` are the same. The original device knows neither the names nor the value 2.

## Commands

| Command | Effect |
| --- | --- |
| `d.clear()` | Makes the whole picture white |
| `p64(data, w, h)` | Makes a [bitmap](#bitmaps) from base64 text |
| `d.picture(p, x, y, color=black)` | Places a bitmap, with its top left corner at `x`, `y` |
| `d.box(x, y, w, h)` | Makes a box for `d.text` |
| `d.text(box, text, border=None, color=black)` | Writes text in a box |
| `d.update()` | Shows the picture on the screen, as soon as [it is allowed](#when-the-screen-changes) |

### `d.picture`

| `color` | 0 bits | 1 bits |
| --- | --- | --- |
| `black`, default | black | **white**: the tile replaces what was there |
| `red` | red | **unchanged**: the red is added to what was there |

For a tile with the three colours, send the black part first, then the red part at the same place:

```python
p = p64("AP8A/wD/AP8=", 8, 8)
d.picture(p, 100, 100)
p = p64("/wD/AP8A/wA=", 8, 8)
d.picture(p, 100, 100, color=red)
```

This draws lines that are black, then red, then black…

### `d.text`

- The characters are 8 × 8 pixels, the only size. For larger text, accents or symbols, send a picture.
- Only the unaccented letters, the digits and the usual signs exist (ASCII). Any other character, such as `é`, is shown as `?`.
- The text continues on the next line at the right edge of the box, or at `\n`. It stops at the bottom of the box.
- `border` draws a frame of 1 pixel on the edge of the box, in the given colour.
- The background is not erased. To replace a text, cover it with a white picture, or draw the whole page again.

```python
d.text(d.box(10, 260, 120, 24), "Frost tonight\n-3 C", border=red, color=black)
```

## Bitmaps

- One bit per pixel: **0 = ink, 1 = no ink**.
- The leftmost pixel is the highest bit of the byte.
- Each line is padded to a whole byte: `ceil(w / 8) × h` bytes in all. A 50 × 50 tile has 350 bytes. A wrong size gives an error.
- The bytes are sent as base64.

This is what Pillow gives for a black and white image: `image.convert("1").tobytes()`.

## Send a whole page

The usual method is to draw the page on the computer, with any tool, then to send it as tiles. In order:

1. `d.clear()`
2. one message per tile of 50 × 50 pixels, 48 at most. Tiles without ink can be skipped
3. `d.update()`

[`examples/send_picture.py`](../examples/send_picture.py) does this for any picture, and separates black from red:

```sh
uv run --with paho-mqtt --with pillow examples/send_picture.py page.png --host 192.168.1.10 --base home/epaper1
```

![Page received by the device program](images/mqtt-example.png)

*Page sent by this script, then two texts added with `d.text`. Picture taken from the test on a computer, with a simulated panel.*

In your own program, `commands(image)` from this script gives the list of messages.

For a simple test, without Python:

```sh
mosquitto_pub -h 192.168.1.10 -t home/epaper1/actuators/epaper4 -m 'd.clear()
d.text(d.box(10, 10, 200, 16), "Hello", color=red)
d.update()'
```

## When the screen changes

`d.update()` does not block and does not always act at once: a refresh is slow, and too many wear the panel.

| Change since the last picture shown | Refresh | Expected duration | Wait since the previous one |
| --- | --- | --- | --- |
| Nothing | none | | |
| Black and white only | fast | about 1.5 s | 5 s |
| Red appears, moves or disappears | full, blinks | 15 to 25 s | **180 s** since the last full one |

- An update that must wait is kept. If others follow, only the last one is shown.
- The screen shows the picture **as it was at `d.update()`**. A page that is still arriving is never shown half finished.
- The first update after a start is always full, and has no wait.
- If the panel does not answer, `OSError: the screen stays busy…` is published on `<base>/errors`, and the picture is sent again after 180 s.
- After 30 fast refreshes, the next one is full, to clean the shadows. A full one also happens after 24 h without any.
- Keep red for what changes rarely, and draw clocks and values in black.

The original device refreshed at each `d.update()`, without waiting.

## Rules of the messages

- Each message is a small Python program, executed by MicroPython. Several commands, loops and calculations are allowed.
- A variable only exists inside its own message: `p = p64(...)` and `d.picture(p, ...)` must travel together.
- After an error, the rest of the message is ignored, but **the commands before it stay drawn**.
- Keep a message under about 20 KB. This is enough for a bitmap of the whole screen.

## Safety

**Whoever can write to the command topic controls the device completely**: the messages are programs. They can read `config.py`, with the WiFi and MQTT passwords, and an endless loop blocks the device until it is unplugged.

- Give the device its own MQTT user, and allow only your own programs to write to `<base>/actuators/epaper4`. With Mosquitto, this is done with an `acl_file`.
- Do not open the MQTT server to the Internet. The messages travel without encryption.

## Differences from the original

| Subject | mqtt-agent-epaper4 | This device |
| --- | --- | --- |
| Colours | black, white | black, white, red |
| `d.update()` | refreshes at once, and blocks | respects the waiting times, does not block |
| Text at the right edge | one character lost, next lines shifted by one | fixed |
| Error text | message only | type and message |
| Connection lost | the device restarts and erases the screen | it reconnects, and the picture stays |
