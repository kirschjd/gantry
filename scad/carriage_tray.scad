// ============================================================
// carriage_tray.scad — M18 battery and electronics box under the deck
//
// A hanger box: a top plate bolted under the existing deck at its
// hang-point grid (M6 holes at x = +/-40, z = +/-60), side walls, a
// floor, an open -Z end, and the e-stop in the +Z end wall. The
// built carriage is unchanged. No posts, so the M18 pack fits.
//
// Mounting: 4x 8-32 x 1/2" pan head up through the top plate (heads
// in counterbores, flush) and the deck slab, nut on the deck top.
// Drive them through the access holes in the floor before the pack
// and boards go in. The deck holes are M6 clearance, so use washers.
//
// Contents (docs/SYSTEM_DESIGN.md, decided 2026-11-13):
//   -Z bay: Milwaukee M18 RedLithium XC3.0 (John's packs, 114 x 79 x
//           71 mm) on a bought dock adapter with leads. The pack slides
//           on toward +Z; its latch faces the open -Z end. XC5.0 packs
//           are 5 mm taller and don't fit; HD packs don't either.
//   +Z bay: low-voltage disconnect, 3 A fuse, ESP32, TMC2209 on a
//           carrier, LM2596 buck, terminal block, voltage divider,
//           22 mm e-stop.
//           Windows in both side walls for wiring access.
//
// Coordinates follow s8_beam.scad: X across (web at 0), Y up (flange
// bottom at 0), Z along the beam. The plate top meets the deck bottom.
//
// Print on its side (a side wall on the bed): about 240 x 121 mm
// footprint, 120 mm tall, so no large bridges. PETG, 4 walls, 25%.
// ============================================================

include <gantry_params.scad>

$fa = 4; $fs = 0.4;

tray_w     = 120;     // across the beam (deck is 125.6 wide)
tray_l     = 240;     // along the beam; reaches past the deck ends (+/-72)
tray_in_h  = 101;     // floor top to plate underside: XC3.0 on its dock is ~96
tray_plate = 6;       // top plate under the deck
tray_floor = 3;
tray_side  = 3;       // wall thickness
bolt_x     = max(hang_x);   // deck hang grid (params): outer columns, x = +/-40
bolt_z     = 60;            // deck hang row used, z = +/-60
assert(len([for (z = hang_z) if (z == bolt_z) z]) == 1, "bolt_z is not on the deck's hang grid");
head_cb_d  = 9.5;     // 8-32 pan head counterbore, so heads sit flush
head_cb_h  = 3.5;
access_d   = 12;      // floor holes under each bolt, for the screwdriver
win_z0     = 12;      // side-wall windows over the electronics bay
win_z1     = 108;
win_lip_bot = 15;
win_lip_top = 12;
estop_d    = 22.5;    // 22 mm panel cutout
slot_w     = 3.5;     // strap slots
slot_l     = 22;
// Envelopes, for layout and the fence (GUESS until the dock is bought)
pack_l = 114; pack_w = 79; pack_h = 71;   // M18 XC3.0, Milwaukee listing 4.5 x 3.1 x 2.8 in
dock_l = 80;  dock_w = 70; dock_h = 25;   // third-party dock, one listing
dock_z0 = -100;                            // dock's -Z edge
fence_h = 4;

tray_top = plate_bot;                                       // deck underside
tray_bot = tray_top - tray_plate - tray_in_h - tray_floor;  // underside of the floor
floor_top = tray_bot + tray_floor;

echo(str("Tray bottom ", -tray_bot, " mm below the flange; ",
         1830 + tray_bot, " mm above the floor (B2 = 1830)"));
assert(dock_h + pack_h + 2 <= tray_in_h, "M18 pack on its dock doesn't fit under the plate");
assert(pack_w + 4 <= tray_w - 2*tray_side, "M18 pack too wide for the bay");

module tray() {
    difference() {
        union() {
            // top plate
            translate([-tray_w/2, tray_top - tray_plate, -tray_l/2])
                cube([tray_w, tray_plate, tray_l]);
            // floor
            translate([-tray_w/2, tray_bot, -tray_l/2])
                cube([tray_w, tray_floor, tray_l]);
            // side walls
            for (s = [-1, 1])
                translate([s > 0 ? tray_w/2 - tray_side : -tray_w/2, tray_bot, -tray_l/2])
                    cube([tray_side, tray_top - tray_bot, tray_l]);
            // +Z end wall, carries the e-stop; -Z end stays open for the pack
            translate([-tray_w/2, tray_bot, tray_l/2 - tray_side])
                cube([tray_w, tray_top - tray_bot, tray_side]);
            // dock fence, open toward -Z where the leads and pack come in
            translate([0, floor_top, dock_z0 + dock_l/2])
                difference() {
                    translate([-dock_w/2 - 3, 0, -dock_l/2]) cube([dock_w + 6, fence_h, dock_l + 3]);
                    translate([-dock_w/2 - 1, -1, -dock_l/2 - 1]) cube([dock_w + 2, fence_h + 2, dock_l + 2]);
                }
        }
        // hang bolts: through hole, flush-head counterbore, floor access hole
        for (sx = [-1, 1], sz = [-1, 1])
            translate([sx*bolt_x, 0, sz*bolt_z]) {
                translate([0, tray_top - tray_plate - 1, 0]) rotate([-90, 0, 0])
                    cylinder(d = bolt_hole(no8_d), h = tray_plate + 2);
                translate([0, tray_top - tray_plate - 1, 0]) rotate([-90, 0, 0])
                    cylinder(d = head_cb_d, h = head_cb_h + 1);
                translate([0, tray_bot - 1, 0]) rotate([-90, 0, 0])
                    cylinder(d = access_d, h = tray_floor + 2);
            }
        // side-wall windows over the electronics bay
        for (s = [-1, 1])
            translate([s*tray_w/2 - (s > 0 ? tray_side + 1 : 1), floor_top + win_lip_bot, win_z0])
                cube([tray_side + 2, tray_in_h - win_lip_bot - win_lip_top, win_z1 - win_z0]);
        // e-stop cutout in the +Z wall
        translate([0, floor_top + tray_in_h/2, tray_l/2 - tray_side - 1])
            cylinder(d = estop_d, h = tray_side + 2);
        // strap slots for the ESP32 and driver
        for (p = strap_slots())
            translate([p[0] - slot_l/2, tray_bot - 1, p[1] - slot_w/2])
                cube([slot_l, tray_floor + 2, slot_w]);
    }
}

// Slot centers [x, z], each slot runs along X. The buck, fuse, terminal
// block and divider board use double-sided foam tape.
function strap_slots() = [
    [-41, 3], [-41, 52],     // ESP32
    [30, 3], [30, 48]        // driver
];

// ---- Content envelopes (ghosts, for layout review) -------------
module tray_contents() {
    module env(c, p, s, h = 0) color(c, 0.85) translate([p[0], floor_top + h, p[1]]) cube(s);
    env("DimGray",  [-dock_w/2, dock_z0], [dock_w, dock_h, dock_l]);           // dock adapter
    env("Firebrick", [-pack_w/2, -tray_l/2 - 2], [pack_w, pack_h, pack_l], dock_h); // M18 pack
    env("RoyalBlue",  [-55, 5],  [28, 12, 45], 4);    // ESP32 DevKitC on standoffs
    env("MediumPurple", [12, 5], [36, 18, 40], 4);    // TMC2209 + carrier + heat sink
    env("Goldenrod",  [-57, 67], [21, 14, 43], 3);    // LM2596 buck
    env("Orange",     [20, 70],  [28, 12, 12]);       // 3 A blade fuse holder
    env("SlateGray",  [20, 88],  [26, 14, 16]);       // terminal block
    env("SeaGreen",   [-22, 10], [15, 6, 20], 3);     // voltage divider board
    env("Teal",       [-20, 34], [30, 15, 48], 3);    // low-voltage disconnect (GUESS size)
    // e-stop: contact block inside, mushroom head outside the +Z wall
    color("Red")
        translate([0, floor_top + tray_in_h/2, tray_l/2]) {
            cylinder(d = 40, h = 12);
            translate([0, 0, -tray_side - 32]) cylinder(d = 28, h = 32);
        }
}

module tray_print() {
    // on its side: the -X wall on the bed
    translate([0, 0, tray_w/2]) rotate([0, 90, 0]) tray();
}

demo_tray = true;
if (demo_tray) {
    color("Khaki") tray();
    tray_contents();
}
