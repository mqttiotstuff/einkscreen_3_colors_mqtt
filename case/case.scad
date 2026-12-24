// Case for a 4.2" e-paper module, an ESP32-S3-DevKitC-1 and 4 touch buttons.
// OpenSCAD 2021.01. All dimensions are in mm.
//
//   part = "assembly"      everything in place (preview)
//   part = "exploded"      the same, pulled apart
//   part = "front"         front, ready to print, face down
//   part = "back"          back, ready to print
//   part = "stand"         table stand, ready to print
//   part = "button_test"   small sample to try the touch buttons before the real print
//   part = "section"       cut through the ESP32 board (preview)
//   part = "table"         on its stand (preview)
//   part = "clash" and "stand_clash" must be empty: parts that touch each other
//
// Axes, seen from the front: x to the right, y up, z towards the reader.
// x = 0, y = 0 is the bottom left corner of the inside, z = 0 the outside of the back.

part = "assembly";

/* [Wiring] */
// Room for the pins under the ESP32 board: 10 = wires soldered on the pins, 20 = jumper wires
pin_space = 10;

/* [Screen module: Waveshare 4.2inch e-Paper Module (B)] */
mod = [103, 78.5, 1.6];       // circuit board. Thickness: to measure
mod_hole = 3;                 // hole centres, from each edge
glass = [91, 77, 1.2];
glass_pos = [6, 1];           // bottom left corner of the glass on the board. From photos: to measure
active = [84.8, 63.6];
active_pos = [3.1, 10.3];     // on the glass. The wide edge is at the bottom, where the flat cable is
mod_parts = 3;                // height of the small parts on the back
plug = [7.7, 20, 6];          // white connector, right edge, on the back

/* [ESP32-S3-DevKitC-1] */
esp = [62.9, 25.5, 1.6];
esp_antenna = [6.3, 18, 3.1]; // sticks out of the board
esp_parts = 3.3;              // USB connectors
esp_rows = 22.86;             // distance between the two rows of pins
esp_y = 26;                   // middle of the board

/* [Case] */
wall = 3;
back_t = 2.4;
front_t = 3;
strip = 22;                   // to the right of the screen: buttons, plug and wires
gap = 0.5;                    // around the module
glass_gap = 0.6;              // between the glass and the front: never press on the glass
window_margin = 0.8;          // visible border around the picture
round_r = 4;
lip = [1.2, 4];               // rim of the front, inside the wall of the back
fit = 0.2;

/* [Touch buttons] */
pad_n = 4;
pad_d = 13;                   // copper disc
pad_pitch = 15.8;
pad_skin = 1.4;               // plastic between the copper and the outside

/* [Screws] */
m3_free = 3.4;
m3_tap = 2.6;                 // M3 screw straight into the plastic
m3_head = 6.4;
m25_tap = 2.1;                // M2.5 screw straight into the plastic
screw_col = 8.4;

$fn = 48;
e = 0.01;

// --- derived ---------------------------------------------------------------
in_w = gap + mod[0] + strip;
in_h = mod[1] + 2 * gap;
out_w = in_w + 2 * wall;
out_h = in_h + 2 * wall;

esp_z = back_t + pin_space;               // underside of the ESP32 board
mod_z = esp_z + esp[2] + esp_parts + 1.7 + mod_parts;  // back of the module board
face_in = mod_z + mod[2] + glass[2] + glass_gap;       // inside of the front
depth = face_in + front_t;
split = face_in;                          // where the front meets the back

mod_pos = [gap, gap];
esp_x = 0.4;
act = [mod_pos[0] + glass_pos[0] + active_pos[0], mod_pos[1] + glass_pos[1] + active_pos[1]];
pad_x = gap + mod[0] + strip / 2;
pad_y = [for (i = [0 : pad_n - 1]) in_h / 2 + ((pad_n - 1) / 2 - i) * pad_pitch];  // button 1 at the top
case_screws = [for (y = [screw_col / 2, in_h - screw_col / 2]) [in_w - screw_col / 2, y]];
mod_screws = [for (x = [mod_hole, mod[0] - mod_hole], y = [mod_hole, mod[1] - mod_hole]) [mod_pos[0] + x, mod_pos[1] + y]];
hook_y = [14, in_h - 14];
boss_h = 8;                               // front columns receiving the case screws
key_x = [in_w / 2 - 30, in_w / 2 + 30];
key_y = 60;

echo(outside = [out_w, out_h, depth]);
echo(window_px_of_buttons = [for (y = pad_y) round((act[1] + active[1] - y) / 0.212)]);

module rrect(w, h, r) { translate([r, r]) offset(r) square([w - 2 * r, h - 2 * r]); }
module outline(d = 0) { translate([-wall - d, -wall - d]) rrect(out_w + 2 * d, out_h + 2 * d, round_r + d); }
module inside(d = 0) { translate([-d, -d]) rrect(in_w + 2 * d, in_h + 2 * d, 1 + d); }

// --- front -----------------------------------------------------------------
module front() {
  difference() {
    union() {
      translate([0, 0, face_in]) hull() {
        linear_extrude(front_t - 1) outline();
        linear_extrude(front_t) outline(-1);
      }
      // rim
      translate([0, 0, face_in - lip[1]]) linear_extrude(lip[1] + e) difference() {
        inside(lip[0]);
        inside();
      }
      // hooks on the left: they enter the wall of the back
      for (y = hook_y) translate([-lip[0], y, face_in - 2.9]) hull() {
        translate([0, -6, 0]) cube([0.4, 12, 1.8]);
        translate([-0.7, -6, 0.6]) cube([e, 12, 0.6]);
      }
      // columns for the case screws
      for (p = case_screws) intersection() {
        translate([p[0], p[1], face_in - boss_h]) cylinder(d = screw_col, h = boss_h + e);
        translate([0, 0, face_in - boss_h]) linear_extrude(boss_h + 1) inside(-0.25);
      }
      // supports of the module
      for (p = mod_screws) translate([p[0], p[1], face_in - glass[2] - glass_gap]) cylinder(d = 5.2, h = glass[2] + glass_gap + e);
    }
    // window, opening outwards
    translate([act[0] - window_margin, act[1] - window_margin, 0]) {
      w = active[0] + 2 * window_margin;
      h = active[1] + 2 * window_margin;
      translate([0, 0, face_in - 1]) cube([w, h, front_t + 2]);
      hull() {
        translate([0, 0, face_in + 0.8]) cube([w, h, e]);
        translate([-2.3, -2.3, face_in + front_t + e]) cube([w + 4.6, h + 4.6, e]);
      }
    }
    for (p = case_screws) translate([p[0], p[1], face_in - boss_h - e]) cylinder(d = m3_tap, h = boss_h + 1.5);
    for (p = mod_screws) translate([p[0], p[1], face_in - 5]) cylinder(d = m25_tap, h = 5 + front_t - 0.9);
    for (i = [0 : pad_n - 1]) translate([pad_x, pad_y[i], 0]) button_cut(i);
  }
}

// Pocket for the copper inside, ring and dots outside
module button_cut(i) {
  translate([0, 0, face_in - 1]) cylinder(d = pad_d + 0.6, h = 1 + front_t - pad_skin);
  translate([0, 0, face_in + front_t - 0.4]) linear_extrude(1) {
    difference() { circle(d = 12); circle(d = 10.6); }
    for (k = [0 : i]) translate([(k - i / 2) * 2.2, 0]) circle(d = 1.3, $fn = 16);
  }
}

// --- back ------------------------------------------------------------------
module back() {
  difference() {
    union() {
      difference() {
        hull() {
          linear_extrude(1) outline(-1);
          translate([0, 0, 1]) linear_extrude(split - 1) outline();
        }
        translate([0, 0, back_t]) linear_extrude(depth) inside();
        // step receiving the rim of the front
        translate([0, 0, split - lip[1] - fit]) linear_extrude(depth) inside(lip[0] + fit);
      }
      for (p = case_screws) intersection() {
        // filled up to the corner of the case
        translate([p[0], p[1], 1]) hull() {
          cylinder(d = screw_col, h = face_in - boss_h - fit - 1);
          translate([0, p[1] < in_h / 2 ? -screw_col / 2 - 1 : 0, 0]) cube([screw_col / 2 + 1, screw_col / 2 + 1, face_in - boss_h - fit - 1]);
        }
        translate([0, 0, 1]) linear_extrude(depth) inside(1);
      }
      esp_holder();
      for (x = key_x) translate([x - 6.5, key_y - 7, back_t - e]) cube([13, 18, 4.6]);
    }
    for (p = case_screws) {
      translate([p[0], p[1], -1]) cylinder(d = m3_free, h = depth);
      // The head goes deep into the column: the same M3 x 10 screw fits every depth
      translate([p[0], p[1], -1]) cylinder(d = m3_head, h = face_in - boss_h - fit - 3 + 1);
    }
    for (y = hook_y) translate([-lip[0] - fit - 0.8, y - 6.4, face_in - 3.2]) cube([2, 12.8, 2.4]);
    // both USB ports, wide enough for the body of the plugs
    translate([-wall - 1, esp_y - 13.5, esp_z + esp[2] + 1.6 - 4]) cube([wall + 2, 27, 8]);
    for (x = key_x) translate([x, key_y, 0]) keyhole();
  }
}

// Wall screws: head 8.5 at most, body 4 at most
module keyhole() {
  translate([0, 0, -1]) cylinder(d = 9, h = back_t + 1 + 3.4);
  hull() for (y = [0, 6]) translate([0, y, -1]) cylinder(d = 4.4, h = back_t + 2);
  hull() for (y = [0, 6]) translate([0, y, back_t]) cylinder(d = 9, h = 3.4);
}

module esp_holder() {
  inner = esp_rows - 5;  // stays between the two rows of pins
  h = esp_z - back_t;
  // two supports under the board
  for (x = [esp_x + 0.5, esp_x + esp[0] - 5]) translate([x, esp_y - inner / 2, back_t - e]) cube([4.5, inner, h]);
  // guides on both sides, away from the pins
  for (s = [-1, 1], x = [esp_x + 1, esp_x + esp[0] - 9])
    translate([x, esp_y + s * (esp[1] / 2 + 0.25 + 1) - 1, back_t - e]) cube([5, 2, h + esp[2]]);
  // two flexible clips on the antenna side, on the free corners of the board
  for (s = [-1, 1]) translate([esp_x + esp[0] + 0.25, esp_y + s * (esp[1] / 2 - 1.6) - 1.5, back_t - e]) {
    cube([1.6, 3, h + esp[2] + 1.6]);
    translate([0, 0, h + esp[2] + 0.15]) hull() {
      translate([-0.8, 0, 0]) cube([1, 3, 0.4]);
      cube([1.6, 3, 1.5]);
    }
  }
}

// --- stand -----------------------------------------------------------------
stand_tilt = 15;
stand_w = 80;
module stand() {
  d = depth + 0.8;
  // Side profile, extruded along the width. The back of the case leans on the tall side.
  rotate([90, 0, 90]) linear_extrude(stand_w) difference() {
    hull() {
      translate([0, 0]) square([d + 34, 3]);
      translate([1, 0]) square([1, 11]);
      translate([d + 9, 0]) square([5, 34]);
    }
    translate([5, 4 + d * sin(stand_tilt)]) rotate(-stand_tilt) square([d, 100]);
    // lighter
    translate([d + 13, 3]) polygon([[4, 0], [18, 0], [4, 17]]);
  }
}

module on_stand() {
  translate([(stand_w - out_w) / 2, 5, 4 + (depth + 0.8) * sin(stand_tilt)]) rotate([-stand_tilt, 0, 0])
    translate([wall, depth + 0.4, wall]) rotate([90, 0, 0]) children();
}

// --- components, simplified ------------------------------------------------
module screen_module() {
  translate([mod_pos[0], mod_pos[1], mod_z]) {
    color("#1d4e9e") difference() {
      linear_extrude(mod[2]) rrect(mod[0], mod[1], 3);
      for (p = mod_screws) translate([p[0] - mod_pos[0], p[1] - mod_pos[1], -1]) cylinder(d = 2.9, h = 5);
    }
    color("#e8e8e2") translate([glass_pos[0], glass_pos[1], mod[2]]) cube(glass);
    color("#f7f7f2") translate([glass_pos[0] + active_pos[0], glass_pos[1] + active_pos[1], mod[2] + glass[2]]) cube([active[0], active[1], 0.05]);
    color("#444") translate([20, 12, -mod_parts]) cube([62, 34, mod_parts]);
    color("#efe6cf") translate([mod[0] - plug[0], (mod[1] - plug[1]) / 2, -plug[2]]) cube(plug);
    // plug of the cable and first bend of the wires
    color("#222") translate([mod[0], (mod[1] - 17) / 2, -5.5]) cube([9, 17, 5]);
  }
}

module esp_board() {
  translate([esp_x, esp_y - esp[1] / 2, esp_z]) {
    color("#222") cube(esp);
    color("#c8c8c8") {
      for (y = [6, 19.4]) translate([-0.3, y - 4.1, esp[2]]) cube([7.3, 8.2, 3.2]);
      translate([esp[0] - 19, 3.8, esp[2]]) cube([19 + esp_antenna[0] - 6, 18, 3.1]);
    }
    color("#3a3a3a") translate([esp[0], 3.8, esp[2]]) cube(esp_antenna);
    color("#d4af37") for (y = [esp[1] / 2 - esp_rows / 2, esp[1] / 2 + esp_rows / 2], i = [0 : 21])
      translate([8 + i * 2.54 - 0.32, y - 0.32, -8.5]) cube([0.64, 0.64, 9.5]);
  }
}

module copper() {
  color("#c77b3b") for (y = pad_y) translate([pad_x, y, face_in + front_t - pad_skin - 0.1]) cylinder(d = pad_d, h = 0.08);
}

module screw(d, l, head, hh) {
  cylinder(d = head, h = hh);
  translate([0, 0, hh]) cylinder(d = d, h = l);
}
module screws() {
  color("#999") {
    for (p = case_screws) translate([p[0], p[1], face_in - boss_h - fit - 3 - 3]) screw(2.5, 10, 5.7, 3);
    for (p = mod_screws) translate([p[0], p[1], mod_z - 2]) screw(2, 5, 4.7, 2);
  }
}

// Parts resting on each other are moved apart by 0.05 in the "clash" check
module moved_module() { translate([0, 0, -0.05]) screen_module(); }
module moved_esp() { translate([0, 0, 0.05]) esp_board(); }

// --- choice ----------------------------------------------------------------
module assembly(x = 0) {
  color("#d9d4c7") translate([0, 0, 2.2 * x]) front();
  translate([0, 0, 1.75 * x]) copper();
  translate([0, 0, 1.1 * x]) screen_module();
  translate([0, 0, 0.35 * x]) esp_board();
  color("#8d9aa5") back();
  if (x == 0) screws();
}

if (part == "assembly") assembly();
if (part == "exploded") assembly(26);
if (part == "front") translate([0, 0, depth]) rotate([0, 180, 0]) front();
if (part == "back") back();
if (part == "stand") rotate([0, -90, 0]) stand();
if (part == "button_test") translate([0, 0, depth]) rotate([0, 180, 0]) intersection() {
  front();
  translate([pad_x - 10, pad_y[1] - 9, face_in]) cube([20, 18, 10]);
}
if (part == "clash") {
  intersection() { front(); translate([0, 0, -0.05]) back(); }
  intersection() { union() { front(); back(); } moved_module(); }
  intersection() { union() { front(); back(); } moved_esp(); }
  intersection() { moved_module(); moved_esp(); }
  intersection() { union() { back(); moved_module(); moved_esp(); } translate([0, 0, -0.1]) screws(); }
}
if (part == "table") {
  on_stand() assembly();
  color("#8d9aa5") stand();
}
if (part == "stand_clash") intersection() {
  on_stand() { front(); back(); }
  stand();
}
if (part == "section") difference() {
  assembly();
  translate([-50, -50, -50]) cube([300, 50 + esp_y + 5, 200]);
}
