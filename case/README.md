# Earlier case, for other parts

> **Do not print this case for the device of this project.** It is drawn for a Waveshare screen (103 × 78.5 mm), an Espressif ESP32-S3-DevKitC-1 board (25.4 mm wide) and buttons made of copper discs. The project uses a WeAct Studio screen, a YD-ESP32-23 board and TTP223 touch modules: use the case in [`doc/support/`](../doc/support/README.md).

This page keeps its description, in case you use those other parts one day. The program of this project does not read copper discs. It is wired for touch modules.

## Parts

| Qty | Part | Notes |
| --- | --- | --- |
| 1 | Waveshare **4.2inch e-Paper Module (B)**, black, white and red | With its cable. The label behind the panel should say **V2** |
| 1 | **ESP32-S3-DevKitC-1**, module WROOM-1, 8 MB of flash or more | Two USB-C ports, 25.4 mm wide |
| 4 | Copper tape discs, 13 mm | Conductive tape, cut with scissors |
| 4 | Thin wires, 15 cm | For the buttons |
| 4 | M2.5 × 5 screws | Screen module |
| 2 | M3 × 10 screws, head 6 mm at most | Case |
| 1 | USB-C cable and a 5 V, 1 A charger | |
| 2 | Wall screws, body 4 mm at most, head 5 to 8.5 mm | Only on a wall |

## Wiring style

| | Soldered | Jumper wires |
| --- | --- | --- |
| Thickness of the case | 28.4 mm | 38.4 mm |
| Screen cable | cut the black plugs off, solder the wires on the pins | plugged as it is |
| Files to print | `back_soldered`, `stand_soldered` | `back_jumpers`, `stand_jumpers` |

## Case

![Front view](../doc/images/dimensions-front.png)

![Back and side views](../doc/images/dimensions-back.png)

| | Wires soldered | Jumper wires |
| --- | --- | --- |
| Outside | 131.5 × 85.5 × **28.4** | 131.5 × 85.5 × **38.4** |
| Space for the pins under the ESP32 board | 10 | 20 |
| Back | `back_soldered.stl`, 56 cm³ | `back_jumpers.stl`, 72 cm³ |
| Stand, tilted by 15° | `stand_soldered.stl`, 60 cm³ | `stand_jumpers.stl`, 70 cm³ |
| Front | `front.stl`, 18 cm³ | the same |

| Detail | Value |
| --- | --- |
| Side walls / back / front | 3 / 2.4 / 3 |
| Plastic in front of the copper pads | 1.4, and 1.0 under the engraved ring |
| Space between the glass and the front | 0.6 |
| Holes for M3 / M2.5 screws in the plastic | 2.6 / 2.1 |

![Cut through the ESP32 board](../doc/images/case-section.png)

*Cut at the height of the ESP32 board. The front is at the top, the USB opening on the left.*

## Parts inside

| Part | Dimension | Source |
| --- | --- | --- |
| Screen module | 103 × 78.5 | [Waveshare drawing](../datasheets/module_4in2_dimensions.jpg) |
| Its holes | 3 from each edge, so 97 × 72.5 apart | same |
| Glass | 91 × 77 × 1.2 | [panel datasheet](../datasheets/panel_4in2_B_V2_datasheet.pdf), page 7 |
| Picture | 84.8 × 63.6, at 3.1 from the left, right and top edges of the glass, 10.3 from the bottom | same |
| ESP32-S3-DevKitC-1 | 62.74 × 25.4, antenna 6.3 further | [Espressif layout](../datasheets/ESP32-S3-DevKitC-1_layout.pdf) |
| Its rows of pins | 22.86 apart | same |

## Measure before printing

These values are not in the documents. They were estimated from photos or usual values.

| What | Assumed | Name in `case.scad` |
| --- | --- | --- |
| Glass on the module: left edge, bottom edge | 6 and 1 | `glass_pos` |
| Thickness of the module board | 1.6 | `mod` |
| Height of the small parts behind the module | 3 | `mod_parts` |
| White connector behind the module | 7.7 × 20 × 6 | `plug` |
| Pins under the ESP32 board, with their black plastic | less than 9 | `pin_space` |
| Length and width of your ESP32 board | 62.9 × 25.5 | `esp` |

The bottom position of the glass matters most: with an error above 0.8 mm, the window hides a line of pixels. Copies of the ESP32 board are often wider, around 28 mm: change `esp` and `esp_rows` if needed.

## Print

First [measure your parts](#measure-before-printing), and correct `case.scad` if needed.

| File | Position on the bed | Supports |
| --- | --- | --- |
| `button_test.stl` | as exported | no |
| `front.stl` | face down, as exported | no |
| `back_….stl` | outside on the bed, as exported | no |
| `stand_….stl` | on its side, as exported | no |

- PLA or PETG, 0.2 mm layers, 3 walls, 20 % infill.
- No metallic, carbon-filled or conductive filament: it blocks the WiFi and the touch buttons.
- Print `button_test` first: a small sample of the front, with the hollow of one button.

## Assemble

![Exploded view](../doc/images/case-exploded.png)

1. **Copper.** Solder a wire on each disc before sticking it. Press the discs into the four round hollows of the front, with the solder towards the inside.
2. **Screen.** Lay the front face down on a soft cloth. Place the module on its four supports, glass down, with its white connector on the side of the buttons. Tighten the four M2.5 screws gently, and stop as soon as they touch: a forced glass breaks.
3. **ESP32 board.** Pins down, USB ports towards the opening. Engage the USB side first, then press the antenna side until both clips hold it.
4. **Wires.** Plug the screen cable and connect the buttons. Lay the wires in the free space on the right, not over the antenna.
5. **Test again** before closing.
6. **Close.** Engage the two hooks of the left side, then lower the right side. No wire must be caught. Put the two M3 screws in from the back.
7. **Place it** in the stand, or on two wall screws 60 mm apart, with their heads 3 mm away from the wall.

| Back, inside | Front, inside |
| --- | --- |
| ![Back](../doc/images/case-back.png) | ![Front](../doc/images/case-front-inside.png) |

![On its stand](../doc/images/case-table.png)

## Build the files

```sh
uv run --with trimesh --with numpy --with scipy --with networkx python case/build.py
```

It exports the STL files, draws the pictures and looks for parts that touch each other.
