// Case for a WeAct Studio 4.2" e-paper module and a YD-ESP32-23 (ESP32-S3)
//
// Axes, as seen from the front: x to the right, y DOWN, z towards the back.
// Origin: top left corner of the display board. z = 0 is the front face.
// All dimensions in mm.

/* [View] */
// What to draw
part = "assembly"; // [assembly, exploded, inside, front, back, esp_test, collision, insertion, overlap, none]

/* [Wiring] */
// Free depth under the ESP32 board: 20.5 for Dupont plugs, about 7 for soldered wires
pin_room = 20.5;

/* [Display module: measure yours] */
// From datasheets/weact_4in2_board_shape.pdf and weact_4in2_board_3D.step.
// The pin header is at the top, the flat cable of the glass at the bottom.
disp_w = 91.8;
disp_h = 89.8;
disp_pcb = 1.6;        // thickness of the board alone (1.69 in the 3D model)
hole_inset = 2.8;      // hole centre to board edges
hole_d = 3.2;
pin_d = 2.8;           // pins of the front frame, in these holes
panel_w = 91;
panel_h = 77;
panel_top = 6.4;       // top of the glass, from the top of the board
panel_stack = 1.4;     // glass 1.15 + adhesive 0.25 (assumed)
active_w = 84.8;
active_h = 63.6;
active_top = 3.1;      // from the top of the glass
window_margin = 0.7;   // visible border around the active area

/* [ESP32 board: measure yours] */
// From datasheets/YD-ESP32-S3_dimensions.pdf. The board is wider and shorter than a DevKitC-1.
esp_l = 57.15;         // without the antenna
esp_w = 27.94;
pin_rows = 25.4;       // between the two rows of pins
esp_pcb = 1.6;
antenna_l = 6.24;      // part of the radio module that sticks out of the board
antenna_w = 18;
antenna_t = 0.8;       // thickness of the radio module at the antenna
usb_pitch = 12;        // between the centres of the two USB ports (read on the drawing)
usb_w = 8.94;          // width of a USB port
usb_axis = 1.6;        // height of the USB ports above the board
usb_stickout = 0.3;    // (read on a photo)

/* [Case] */
wall = 2.4;
front_t = 2.4;
side_room = 10;        // left and right of the display: screws
top_room = 1;
bottom_room = 1;
esp_gap = 8;           // display board to ESP32 board
esp_y = 52;            // centre of the ESP32 board
usb_slot_h = 9;        // room for the body of the USB plugs
touch_buttons = 4;     // TTP223 modules under the top wall, 0 to 4
touch_pitch = 22.4;    // the modules stay clear of the display columns and of its pin header
touch_pocket = 1;      // the rest of the wall stays between the module and the finger

/* [TTP223 touch module: measure yours] */
ttp_l = 15;
ttp_w = 11;
ttp_pcb = 1.2;         // thickness of the board alone (assumed)
ttp_parts = 1.5;       // parts on the inner side (assumed)
ttp_pad = 5.7;         // centre of the touch area, from the edge opposite the pins (read on a photo)

/* [Screws: M3 x 12 countersunk, straight into the plastic] */
screw_pilot = 2.6;
screw_l = 12;

/* [Hidden] */
$fn = 48;
e = 0.01;

// Levels, from front to back
pcb_front = front_t + panel_stack + 0.2;   // 0.2: the frame must not press on the glass
pcb_back = pcb_front + disp_pcb;
seam = pcb_back + 1.9;
esp_top = pcb_back + esp_gap;              // component side, facing the display
esp_bottom = esp_top + esp_pcb;
floor_in = esp_bottom + pin_room;
depth = floor_in + wall;
usb_z = esp_top - usb_axis;

// Inside of the case
x0 = -side_room;
x1 = disp_w + side_room;
y0 = -top_room;
y1 = disp_h + bottom_room;

// ESP32 board: USB ports on the left, antenna on the right
esp_x0 = x0 + 1;
esp_x1 = esp_x0 + esp_l;
usb_slot_w = esp_w - 2.8;  // narrower than the board: the wall holds it when a plug is pulled out
usb_front = esp_top - 3.2; // top of the USB ports

active_x = (disp_w - active_w) / 2;
active_y = panel_top + active_top;

screw_in = 4.2;        // screw axis to the inside of the walls
screw_tip = 1.6;
screw_head = screw_tip + screw_l;

echo(str("Outside: ", x1 - x0 + 2 * wall, " x ", y1 - y0 + 2 * wall, " x ", depth, " mm"));

// ---------- helpers ----------

module at_display_holes()
  for (x = [hole_inset, disp_w - hole_inset], y = [hole_inset, disp_h - hole_inset])
    translate([x, y, 0]) children();

// The inside of the wall corner is always towards -x -y in the children
module at_case_corners()
  for (sx = [0, 1], sy = [0, 1])
    translate([sx ? x1 : x0, sy ? y1 : y0, 0]) mirror([sx, 0, 0]) mirror([0, sy, 0]) children();

// Inside outline of the case, enlarged by o
module outline(o = 0)
  translate([x0 - o, y0 - o]) offset(1.6 + o) offset(-1.6 - o)
    square([x1 - x0 + 2 * o, y1 - y0 + 2 * o]);

function around(c, r) = [c - r, c + r];

module block(x, y, z) // each argument is [from, to]
  translate([x[0], y[0], z[0]]) cube([x[1] - x[0], y[1] - y[0], z[1] - z[0]]);

// ---------- front frame ----------

module front() {
  difference() {
    union() {
      difference() {
        union() {
          hull() {
            linear_extrude(e) outline(wall - 1);
            translate([0, 0, 1]) linear_extrude(seam - 1) outline(wall);
          }
          // tongue that slides into the back shell
          linear_extrude(seam + 1.6) outline(1);
        }
        translate([0, 0, front_t]) linear_extrude(depth) outline();
      }
      // supports and centring pins of the display
      at_display_holes() {
        translate([0, 0, front_t - e]) cylinder(d = 5.4, h = pcb_front - front_t + e);
        cylinder(d = pin_d, h = pcb_back + 0.8);
        translate([0, 0, pcb_back + 0.8 - e]) cylinder(d1 = pin_d, d2 = pin_d - 1, h = 0.6);
      }
      // screw posts
      at_case_corners()
        block([-1, screw_in + 3.5], [-1, screw_in + 3.5], [front_t - e, seam]);
      // pads that hold the USB ports down, to the left of the display
      for (s = [-1, 1])
        block([esp_x0 + 0.5, -1], around(esp_y + s * usb_pitch / 2, 3.5), [front_t - e, usb_front - 0.2]);
    }
    at_case_corners() translate([screw_in, screw_in, screw_tip - 0.4])
      cylinder(d = screw_pilot, h = depth);
    window();
    // the tongue leaves the USB opening free
    block([x0 - wall - 1, x0 + e], around(esp_y, usb_slot_w / 2 + 0.3), [seam, depth]);
  }
}

module window() {
  m = window_margin;
  translate([active_x - m, active_y - m, -1]) cube([active_w + 2 * m, active_h + 2 * m, front_t + 2]);
  b = front_t - 0.6; // 45 degree bevel, with a straight edge of 0.6 near the glass
  hull() {
    translate([active_x - m, active_y - m, b]) cube([active_w + 2 * m, active_h + 2 * m, e]);
    translate([active_x - m - b - e, active_y - m - b - e, -e])
      cube([active_w + 2 * (m + b + e), active_h + 2 * (m + b + e), e]);
  }
}

// ---------- back shell ----------

module back(clip = true) {
  difference() {
    union() {
      difference() {
        hull() {
          translate([0, 0, seam]) linear_extrude(depth - seam - 1) outline(wall);
          translate([0, 0, depth - e]) linear_extrude(e) outline(wall - 1);
        }
        translate([0, 0, -1]) linear_extrude(floor_in + 1) outline();
      }
      // columns that hold the display against the front frame
      at_display_holes()
        translate([0, 0, pcb_back + 0.1]) cylinder(d = 6, h = floor_in - pcb_back);
      for (x = [hole_inset, disp_w - hole_inset]) {
        block(around(x, 1.2), [y0 - 1, hole_inset], [seam + 2.5, floor_in + 1]);
        block(around(x, 1.2), [disp_h - hole_inset, y1 + 1], [seam + 2.5, floor_in + 1]);
      }
      // screw posts
      at_case_corners()
        block([-1, screw_in + 4.5], [-1, screw_in + 4.5], [seam, floor_in + 1]);
      esp_cradle(clip);
    }
    // groove for the tongue of the front frame
    difference() {
      translate([0, 0, seam - 1]) linear_extrude(1 + 1.9) outline(1.2);
      translate([0, 0, seam - 2]) linear_extrude(4) outline();
    }
    at_display_holes() translate([0, 0, pcb_back - 1]) cylinder(d = pin_d + 0.6, h = 4);
    at_case_corners() translate([screw_in, screw_in, 0]) {
      cylinder(d = 3.4, h = depth);
      translate([0, 0, screw_head - 1.6]) cylinder(d1 = 3.4, d2 = 6.4, h = 1.6);
      translate([0, 0, screw_head - e]) cylinder(d = 6.4, h = depth);
    }
    // USB opening, closed by the front frame
    block([x0 - wall - 1, x0 + e], around(esp_y, usb_slot_w / 2),
          [seam - 1, usb_z + usb_slot_h / 2]);
    vents();
    touch_pockets();
  }
}

module vents()
  for (i = [-4 : 4])
    translate([disp_w / 2 + i * 7, 20, floor_in - 1]) hull()
      for (y = [-7, 7]) translate([0, y, 0]) cylinder(d = 2.2, h = wall + 2);

// TTP223 modules, touch face flat against the inside of the top wall. Rings
// engraved on the outside show the centre of the touch area.
// In the children: origin at that centre, x towards the pins of the module.
module at_touch() {
  z = (seam + floor_in) / 2 + 1;
  if (touch_buttons > 0) for (i = [0 : touch_buttons - 1]) {
    x = (i - (touch_buttons - 1) / 2) * touch_pitch;
    // Pins of 1 and 2 face each other, and those of 3 and 4 too: away from the
    // columns of the display on the sides, and from its pin header in the middle
    translate([disp_w / 2 + x, y0, z]) mirror([i % 2, 0, 0]) children();
  }
}

module touch_pockets() at_touch() {
  g = 0.2;
  translate([-ttp_pad - g, -touch_pocket, -ttp_w / 2 - g]) cube([ttp_l + 2 * g, touch_pocket + e, ttp_w + 2 * g]);
  // deeper under the pins, for the ends of the wires
  translate([ttp_l - ttp_pad - 3, -touch_pocket - 0.6, -ttp_w / 2 + 0.5]) cube([3, 1, ttp_w - 1]);
  translate([0, -wall - e, 0]) rotate([-90, 0, 0]) difference() {
    cylinder(d = 11, h = 0.4);
    translate([0, 0, -1]) cylinder(d = 8.6, h = 3);
  }
}

// The board drops straight in, with its plugs already on the pins
module esp_cradle(clip = true) {
  // Two rails between the rows of pins. They start after the legs of the USB ports.
  rail = pin_rows / 2 - 1.27 - 0.4 - 1.2;
  for (s = [-1, 1])
    block([esp_x0 + 9, esp_x1 + 2], around(esp_y + s * rail, 1.2), [esp_bottom, floor_in + 1]);
  for (x = [esp_x0 + 9, esp_x0 + esp_l / 2])
    block([x, x + 2], around(esp_y, rail), [esp_bottom, floor_in + 1]);
  // thin rib under the edge of the board, between the legs of the two USB ports
  block([esp_x0, esp_x0 + 10], around(esp_y, 0.7), [esp_bottom, floor_in + 1]);

  // End stop: takes the push of a USB plug
  block([esp_x1 + 0.3, esp_x1 + 4], around(esp_y, rail + 1.2), [esp_top + 0.4, floor_in + 1]);

  // Clip over the tip of the antenna
  c = esp_x1 + antenna_l + 0.3;
  t = pin_room > 12 ? 1.8 : 1;
  h = esp_top - antenna_t - 0.2;
  if (clip) translate([0, esp_y + 5, 0]) rotate([90, 0, 0]) linear_extrude(10) polygon([
    [c + t, floor_in + 1], [c + t, h - 2], [c + t - 1, h - 2], [c - 1.3, h - 0.6], [c - 1.3, h],
    [c, h], [c, floor_in - 1.5], [c - 1.5, floor_in], [c - 1.5, floor_in + 1]]);
}

// ---------- dummy electronics ----------

module display() {
  color("RoyalBlue") difference() {
    block([0, disp_w], [0, disp_h], [pcb_front, pcb_back]);
    at_display_holes() cylinder(d = hole_d, h = depth);
  }
  px = (disp_w - panel_w) / 2;
  color("White") block([px, px + panel_w], [panel_top, panel_top + panel_h], [front_t + 0.2, pcb_front]);
  color("Gainsboro") block([active_x, active_x + active_w], [active_y, active_y + active_h],
                           [front_t + 0.15, front_t + 0.25]);
  // 2x4 pin header at the top, with Dupont plugs. Its pins also stick out in front.
  color("#333") block(around(disp_w / 2, 5.08), [0.66, 5.74], [pcb_back, pcb_back + 16.5]);
  color("Gold") block(around(disp_w / 2, 4.2), [1.5, 4.9], [pcb_front - 1.4, pcb_front]);
  // 1.25 mm connector, open towards the bottom, with its plug and the bend of the wires
  color("Ivory") block(around(disp_w / 2, 7.35), [19.7, 25.1], [pcb_back, pcb_back + 3.6]);
  color("DimGray") block(around(disp_w / 2, 5.5), [25.1, 33], [pcb_back, pcb_back + 4]);
  // flat cable: through the slot of the board, to its connector on the back
  color("Peru") block([17.2, 54.2], [panel_top + panel_h, 85.7], [front_t + 0.4, pcb_back + 1]);
  color("Peru") block([16.5, 30.5], [68, 85.7], [pcb_back, pcb_back + 1.2]);
  // coil, the tallest of the other parts
  color("DimGray") block([24.5, 29.6], [55.3, 60.4], [pcb_back, pcb_back + 2]);
}

module esp32() {
  color("#222") block([esp_x0, esp_x1], around(esp_y, esp_w / 2), [esp_top, esp_bottom]);
  tip = esp_x1 + antenna_l;
  color("DarkGreen") block([tip - 25.5, tip], around(esp_y, antenna_w / 2), [esp_top - antenna_t, esp_top]);
  color("Silver") block([tip - 25, tip - 6.6], around(esp_y, 8), [esp_top - 3.1, esp_top]);
  for (s = [-1, 1]) {
    color("Silver") block([esp_x0 - usb_stickout, esp_x0 + 5], around(esp_y + s * usb_pitch / 2, usb_w / 2),
                          [esp_top - 3.2, esp_top]);
    // rows of pins with Dupont plugs
    y = s * pin_rows / 2;
    color("#333") block([esp_x0 + 0.64, esp_x1 - 0.64], around(esp_y + y, 1.27),
                        [esp_bottom, min(esp_bottom + 16.5, floor_in - 1)]);
  }
}

module touch_modules() at_touch() {
  y = -touch_pocket + 0.02;
  color("Crimson") translate([-ttp_pad, y, -ttp_w / 2]) cube([ttp_l, ttp_pcb, ttp_w]);
  color("#333") translate([-ttp_pad + 1, y + ttp_pcb, -ttp_w / 2 + 1]) cube([ttp_l - 4, ttp_parts, ttp_w - 2]);
  // solder and first bend of the wires
  color("Silver") translate([ttp_l - ttp_pad - 2.7, y + ttp_pcb, -4]) cube([2.4, 3, 8]);
}

// Bodies of 11.6 x 7 mm, pushed in all the way
module usb_plugs()
  for (s = [-1, 1]) color("DimGray")
    block([x0 - 25, esp_x0 - usb_stickout - 0.1], around(esp_y + s * usb_pitch / 2, 5.8), around(usb_z, 3.5));

// M3 x 12 countersunk, only for the pictures
module screws() color("DarkGray") at_case_corners() translate([screw_in, screw_in, 0]) {
  translate([0, 0, screw_tip]) cylinder(d = 3, h = screw_l - 1.6);
  translate([0, 0, screw_head - 1.6]) cylinder(d1 = 3, d2 = 6, h = 1.6);
}

// ---------- output ----------

// Printing position: outer face on the bed
module print_front() front();
module print_back() translate([0, 0, depth]) rotate([180, 0, 0]) back();

module stand_up() rotate([-90, 0, 0]) children(); // screen vertical, for the pictures

if (part == "front") print_front();
else if (part == "back") print_back();
else if (part == "esp_test")
  // only the ESP32 holder and its USB opening, for a quick test print
  intersection() {
    print_back();
    translate([x0 - wall - 1, -esp_y - 17, -1]) cube([esp_x1 + antenna_l + 5 - x0 + wall, 34, depth]);
  }
else if (part == "collision") intersection() {
  union() { front(); back(); }
  // moved by 0.02 off their supports, so that only real collisions remain
  union() { translate([0, 0, 0.02]) display(); translate([0, 0, -0.02]) esp32(); usb_plugs(); touch_modules(); }
}
else if (part == "insertion") intersection() {
  back(clip = false); // the clip bends during this movement
  for (up = [0.02 : 3 : 25]) translate([0, 0, -up]) esp32();
}
else if (part == "overlap") intersection() { translate([0, 0, -0.02]) front(); back(); }
else if (part == "inside") stand_up() { color("LightSteelBlue") back(); esp32(); touch_modules(); }
else if (part != "none") { // "none": for scenes.scad, which draws by itself
  g = part == "exploded" ? 1 : 0;
  stand_up() {
    translate([0, 0, -60 * g]) color("WhiteSmoke") front();
    translate([0, 0, -25 * g]) display();
    translate([0, 0, 25 * g]) esp32();
    translate([0, 0, 60 * g]) { color("LightSteelBlue") back(); touch_modules(); }
  }
}
