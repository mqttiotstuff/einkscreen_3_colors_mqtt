# Printed elements

[Documentation](../README.md) · [Parts](../parts.md) · [Build notice](../build.md) · [Case](README.md) · **Printed elements**

What each detail of the two printed parts is for, with its size and the setting that changes it in [`case.scad`](case.scad). All values are in mm.

Left, right, top and bottom are always **seen from the front** of the device.

## Dimensions

![Front view](images/dim_front.svg)

![Left side](images/dim_side.svg)

| | Front frame | Back shell |
| --- | --- | --- |
| File | [`stl/front.stl`](stl/front.stl) | [`stl/back.stl`](stl/back.stl) |
| Size as printed | 116.6 × 96.6 × 10.2 | 116.6 × 96.6 × 32.4 |
| Plastic | 21 cm³ | 69 cm³ |
| Walls | 2.4 | 2.4 |

## Front frame

*Seen from behind: left and right are swapped.*

![Numbered elements of the front frame](images/elements_front.png)

| No. | Element | What it does | Size | Setting |
| --- | --- | --- | --- | --- |
| 1 | Window | Shows the picture and hides the edge of the glass | 86.2 × 65, so 0.7 around the picture. 45° bevel on the outside | `window_margin`, `panel_top` |
| 2 | 4 supports with pins | The supports carry the board of the screen, so that nothing presses on the glass. The pins centre it | support 5.4 wide, pin 2.8, for holes of 3.2 | `pin_d`, `hole_inset` |
| 3 | 4 screw posts | The screws cut their thread here | 7.7 × 7.7, hole 2.6, about 6 of thread | `screw_pilot`, `screw_l` |
| 4 | 2 pads | Hold the USB ports down when the case is closed | 7 × 7.5, 0.2 above the ports | `usb_pitch`, `usb_axis` |
| 5 | Tongue | Slides into the groove of the back shell, aligns the two parts and hides the light | 1 thick, 1.6 high | |
| 6 | Gap in the tongue | Leaves the USB opening free | 25.7 wide | follows `esp_w` |

## Back shell

*Seen from the front, slightly from below, without the electronics.*

![Numbered elements of the back shell](images/elements_back.png)

*Seen from behind.*

![Outside of the back shell](images/elements_outside.png)

| No. | Element | What it does | Size | Setting |
| --- | --- | --- | --- | --- |
| 1 | 4 columns | Hold the board of the screen against the front frame. The pins of the front go into their holes | 6 wide, 30 high, hole 3.4 | `pin_d`, `hole_inset` |
| 2 | 4 screw posts | Guide the screws | 8.7 × 8.7, hole 3.4 | `screw_in` |
| 3 | 2 rails and 2 cross bars | Carry the ESP32 board, between its rows of pins | 2.4 wide, 20.5 high | `pin_rows`, `pin_room` |
| 4 | Thin rib | Carries the USB end of the board, between the legs of the ports | 1.4 wide, 10 long | |
| 5 | End stop | Takes the force when you push a USB plug | 3.7 thick, 0.3 from the board | `esp_l` |
| 6 | Clip | Snaps over the antenna end and keeps the board down | 10 wide, 1.8 thick, lip of 1.3 | `antenna_l`, `antenna_t` |
| 7 | USB opening | Access to the two ports. Its edges hold the board when you pull a plug out. The front frame closes its fourth side | 25.1 × 9 | `usb_slot_h` |
| 8 | Groove | Receives the tongue of the front frame | 1.2 wide, 1.9 deep | |
| 9 | 9 vents | Let the heat of the ESP32 out | 2.2 × 16.2, every 7 | in `vents()` |
| 10 | 4 pockets | Hold the touch modules close to the finger | 15.4 × 11.4 × 1, and 0.6 deeper under the pins | `ttp_l`, `ttp_w`, `touch_pocket` |
| 11 | 4 rings | Show where to press | 11 outside, 8.6 inside, 0.4 deep | `ttp_pad`, `touch_pitch` |
| 12 | 4 screw holes | The heads of the screws disappear inside | 6.4 wide, 24.5 deep | `screw_l` |

## How the layers stack up

![Cut through the ESP32 board](images/cut_board.svg)

From the front face to the back face:

| From | To | Layer |
| --- | --- | --- |
| 0 | 2.4 | front plate |
| 2.4 | 4 | glass, with 0.2 of play |
| 4 | 5.6 | board of the screen |
| 5.6 | 13.6 | free space: parts of the screen, module of the ESP32, wires |
| 13.6 | 15.2 | ESP32 board |
| 15.2 | 35.7 | pins and Dupont plugs (`pin_room`) |
| 35.7 | 38.1 | back wall |

The two parts meet at 7.5 from the front.

![Cut through a touch button](images/cut_touch.svg)

The finger is 1.4 mm away from the module, and 1 mm under the ring.

## Test piece

[`stl/esp_test.stl`](stl/esp_test.stl) is a slice of the back shell with elements 3 to 7: 70.8 × 34 × 30.6, 16 cm³. Print it before the rest, and check with the real board that:

1. it goes down between the rails with its plugs on,
2. the clip snaps over the antenna end without breaking,
3. both USB plugs go in all the way.

## The model, module by module

Everything is in [`case.scad`](case.scad). The settings are at the top, by group.

| Module | Draws |
| --- | --- |
| `front()`, `window()` | front frame, elements 1 to 6 |
| `back()` | back shell, elements 1, 2, 7, 8 and 12 |
| `esp_cradle()` | elements 3 to 6 of the back shell |
| `vents()` | element 9 |
| `touch_pockets()` | elements 10 and 11 |
| `display()`, `esp32()`, `touch_modules()`, `usb_plugs()`, `screws()` | simplified electronics and screws, for the checks and the pictures. Not printed |
| `at_display_holes()`, `at_case_corners()`, `at_touch()` | positions shared by both parts |

| File | Role |
| --- | --- |
| [`Makefile`](Makefile) | exports the STL files, draws the pictures, looks for collisions |
| [`scenes.scad`](scenes.scad), [`draw.py`](draw.py) | numbered pictures, dimensions and cuts of this documentation |

## Change something

| You want | Change | Then |
| --- | --- | --- |
| Soldered wires, case 24.6 deep instead of 38.1 | `pin_room = 7` | cut the pins short. The clip becomes 1 mm thick: PETG only |
| Fewer buttons | `touch_buttons`, 0 to 4 | also leave out their [wires](../wiring.md#touch-buttons) |
| Other touch modules | `ttp_…` values | |
| More sensitive buttons | `touch_pocket`, 1.2 at most | less plastic remains above the module |
| Better WiFi | larger `esp_gap` | the case becomes deeper |
| Tighter or looser screws | `screw_pilot`, 2.5 to 2.7 | |

After any change:

```sh
make            # STL files and general pictures
make check      # must answer OK three times
make pictures   # pictures of this page
```

The sizes in the drawings follow the model. Those in the tables of this page do not: correct them by hand.
