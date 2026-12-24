// Pictures of the documentation, made by draw.py. Nothing to print here.
// The printed parts are read from stl/, which gives cleaner pictures.
include <case.scad>

scene = "back";  // see below
object = "";     // for the cuts: front, back, display, esp32, touch, plugs

module front_part() color("#ddd6c4") import("stl/front.stl");
module back_part() color("LightSteelBlue") rotate([180, 0, 0]) translate([0, 0, -depth]) import("stl/back.stl");

if (scene == "front") stand_up() front_part();
if (scene == "back") stand_up() back_part();

// Assembly. The lying parts have their opening upwards.
if (scene == "step_touch") stand_up() { back_part(); translate([0, 22, 0]) touch_modules(); }
if (scene == "step_board") rotate([180, 0, 0]) { back_part(); touch_modules(); translate([0, 0, -45]) esp32(); }
if (scene == "step_screen") { front_part(); translate([0, 0, 30]) display(); }
if (scene == "step_close") stand_up() {
  front_part(); display();
  translate([0, 0, 45]) { back_part(); touch_modules(); esp32(); }
  translate([0, 0, 85]) screws();
}

module chosen() {
  if (object == "front") front();
  if (object == "back") back();
  if (object == "display") display();
  if (object == "esp32") esp32();
  if (object == "touch") touch_modules();
  if (object == "plugs") usb_plugs();
}
// Through a USB port, the clip and the antenna
cut_y = esp_y - 4.6;
if (scene == "cut_board") projection(cut = true) rotate([90, 0, 0]) translate([0, -cut_y, 0]) chosen();
// Through the centre of button 1
cut_x = disp_w / 2 - (touch_buttons - 1) / 2 * touch_pitch;
if (scene == "cut_touch") projection(cut = true) rotate([0, 90, 0]) translate([-cut_x, 0, 0]) chosen();

if (scene == "values") {
  echo(x0=x0); echo(x1=x1); echo(y0=y0); echo(y1=y1); echo(wall=wall); echo(depth=depth); echo(seam=seam);
  echo(front_t=front_t); echo(pcb_front=pcb_front); echo(pcb_back=pcb_back);
  echo(esp_top=esp_top); echo(esp_bottom=esp_bottom); echo(floor_in=floor_in); echo(usb_z=usb_z);
  echo(esp_x0=esp_x0); echo(esp_x1=esp_x1); echo(esp_y=esp_y); echo(antenna_l=antenna_l); echo(usb_pitch=usb_pitch);
  echo(usb_slot_w=usb_slot_w); echo(usb_slot_h=usb_slot_h); echo(pin_rows=pin_rows);
  echo(disp_w=disp_w); echo(disp_h=disp_h); echo(hole_inset=hole_inset); echo(screw_in=screw_in); echo(screw_head=screw_head);
  echo(active_x=active_x); echo(active_y=active_y); echo(active_w=active_w); echo(active_h=active_h); echo(window_margin=window_margin);
  echo(touch_buttons=touch_buttons); echo(touch_pitch=touch_pitch); echo(touch_pocket=touch_pocket);
  echo(touch_z=(seam + floor_in) / 2 + 1); echo(ttp_w=ttp_w); echo(ttp_l=ttp_l); echo(ttp_pad=ttp_pad);
}
