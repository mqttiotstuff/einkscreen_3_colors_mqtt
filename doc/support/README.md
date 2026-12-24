# 3D-printed case

A box in two parts for the WeAct Studio 4.2" e-paper module and the YD-ESP32-23 board. It stands on its own on a table, with the USB cable on the left side and four touch buttons on the top.

**State: first design, never printed.** The dimensions come from the datasheets. Measure [the points below](#measure-first) before printing.

Each detail, with its purpose and its dimensions: [Printed elements](elements.md).

![Front view](images/assembly.png)

| | |
| --- | --- |
| Outside | 116.6 × 96.6 × 38.1 mm |
| With soldered wires instead of Dupont plugs | 24.6 mm deep |
| Plastic | 90 cm³, about 112 g if printed solid |
| Screws | 4 countersunk M3 × 12, straight into the plastic |

## How it holds together

![Exploded view](images/exploded.png)

- **Screen**: four pins of the front frame go through the corner holes of the module. Four columns of the back shell keep it in place. The glass itself is never pressed.
- **ESP32 board**: it has no screw holes. It rests on two rails between its rows of pins, with the components towards the screen. A clip holds the antenna end, and two pads of the front frame hold the USB ports down. The walls take the force when you plug or unplug a cable.
- **Connectors of the screen**: on its back, at the top. There is room for the small 1.25 mm plug, or for Dupont plugs on the pin header.
- **Touch buttons**: four pockets for TTP223 modules, 15 × 11 mm, inside the top wall. A ring on the outside shows where to press. From the front, button 1 is on the left. Wiring: [wiring.md](../wiring.md#touch-buttons).

| Back shell with the ESP32 board | Front frame, seen from behind |
| --- | --- |
| ![Back shell](images/inside.png) | ![Front frame](images/front_inside.png) |

## Measure first

These values are assumed, or read on a drawing or a photo. Correct them at the top of [`case.scad`](case.scad), then run `make`.

| Measure | Parameter | Value now |
| --- | --- | --- |
| Thickness of the module board alone | `disp_pcb` | 1.6 mm |
| Glass and its adhesive, above the board | `panel_stack` | 1.4 mm |
| Width and height of the module board | `disp_w`, `disp_h` | 91.8 and 89.8 mm |
| Hole centres to the edges, hole diameter | `hole_inset`, `hole_d` | 2.8 and 3.2 mm |
| Top edge of the board to the top edge of the glass | `panel_top` | 6.4 mm |
| Distance between the centres of the USB ports | `usb_pitch` | 12 mm |
| How far the USB ports stick out of the board | `usb_stickout` | 0.3 mm |
| Length of a Dupont plug on its pin, plus the bend of the wire | `pin_room` | 20.5 mm |
| Touch module, length and width | `ttp_l`, `ttp_w` | 15 and 11 mm |
| Touch module, thickness of the board alone and height of its parts | `ttp_pcb`, `ttp_parts` | 1.2 and 1.5 mm |

The holes of the module must let a 2.8 mm pin through (`pin_d`). The values of the module come from the [WeAct drawing](../../datasheets/weact_4in2_board_shape.pdf) and its [3D model](../../datasheets/weact_4in2_board_3D.step).

## Print

| File | Use |
| --- | --- |
| [`stl/esp_test.stl`](stl/esp_test.stl) | Print this first: only the holder of the ESP32 board, with its USB opening |
| [`stl/front.stl`](stl/front.stl) | Front frame |
| [`stl/back.stl`](stl/back.stl) | Back shell |

- The files are already in the right position, with the outer face on the bed. No supports.
- 0.2 mm layers and 3 walls are a good start.
- PETG is better than PLA for the clip, which has to bend. Do not use carbon-filled or metallic filament: it blocks the WiFi and disturbs the touch buttons.

## Assemble

Follow the [build notice](../build.md#8-assemble), with a picture for each step.

## Change the design

The sources need OpenSCAD 2021.01 or later. From this folder:

```sh
make                               # STL files and pictures
make pictures                      # numbered pictures, dimensions and cuts
make check                         # looks for collisions
make check OPTS='-D pin_room=7'    # the same for soldered wires
```

`case.scad` contains simplified models of the screen, the board, its plugs and the USB cables. `make check` verifies that nothing collides, and that the ESP32 board can be lowered in with its plugs on. It only knows the dimensions in the file, so it does not replace a test print.

For soldered wires, set `pin_room = 7` and cut the pins short. The clip is then shorter and stiffer, so use PETG.

## Still to check on a real print

- WiFi signal with the case closed: the antenna is about 7 mm behind the board of the screen. If it is weak, increase `esp_gap`.
- Position of the window around the picture. `window_margin` gives 0.7 mm on each side.
- Sensitivity of the touch buttons, through 1.4 mm of plastic (1 mm under the ring).
- Fit of the clip and of the screws (`screw_pilot`, 2.6 mm).
