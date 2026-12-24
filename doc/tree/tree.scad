// Tree-shaped case: the screen is in the crown, the four touch buttons are
// apples under the picture, and the USB cable leaves behind the trunk.
//
// Same electronics as ../support/case.scad. All the measures of the parts and
// the holders of the ESP32 board come from that file: correct them there.
// Same axes: x to the right, y DOWN, z towards the back, z = 0 is the front face.
include <../support/case.scad>
part = "none"; // case.scad draws nothing by itself

/* [View] */
tree_part = "assembly"; // [assembly, exploded, inside, rear, front, back, base, collision, insertion, overlap]

/* [Tree] */
// Inside of the crown: circles [x, y, radius]. They must surround the screen board.
leaves = [[30, 2, 30], [66, -2, 27], [4, 22, 29], [92, 20, 31], [-6, 56, 27], [99, 54, 28],
          [8, 86, 30], [84, 86, 31], [46, 93, 31]];
trunk_w = 46;          // inside, under the crown
foot_w = 58;           // inside, at the bottom
foot_y = 160;          // inside of the bottom wall
apple_y = [104.5, 107, 107, 104.5];
engraving = 0.4;

/* [Base] */
base_w = 150;
base_d = 100;
base_h = 11;
socket = 7;            // depth of the foot in the base
socket_gap = 0.3;

/* [Position of the ESP32 board: upright, USB ports down] */
board_x = disp_w / 2;
board_y = 99;          // edge with the USB ports

// M3 x 12 countersunk, from the back: crown left, right, top, and trunk
screws_at = [[-17, 50], [109, 50], [40, -16], [board_x - 19, 137], [board_x + 19, 137]];
cable_hole = [16, 12]; // a USB-C plug goes through
cable_y = 143;

// ---------- outline ----------

module crown() {
  offset(r = -4) offset(r = 4) {
    for (c = leaves) translate([c[0], c[1]]) circle(c[2], $fn = 60);
    square([disp_w, disp_h]);
  }
}

module trunk() {
  c = board_x;
  polygon([[c - trunk_w / 2, 100], [c + trunk_w / 2, 100], [c + trunk_w / 2, 132], [c + foot_w / 2, foot_y - 12],
           [c + foot_w / 2, foot_y], [c - foot_w / 2, foot_y], [c - foot_w / 2, foot_y - 12], [c - trunk_w / 2, 132]]);
}

// Replaces the rectangle of case.scad
module outline(o = 0) offset(r = o) offset(r = -5) offset(r = 5) { crown(); trunk(); }

// Solid with a 1 mm bevel on its outer face. The outline is not convex: no hull() here.
module bevelled(h) {
  for (i = [0 : 3]) translate([0, 0, i * 0.25]) linear_extrude(h - i * 0.25) outline(wall - 1 + i / 3);
}

// Replaces the positions of case.scad: behind the front face, under the picture.
// In the children: y towards the inside, x towards the pins of the module.
module at_touch()
  for (i = [0 : 3])
    translate([disp_w / 2 + (i - 1.5) * touch_pitch, apple_y[i], front_t]) rotate([90, 0, 0])
      mirror([i % 2, 0, 0]) children();

module at_screws() for (p = screws_at) translate([p[0], p[1], 0]) children();

// From the lying position of case.scad to upright, USB ports down
module upright() translate([board_x, board_y, 0]) rotate(-90) translate([-esp_x0, -esp_y, 0]) children();

// ---------- decoration, engraved in the front ----------

module arc(r, from, to, w = 1.4)
  for (a = [from : 10 : to - 10]) hull() for (b = [a, a + 10]) translate(r * [cos(b), sin(b)]) circle(d = w, $fn = 8);

module decoration() translate([0, 0, -e]) linear_extrude(engraving + e) decoration_2d();

module decoration_2d() {
  // foliage, outside of a plain frame around the picture
  difference() {
    for (c = leaves) translate([c[0], c[1]]) {
      a = atan2(c[1] - 48, c[0] - 46);
      arc(c[2] - 6, a - 42, a + 18);
      arc(c[2] - 13, a - 12, a + 42);
    }
    translate([active_x - 6, active_y - 6]) square([active_w + 12, active_h + 12]);
    translate([-2, 93]) square([disp_w + 4, 24]); // apples
  }
  // stem and leaf of the apples. The touch_pockets of case.scad draw the round part.
  for (i = [0 : 3]) translate([disp_w / 2 + (i - 1.5) * touch_pitch, apple_y[i]]) {
    hull() { translate([0, -5.5]) circle(d = 1.2); translate([0.8, -8]) circle(d = 1.2); }
    translate([3.2, -7.8]) rotate(-20) scale([1, 0.5]) circle(d = 4.4);
  }
  // bark
  for (l = [[-15, 131, 150], [-8, 128, 143], [-3, 139, 152], [4, 129, 147], [10, 136, 151], [16, 130, 145]])
    hull() for (y = [l[1], l[2]]) translate([board_x + l[0] * (1 + (y - 130) / 100), y]) circle(d = 1.4);
}

// ---------- printed parts ----------

module tree_front() {
  difference() {
    union() {
      difference() {
        union() {
          bevelled(seam);
          linear_extrude(seam + 1.6) outline(1); // tongue that slides into the back shell
        }
        translate([0, 0, front_t]) linear_extrude(depth) outline();
      }
      at_display_holes() {
        translate([0, 0, front_t - e]) cylinder(d = 5.4, h = pcb_front - front_t + e);
        cylinder(d = pin_d, h = pcb_back + 0.8);
        translate([0, 0, pcb_back + 0.8 - e]) cylinder(d1 = pin_d, d2 = pin_d - 1, h = 0.6);
      }
      at_screws() translate([0, 0, front_t - e]) cylinder(d = 9, h = seam - front_t + e);
      // pads that hold the USB ports down, just under the screen board
      for (s = [-1, 1])
        block(around(board_x + s * usb_pitch / 2, 3.5), [disp_h + 1.4, board_y - 1], [front_t - e, usb_front - 0.2]);
    }
    at_screws() translate([0, 0, screw_tip - 0.4]) cylinder(d = screw_pilot, h = depth);
    window();
    touch_pockets();
    decoration();
  }
}

module tree_back(clip = true) {
  difference() {
    union() {
      difference() {
        translate([0, 0, depth]) mirror([0, 0, 1]) bevelled(depth - seam);
        translate([0, 0, -1]) linear_extrude(floor_in + 1) outline();
      }
      // columns that hold the screen against the front, stiffened by a cross
      at_display_holes() {
        translate([0, 0, pcb_back + 0.1]) cylinder(d = 7, h = floor_in - pcb_back);
        block([-7, 7], [-1.2, 1.2], [pcb_back + 6, floor_in + 1]);
        block([-1.2, 1.2], [-7, 7], [pcb_back + 6, floor_in + 1]);
      }
      at_screws() translate([0, 0, seam]) cylinder(d = 10, h = floor_in + 1 - seam);
      upright() esp_cradle(clip);
      // stops under the corners of the board: they hold it when the cable is pulled
      for (s = [-1, 1])
        block(around(board_x + s * 13.6, 1.5), [board_y + 0.3, board_y + 3.8], [esp_top + 0.2, floor_in + 1]);
    }
    difference() { // groove for the tongue
      translate([0, 0, seam - 1]) linear_extrude(1 + 1.9) outline(1.2);
      translate([0, 0, seam - 2]) linear_extrude(4) outline();
    }
    at_display_holes() translate([0, 0, pcb_back - 1]) cylinder(d = pin_d + 0.6, h = 4);
    at_screws() {
      cylinder(d = 3.4, h = depth);
      translate([0, 0, screw_head - 1.6]) cylinder(d1 = 3.4, d2 = 6.4, h = 1.6);
      translate([0, 0, screw_head - e]) cylinder(d = 6.4, h = depth);
    }
    vents();
    translate([board_x, cable_y, floor_in - 1]) linear_extrude(wall + 2) offset(3) offset(-3) square(cable_hole, center = true);
  }
}

// The ground. The foot of the tree slides into it, without glue.
module tree_base() {
  bottom = foot_y + wall;
  difference() {
    translate([board_x, bottom + base_h - socket, depth / 2]) rotate([90, 0, 0])
      for (i = [0 : 9]) linear_extrude(4 + (base_h - 4) * (i + 1) / 10)
        scale([1, base_d / base_w]) circle(d = base_w - 2.2 * i * i / 4, $fn = 120);
    block(around(board_x, foot_w / 2 + wall + socket_gap), [0, bottom + 0.02], [-socket_gap, depth + socket_gap]);
  }
}

// ---------- output ----------

// The printed parts read back from stl/, in their place: much faster for the
// pictures and the checks. Run make after a change.
module front_part() import("stl/front.stl", convexity = 20);
module back_part() rotate([180, 0, 0]) translate([0, 0, -depth]) import("stl/back.stl", convexity = 20);
module base_part() translate([0, foot_y + wall + base_h - socket, 0]) rotate([90, 0, 0]) import("stl/base.stl", convexity = 20);

module board() upright() esp32();

// In the COM port, on the right when seen from the front
module cable() color("DimGray") {
  x = board_x + usb_pitch / 2;
  bend = [board_x + 3, cable_y, floor_in - 4];
  block(around(x, 5.8), [board_y + usb_stickout + 0.1, board_y + 25], around(usb_z, 3.5));
  for (p = [[[x, board_y + 24, usb_z], [x, 131, usb_z + 3]], [[x, 131, usb_z + 3], bend], [bend, [bend[0], bend[1] + 1, depth + 25]]])
    hull() for (q = p) translate(q) sphere(d = 4, $fn = 16);
}

module tree_screws() color("DarkGray") at_screws() {
  translate([0, 0, screw_tip]) cylinder(d = 3, h = screw_l - 1.6);
  translate([0, 0, screw_head - 1.6]) cylinder(d1 = 3, d2 = 6, h = 1.6);
}

// Colours for the pictures only: paint, or a printer with several colours
module coloured() {
  color("#6f9a55") render(convexity = 20) intersection() { children(); block([-60, 160], [-60, 122], [-50, 90]); }
  color("#8a6243") render(convexity = 20) intersection() { children(); block([-60, 160], [122, 200], [-50, 90]); }
}

module painted() translate([0, 0, 0.05]) {
  color("#48703a") linear_extrude(engraving) intersection() { decoration_2d(); translate([-60, -60]) square([220, 182]); }
  color("#5d3f28") linear_extrude(engraving) intersection() { decoration_2d(); translate([-60, 122]) square([220, 80]); }
  color("#c8302a") translate([0, 0, -0.1]) for (i = [0 : 3])
    translate([disp_w / 2 + (i - 1.5) * touch_pitch, apple_y[i], 0]) cylinder(d = 11, h = 0.3);
}

if (tree_part == "front") tree_front();
else if (tree_part == "back") translate([0, 0, depth]) rotate([180, 0, 0]) tree_back();
else if (tree_part == "base") rotate([-90, 0, 0]) translate([0, -foot_y - wall - base_h + socket, 0]) tree_base();
else if (tree_part == "collision") intersection() {
  union() { front_part(); back_part(); base_part(); }
  union() { translate([0, 0, 0.02]) display(); translate([0, 0, -0.02]) board(); cable(); touch_modules(); }
}
else if (tree_part == "electronics") { // between them
  intersection() { display(); union() { board(); cable(); touch_modules(); } }
  intersection() { touch_modules(); union() { board(); cable(); } }
}
else if (tree_part == "insertion") intersection() {
  tree_back(clip = false); // the clip bends during this movement
  for (up = [0.02 : 3 : 25]) translate([0, 0, -up]) board();
}
else if (tree_part == "overlap") {
  intersection() { translate([0, 0, -0.02]) front_part(); back_part(); }
  intersection() { base_part(); union() { front_part(); back_part(); } }
}
else if (tree_part == "inside") stand_up() { coloured() back_part(); board(); cable(); }
else {
  g = tree_part == "exploded" ? 1 : 0;
  stand_up() {
    translate([0, 0, -70 * g]) { coloured() front_part(); painted(); touch_modules(); }
    translate([0, 0, -30 * g]) display();
    translate([0, 0, 15 * g]) board();
    translate([0, 0, 60 * g]) coloured() back_part();
    translate([0, 0, 95 * g]) if (g > 0) tree_screws();
    translate([0, 35 * g, 0]) color("#7d8f4e") base_part();
    if (g == 0) cable();
  }
}
