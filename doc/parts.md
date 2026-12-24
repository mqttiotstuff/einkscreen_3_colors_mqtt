# Parts

[Documentation](README.md) · **Parts** · [Build notice](build.md) · [Wiring](wiring.md) · [Printed elements](support/elements.md) · [MicroPython](micropython.md)

Everything to buy or to prepare, what each part does, and how to check it when it arrives. The two printed parts of the case are described in [Printed elements](support/elements.md).

## Shopping list

| Qty | Part | Used for |
| --- | --- | --- |
| 1 | [Screen module](#screen-module), WeAct Studio 4.2", black, white and **red** | shows the picture |
| 1 | [ESP32 board](#esp32-board), YD-ESP32-23 | runs the program |
| 4 | [Touch modules](#touch-modules), TTP223, 15 × 11 mm (sold by 10) | the buttons |
| 1 | Cable for the 1.25 mm, 8-pin connector of the screen, with Dupont sockets, or 8 Dupont wires for its pin header | screen to ESP32 |
| 6 | Wires of about 15 cm with a Dupont socket at one end | touch modules to ESP32 |
| 6 | Thin wires of about 4 cm | supply, from one touch module to the next |
| 4 | [Screws](#screws), M3 × 12, countersunk | close the case |
| 90 cm³ | PETG filament, about 112 g if printed solid | the case |
| 1 | USB-C **data** cable, and a 5 V supply of 1 A or more | installation, then power |

Also needed: an MQTT server on your network, such as Mosquitto, and a 2.4 GHz WiFi network. The device draws nothing without them.

**Tools:** 3D printer with a bed of at least 120 × 100 mm, soldering iron, hot glue, multimeter, caliper, and a screwdriver with a shaft longer than 30 mm and thinner than 6 mm.

## Screen module

[WeAct Studio 4.2" Epaper Module](https://github.com/WeActStudio/WeActStudio.EpaperModule): a glass panel glued on a board. It keeps its picture without power.

| | |
| --- | --- |
| Panel and controller | E042A88, SSD1683 |
| Picture | 400 × 300 pixels, 84.8 × 63.6 mm, one pixel is 0.212 mm |
| Board | 91.8 × 89.8 × about 1.6 mm |
| Holes | 4, diameter 3.2 mm, centres 2.8 mm from the edges, 86.2 × 84.2 mm apart |
| Glass | 91 × 77 × 1.15 mm, 6.4 mm below the top edge of the board |
| Supply | 3.3 V, about 6 mA during a refresh, 3 µA at most asleep |
| Connections | the same 8 signals on the 1.25 mm connector and on the 2 × 4 pin header |
| Use | 0 to 40 °C, 35 to 70 % humidity |

**In the device:** behind the window of the front frame, pin header at the top.

**Check on arrival**

- It is the black, white and **red** version. WeAct also sells a black and white one, which looks the same.
- No crack in the glass, and no fold in its flat cable.
- On the back, the solder jumper is on **4-Lines SPI**. **SB3** closed means a supply of 3.3 V only.
- Is the pin header already soldered? Its pins stand out behind the board. The case has room for them.

Documents: [board drawing](../datasheets/weact_4in2_board_shape.pdf), [schematic](../datasheets/weact_4in2_schematic.pdf), [panel](../datasheets/weact_4in2_panel_E042A88_BWR.pdf), [connector](../datasheets/weact_connector_1.25mm_8P.pdf), [3D model](../datasheets/weact_4in2_board_3D.step).

## ESP32 board

YD-ESP32-23 from VCC-GND Studio, also sold as YD-ESP32-S3. It connects to WiFi, receives the messages and draws the picture.

| | |
| --- | --- |
| Module | ESP32-S3-WROOM-1, N8R2 (8 MB of flash) or N16R8 (16 MB). Both work, with [different MicroPython files](micropython.md#1-install-micropython) |
| Board | 57.15 × 27.94 mm, 63.4 mm long with the antenna. Yours measures 64 × 28 mm |
| Rows of pins | 2 × 22, 25.4 mm apart |
| USB ports | 2 × USB-C. **COM** is used for the installation and the messages, the other one is the native port of the ESP32-S3 |
| Supply | 5 V by USB. Its regulator gives 3.3 V to the screen and to the buttons |
| Buttons | **BOOT**: held during a restart, prepares the board for the installation. **RST**: restart |

**In the device:** on the left, at mid-height, USB ports in the opening of the case and components towards the screen.

**Check on arrival**

- The rows of pins are soldered, and point away from the components.
- The width is about 28 mm. A 25.4 mm board (Espressif DevKitC-1) does not fit this case.

Documents: [dimensions](../datasheets/YD-ESP32-S3_dimensions.pdf), [schematic](../datasheets/YD-ESP32-S3_schematic_V1.4.pdf).

## Touch modules

[TTP223 modules](https://fr.aliexpress.com/item/1005004539945651.html), red. Each one detects a finger through the plastic and sets its output high.

| | |
| --- | --- |
| Board | 15 × 11 mm. Thickness to measure |
| Pins | `GND`, `I/O`, `VCC` |
| Supply | 2.5 to 5.5 V according to the seller. **3.3 V here**, because `I/O` follows the supply |
| Pads A and B | open, as delivered. A closed reverses the output, B closed makes the button self-locking |
| Light | on while the module is touched |

**In the device:** glued in the four pockets under the top wall, **TOUCH** face against the plastic.

**Check on arrival:** connect `VCC` to 3V3 and `GND` to GND, wait one second, then touch the TOUCH face. The light must be on while you touch it, and off afterwards. Do it for the four you use: they are hard to replace once glued.

## Screws

Four M3 × 12 countersunk screws go from the back, straight into the plastic of the front frame.

- **Head:** 6.2 mm at most. It goes down a hole of 6.4 mm.
- **Length:** 12 mm. A longer one can come through the front.
- No nuts or threaded inserts.

## Wires

| Wires | Number | Length |
| --- | --- | --- |
| Screen to ESP32 | 8 | 15 to 20 cm |
| `I/O` of each touch module to ESP32 | 4 | about 15 cm |
| `VCC` and `GND` of the first touch module to ESP32 | 2 | about 15 cm |
| `VCC` and `GND` from one touch module to the next | 6 | about 4 cm |

The modules are 22.4 mm apart. The default case leaves 20.5 mm for the Dupont plugs under the ESP32 board. Soldered wires need only 7 mm: see [Printed elements](support/elements.md#change-something).
