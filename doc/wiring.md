# Wiring

The pins of the screen are set at the top of [`device_code/board.py`](../device_code/board.py). If you change one there, change it here too. This wiring has not been tested on real parts yet.

![Wiring diagram](images/wiring.svg)

Four parts to connect:

| Part | Connection |
| --- | --- |
| YD-ESP32-23 (ESP32-S3) | the centre of the wiring, its J1 row of pins, and one GND of J2 |
| WeAct Studio 4.2" Epaper Module, black, white and red | 8 wires |
| 4 TTP223 touch modules | 1 signal wire each, plus a shared 3.3 V and GND |
| Power | USB cable on the ESP32 board |

**Unplug the USB cable before you change any wire.**

## Find the right pins

Hold the ESP32 board with the components towards you, antenna up and USB ports down. **J1 is the row on the left.** Its first pin, `3V3`, is next to the antenna, and its last pin, `GND`, is next to the USB ports.

Follow the names printed on the boards, not the colours of the wires: they vary from one cable to another, and those of the diagram are arbitrary.

## Screen

The wires are listed in the order of the small 1.25 mm connector on the back of the [WeAct module](https://github.com/WeActStudio/WeActStudio.EpaperModule).

| Screen module | ESP32 board | Position on J1 | Role |
| --- | --- | --- | --- |
| BUSY | 9 | 15 | the screen tells that it is working |
| RES | 14 | 20 | reset |
| D/C | 13 | 19 | command or data |
| CS | 10 | 16 | selects the screen |
| SCL | 12 | 18 | SPI clock |
| SDA | 11 | 17 | SPI data, to the screen |
| GND | GND | 22 | ground |
| VCC | **3V3** | 1 | 3.3 V supply |

- **Use `3V3` for VCC, not `5Vin`.** Depending on its solder jumpers, the module only accepts 3.3 V: SB3 closed means 3.3 V only, SB4 and SB5 closed mean 3.3 to 5 V.
- `SCL` and `SDA` are the SPI clock and data here, not an I2C bus. Other modules call them `CLK` and `DIN`.
- `5Vin` sits between `14` (RES) and `GND`. Check these two wires twice.
- The order is not the same on both sides, so the wires cross.
- The solder jumper on the back must be on **4-Lines SPI**, as delivered.
- The 2 × 4 pin header at the edge of the module carries the same signals, in two rows. Use the connector or the header, not both.

## Touch buttons

> The MicroPython program does not read the buttons yet. Their pins are reserved, so you can wire them now.

Four red [TTP223 modules](https://fr.aliexpress.com/item/1005004539945651.html), 15 × 11 mm. Each one detects the finger by itself, and its output `I/O` goes high while it is touched.

| Module | ESP32 board | Position |
| --- | --- | --- |
| I/O of button 1 | 4 | J1, 4 |
| I/O of button 2 | 5 | J1, 5 |
| I/O of button 3 | 6 | J1, 6 |
| I/O of button 4 | 7 | J1, 7 |
| VCC of all four | **3V3** | J1, 2 |
| GND of all four | GND | J2, 22, next to the USB ports |

- **Never connect VCC to `5Vin`.** `I/O` would then send 5 V to the ESP32, which only accepts 3.3 V.
- Run one VCC wire and one GND wire from module to module, then to the board.
- Leave the solder pads **A** and **B** of the modules open, as delivered. B closed is the self-locking mode of the advertisement: one touch on, one touch off. A closed reverses the signal.
- The face marked **TOUCH** goes flat against the inside of the plastic, without an air gap. The parts and the wires are on the other side. Cut the ends of the wires flush on the TOUCH side.
- Do not touch the buttons during the first second after power-up: the modules set themselves at that moment.

The [case](support/README.md) has a pocket for each module under its top wall. Seen from the front, button 1 is on the left.

## Power

Connect one USB cable to the port marked **COM**, on the side opposite J1 (the `TX` and `RX` side). It supplies the board and the screen, and it also carries the serial messages of the program. Once the device is installed, any 5 V USB supply of 1 A or more is suitable.

The screen needs very little: about 6 mA while it refreshes, according to its datasheet. The `3V3` pin of the board is enough.

## Pins to leave free

| Pins | Reason |
| --- | --- |
| 0, 3, 45, 46 | read by the ESP32-S3 at start. 0 is also the BOOT button |
| 19, 20 | USB port |
| TX, RX | serial messages, on the COM port |
| 35, 36, 37 | used by the memory of some versions of the module (N8R8, N16R8) |
| 48 | colour LED, when the `RGB` solder pads of the board are joined |

Free for later additions: 1, 2, 8, 15, 16, 17, 18, 21, 38, 39, 40, 41, 42, 47.

## Inside the case

Seen from the front, the USB ports are on the left, the antenna is on the right and J1 is at the top. The connectors of the screen are at the top, in the middle, on its back.

- Run the wires of the screen along the top, not in front of the antenna: they would weaken the WiFi.
- The case is drawn for Dupont plugs on the pins. With soldered wires, it can be thinner: see `pin_room` in [`case.scad`](support/case.scad).

## Check before closing

With the USB cable **unplugged** and a multimeter in continuity mode:

1. `3V3` and `GND`: no lasting beep.
2. VCC of the screen or of the touch modules, and `5Vin` of the board: no beep.
3. Each wire: a beep from one end to the other, and none with the wire next to it.

Then connect USB, install MicroPython and run the [screen test](micropython.md#3-test-the-screen). It needs neither WiFi nor MQTT.

| What you see | Look at |
| --- | --- |
| Nothing on the screen, no error | VCC, GND, SDA, SCL, CS, D/C, and the jumper on 4-Lines SPI |
| `the screen stays busy` | BUSY and RES |
| `TOO FAST`, and the screen does not change | BUSY not connected, or no supply on the screen. A normal full refresh takes about 25 s |
| Wrong picture, or noise | SDA, SCL and D/C, or wires that are too long. 20 cm is fine |
| A button does not react, and its small light stays off | VCC and GND of the module, air gap between the module and the plastic |
| The small light changes every other touch | pad B is closed |

Each module has a small light that is on while it is touched. It shows whether the module detects your finger, even without a program.
