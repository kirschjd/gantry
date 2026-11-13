// ============================================================
// carriage_tray.scad — battery and electronics tray under the deck
//
// Hangs from the existing deck's hang-point grid (M6 holes at
// x = +/-40, z = +/-60), so the built carriage is unchanged. Four
// posts reach up to the deck underside; an 8-32 x 1" pan head goes
// up through each post (head in a counterbore from below) and the
// deck slab, with a nut on the deck top. The deck holes are M6
// clearance, so 8-32 passes with washers.
//
// Sized from docs/SYSTEM_DESIGN.md. The contents are envelopes, not
// purchased parts yet:
//   battery   4S2P 18650 pack, lying flat (about 72 x 70 x 36)
//   ESP32 DevKitC, TMC2209 on a carrier, LM2596 buck, blade fuse,
//   terminal block, 22 mm mushroom e-stop in the end wall
// With a trailing cable instead of a battery, the battery bay is empty.
//
// Coordinates follow s8_beam.scad: X across (web at 0), Y up (flange
// bottom at 0), Z along the beam. The tray top meets the deck bottom.
//
// Print: floor on the bed, posts and walls up, no supports. PETG,
// 4 walls, 30% infill. Straps (hook-and-loop) through the floor slots.
// ============================================================

include <gantry_params.scad>

$fa = 4; $fs = 0.4;

tray_w     = 120;     // across the beam (deck is 125.6 wide)
tray_l     = 180;     // along the beam, same as the walls
tray_h     = 50;      // floor top to deck bottom
tray_floor = 3;
tray_side  = 3;       // wall thickness
tray_lip   = 15;      // side and -Z wall height above the floor
post_w     = 12;      // square posts at the hang points
post_x     = 40;      // matches deck hang_x extremes
post_z     = 60;      // matches deck hang_z
post_solid = 10;      // solid post below the deck; the rest is counterbore
cbore_d    = 9.5;     // 8-32 pan head is about 8 mm across
estop_d    = 22.5;    // 22 mm panel cutout
slot_w     = 3.5;     // strap slots
slot_l     = 22;

tray_top = plate_bot;                         // deck underside
tray_bot = tray_top - tray_h - tray_floor;    // underside of the floor

echo(str("Tray bottom ", -tray_bot, " mm below the flange; ",
         1830 + tray_bot, " mm above the floor (B2 = 1830)"));

module tray() {
    difference() {
        union() {
            // floor
            translate([-tray_w/2, tray_bot, -tray_l/2])
                cube([tray_w, tray_floor, tray_l]);
            // side lips (+/-X) and the -Z lip
            for (s = [-1, 1])
                translate([s > 0 ? tray_w/2 - tray_side : -tray_w/2, tray_bot, -tray_l/2])
                    cube([tray_side, tray_floor + tray_lip, tray_l]);
            translate([-tray_w/2, tray_bot, -tray_l/2])
                cube([tray_w, tray_floor + tray_lip, tray_side]);
            // +Z end wall, full height, carries the e-stop
            translate([-tray_w/2, tray_bot, tray_l/2 - tray_side])
                cube([tray_w, tray_floor + tray_h, tray_side]);
            // posts up to the deck
            for (sx = [-1, 1], sz = [-1, 1])
                translate([sx*post_x - post_w/2, tray_bot, sz*post_z - post_w/2])
                    cube([post_w, tray_floor + tray_h, post_w]);
        }
        // bolt holes and counterbores from below
        for (sx = [-1, 1], sz = [-1, 1])
            translate([sx*post_x, tray_bot - 1, sz*post_z])
                rotate([-90, 0, 0]) {
                    cylinder(d = bolt_hole(no8_d), h = tray_h + tray_floor + 2);
                    cylinder(d = cbore_d, h = tray_floor + tray_h - post_solid + 1);
                }
        // e-stop cutout in the +Z wall
        translate([0, tray_bot + tray_floor + tray_h/2 + 2, tray_l/2 - tray_side - 1])
            cylinder(d = estop_d, h = tray_side + 2);
        // strap slots: around the battery, and pairs for each board
        for (p = strap_slots())
            translate([p[0] - slot_l/2, tray_bot - 1, p[1] - slot_w/2])
                cube([slot_l, tray_floor + 2, slot_w]);
    }
}

// Slot centers [x, z], each slot runs along X. The middle board slot
// is shared by the ESP32 and driver straps. The buck, fuse and terminal
// block use double-sided foam tape.
function strap_slots() = [
    [-22, -42], [-22, 42],          // battery strap
    [25, -52], [25, 8.5], [25, 52]  // ESP32, driver
];

// ---- Content envelopes (ghosts, for layout review) -------------
module tray_contents() {
    y0 = tray_bot + tray_floor;
    module env(c, p, s) color(c, 0.8) translate([p[0], y0 + (len(p) > 2 ? p[2] : 0), p[1]]) cube(s);
    env("SeaGreen",   [-57, -36],  [70, 36, 72]);   // 4S2P battery, lying flat
    env("RoyalBlue",  [17, -50, 4], [28, 12, 55]);  // ESP32 DevKitC on standoffs
    env("MediumPurple", [17, 12, 4], [36, 18, 40]); // TMC2209 + carrier + heat sink
    env("Goldenrod",  [-21.5, -86, 3], [43, 14, 21]); // LM2596 buck module
    env("Firebrick",  [26, -86], [28, 12, 14]);     // blade fuse holder
    env("DimGray",    [-55, -86], [26, 14, 16]);    // terminal block
    // e-stop: contact block inside, mushroom head outside the +Z wall
    color("Firebrick")
        translate([0, tray_bot + tray_floor + tray_h/2 + 2, tray_l/2]) {
            cylinder(d = 40, h = 12);
            translate([0, 0, -tray_side - 32]) cylinder(d = 28, h = 32);
        }
}

module tray_print() {
    // floor on the bed
    translate([0, 0, -tray_bot]) rotate([90, 0, 0]) tray();
}

demo_tray = true;
if (demo_tray) {
    color("Khaki") tray();
    tray_contents();
}
