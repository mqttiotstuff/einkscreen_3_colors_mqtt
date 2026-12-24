# Build notice

[Documentation](README.md) · [Parts](parts.md) · **Build notice** · [Wiring](wiring.md) · [Printed elements](support/elements.md) · [MicroPython](micropython.md) · [MQTT commands](mqtt.md)

From the parts to the finished device. **Test everything on the table before closing the case:** the BOOT and RST buttons cannot be reached afterwards.

> Nothing has been printed yet, and the program has not run on a real board yet. Expect small adjustments, and print the test piece first.

| Step | Result |
| --- | --- |
| [1. Check and measure](#1-check-and-measure) | the model matches your parts |
| [2. Print](#2-print) | test piece, front frame, back shell |
| [3. Prepare the touch modules](#3-prepare-the-touch-modules) | four modules in a chain |
| [4. Wire on the table](#4-wire-on-the-table) | everything connected, outside the case |
| [5. Install MicroPython and test the screen](#5-install-micropython-and-test-the-screen) | black, red and the fast refresh work |
| [6. Install the program](#6-install-the-program) | the device is connected to WiFi and MQTT |
| [7. Test on the table](#7-test-on-the-table) | the screen obeys the messages, the buttons light up |
| [8. Assemble](#8-assemble) | finished device |

## 1. Check and measure

1. Check each part as described in [Parts](parts.md).
2. With a caliper, measure the values listed in [Measure first](support/README.md#measure-first).
3. If one differs, correct it at the top of [`case.scad`](support/case.scad), then run `make` and `make check` in `doc/support/`.

The values that matter most are the position of the glass (`panel_top`), its thickness (`panel_stack`) and the distance between the USB ports (`usb_pitch`).

## 2. Print

| Order | File | Position | Supports |
| --- | --- | --- | --- |
| 1 | [`esp_test.stl`](support/stl/esp_test.stl) | as exported | no |
| 2 | [`front.stl`](support/stl/front.stl) | as exported, front face on the bed | no |
| 3 | [`back.stl`](support/stl/back.stl) | as exported, back on the bed | no |

- PETG, 0.2 mm layers, 3 walls, 20 % infill.
- No carbon-filled, metallic or conductive filament: it blocks the WiFi and the buttons.
- Try the ESP32 board in the test piece **before** printing the back shell. The three points to check are [here](support/elements.md#test-piece).
- Then try the screen on the four pins of the front frame. It must go in without force, and the whole picture area must be visible in the window. If a pin is too tight, sand it. Do not push on the glass.

## 3. Prepare the touch modules

Work with the parts of the modules towards you. The **TOUCH** face is on the other side.

1. Leave the pads **A** and **B** open.
2. Solder a short wire between the `VCC` of modules 1 and 2, 2 and 3, 3 and 4. Do the same with `GND`.
3. Solder a long wire on `VCC` and another on `GND` of one module.
4. Solder a long wire on `I/O` of each module, and mark it 1 to 4.
5. Cut the ends flush on the TOUCH side. They must not stand out by more than 0.5 mm.

In the case, the pins of modules 1 and 2 face each other, and so do those of 3 and 4. Look at the [picture](#step-a-touch-modules) before you cut the short wires: modules 1 and 3 are turned the other way from 2 and 4.

## 4. Wire on the table

**USB cable unplugged.** The full tables, the precautions and the checks with a multimeter are in [Wiring](wiring.md).

![Wiring](images/wiring.svg)

| Screen | ESP32 | | Touch | ESP32 |
| --- | --- | --- | --- | --- |
| BUSY | 9 | | I/O of 1 | 4 |
| RES | 14 | | I/O of 2 | 5 |
| D/C | 13 | | I/O of 3 | 6 |
| CS | 10 | | I/O of 4 | 7 |
| SCL | 12 | | VCC, common | **3V3**, second pin |
| SDA | 11 | | GND, common | GND, on the other row |
| GND | GND | | | |
| VCC | **3V3**, first pin | | | |

Follow the names printed on the boards. Never use `5Vin`. Before plugging the USB cable in, check that there is no lasting beep between `3V3` and `GND`.

## 5. Install MicroPython and test the screen

Plug the USB cable into the port marked **COM**, then follow steps 1 to 3 of [MicroPython and the screen](micropython.md):

1. [Install MicroPython](micropython.md#1-install-micropython), with the file made for your module.
2. [Copy the screen files](micropython.md#2-copy-the-screen-files).
3. [Test the screen](micropython.md#3-test-the-screen). It shows a red and a black square, then adds a line of text without blinking.

This test needs neither WiFi nor MQTT: if it fails, the cause is the wiring or the screen.

## 6. Install the program

Fill in `config.py` and start the program, as described in [Start the display server](micropython.md#4-start-the-display-server).

| Setting | Value |
| --- | --- |
| `WIFI_SSID`, `WIFI_PASSWORD` | your 2.4 GHz network |
| `MQTT_HOST`, `MQTT_PORT` | address of the MQTT server. The port is 1883, unless you changed it |
| `MQTT_USER`, `MQTT_PASSWORD` | `None` if the server has no accounts |
| `BASE_TOPIC` | start of the topics, different for each screen |

`MQTT connected, commands on …` must appear in the messages of the program. To change a setting later, you need the USB cable again: its ports stay reachable when the case is closed.

## 7. Test on the table

From the root of the project, with your own values:

```bash
sudo apt install mosquitto-clients      # once
S=192.168.1.10                          # your MQTT server. Add -u and -P if it has a user
B=home/epaper1                          # BASE_TOPIC

mosquitto_sub -h $S -v -t "$B/#"        # in a second terminal: shows everything
uv run --with paho-mqtt --with pillow examples/send_picture.py page.png --host $S --base $B
mosquitto_pub -h $S -t $B/actuators/epaper4 -m 'd.text(d.box(10, 10, 200, 16), "Hello")
d.update()'
```

`page.png` is any picture, preferably with some red.

| Test | Expected |
| --- | --- |
| Nothing sent | a number on `sensors/health` every 2 s |
| Picture | the whole page, with its red, after a full refresh |
| Text | `Hello` is added in about 1.5 s. The red stays intact |
| Finger on the TOUCH face of each module | its small light is on. The program does not read the buttons yet |
| The same through the top wall of the back shell | the same |
| Server or WiFi stopped, then started again | the picture stays, then `epaper4` arrives on the base topic |

**Do not go further until every line works.**

## 8. Assemble

Unplug the USB cable. Take the Dupont plugs off the ESP32 board if they are in the way, and mark them first.

### Step A. Touch modules

![Touch modules under the top wall](support/images/step_touch.png)

1. Lay the back shell with its opening towards you.
2. Put each module in its pocket, **TOUCH face against the plastic**. Button 1 is on the left. The pins of 1 and 2 face each other, and so do those of 3 and 4.
3. Press the module flat, without an air gap. Fix it with a drop of hot glue on two edges, never under the TOUCH face.
4. Lay the wires along the top wall, towards the ESP32 board.

### Step B. ESP32 board

![ESP32 board going down into the back shell](support/images/step_board.png)

1. Put all 14 plugs on the pins of the board: 8 for the screen, 6 for the buttons.
2. Hold the board with its components towards you and its USB ports towards the opening.
3. Lower it **straight down** onto the rails. Guide the wires to the sides, not under the rails.
4. Press on the antenna end until the clip snaps over it. Do not press on the metal cover.
5. Try a USB plug in both ports.

### Step C. Screen

![Screen going onto the front frame](support/images/step_screen.png)

1. Lay the front frame face down on a soft cloth, and remove the protective film of the screen, if it has one.
2. Lower the screen onto the four pins, glass down. Its **pin header** goes at the top of the case, and its orange flat cable at the bottom.
3. Hold it by the edges of its board, never by the glass.

### Step D. Close

![Closing the case](support/images/step_close.png)

1. Stand both parts next to each other and connect the cable to the screen.
2. Lay the wires in the free space along the top and the right wall. Keep them **away from the antenna** and from the four columns.
3. Plug the USB cable in and **do the tests of step 7 again**, with the small lights of the four buttons: they cannot be checked once the case is closed. Then unplug it.
4. Bring the two parts together. The tongue goes into the groove, and the pins of the front into the columns. They must meet without force: if not, a wire is caught.
5. Put the four M3 × 12 screws in from the back. Tighten them in a cross, gently, and stop as soon as they resist: the plastic thread is easily stripped.

### Step E. Final check

- The picture is centred in the window, and nothing presses on the glass.
- `sensors/health` arrives every 2 s, without interruption, at the place where the device will stay.

The device stands on its own, with the USB cable on the left.

## Repair

Unplug the cable, remove the four screws, and separate the two parts slowly: the cable of the screen joins them. To take the ESP32 board out, pull the clip back with a fingernail and lift the antenna end first.

## If something goes wrong

Faults of the wiring, the screen and the buttons: see the [table in Wiring](wiring.md#check-before-closing).

| What happens | What to check |
| --- | --- |
| Nothing on `sensors/health` | the messages of the program with `mpremote … repl`, then `config.py`: 2.4 GHz WiFi, address, user and password of the MQTT server |
| A message changes nothing | the `errors` topic, and `d.update()` at the end. Red can wait up to 180 s |
| The picture is upside down | the screen is turned: its pin header goes at the top |
| A button worked on the table, but not in the case | air gap under the module, or finger outside the ring |
| A button stays active | wire pressed against the module, or glue under the TOUCH face |
| `sensors/health` often stops | wires in front of the antenna, or access point too far |
| The case does not close | wire caught under a column, or Dupont plugs longer than `pin_room` |

## Care

- Use it between 0 and 40 °C, away from direct sunlight and humidity.
- Leave it powered: the program refreshes the panel once a day, as its datasheet recommends.
- Before storing it, make the screen white with `d.clear()` and `d.update()`. Store it face up, and refresh it at least every three months.
- Clean the window with a dry, soft cloth.
