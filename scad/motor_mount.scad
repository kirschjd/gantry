// ============================================================
// motor_mount.scad — omega drive bracket for the S8 gantry
//
// One printed part carrying the NEMA17 (shaft DOWN, body above
// the belt line in the pocket), the two omega idler posts, and
// the mounting ears that bolt to the side plate's upper hole
// row (y = +8, z = -30/0/+30, M5).
//
// Load path: pulley -> platform -> mounting flange -> side
// plate -> wheels. All drive force stays in the plate plane.
//
// Hardware per bracket:
//   1x NEMA17, 20T GT2 pulley (9 mm), 4x M3x8
//   2x smooth flanged GT2 idlers (5 mm bore, 9 mm belt)
//   2x M5x35 + nylock (idler posts)
//   3x M5x12 + nut (to the side plate)
//
// Print: platform TOP face on the bed (part upside down);
// flange and idler bosses then build upward, no supports.
// PETG for spacing trials, PETG-CF or ASA for service.
//
// Assembly note: with the motor shaft-down, the pulley grub
// screws face down into the pocket — set pulley height on the
// shaft BEFORE bolting the motor to the platform.
// ============================================================

use <s8_beam.scad>
include <gantry_params.scad>

$fa = 4; $fs = 0.4;

plat_x0 = 9;            // platform inner edge (web side)
plat_y0 = 42;           // platform underside height
plat_t  = 6;
plat_hz = 34;           // platform half-extent along the beam
ear_t   = 4;            // mounting flange thickness
ear_hz  = 38;           // flange half-extent along the beam
ear_y0  = -4;           // flange bottom (just below flange-bottom plane)
ear_y1  = plat_y0 + plat_t;
ear_x1  = plate_x - 0.05;   // outer face, biased off the plate

module motor_bracket() {
    difference() {
        union() {
            // platform reaching from the pocket to the plate
            translate([plat_x0, plat_y0, -plat_hz])
                cube([ear_x1 - plat_x0, plat_t, 2*plat_hz]);
            // mounting flange against the side plate
            translate([ear_x1 - ear_t, ear_y0, -ear_hz])
                cube([ear_t, ear_y1 - ear_y0, 2*ear_hz]);
            // idler standoff bosses under the platform
            for (s = [-1, 1])
                translate([idler_x, plat_y0 + 0.5, s*idler_spacing/2])
                    rotate([90, 0, 0])
                        cylinder(d = 11, h = 2);
        }
        // NEMA17 pilot (pulley top may rise into it)
        translate([pulley_x, plat_y0 - 1, 0])
            rotate([-90, 0, 0])
                cylinder(d = nema_pilot, h = plat_t + 2);
        // NEMA17 bolt square, M3
        for (i = [-1, 1], j = [-1, 1])
            translate([pulley_x + i*nema_holes/2, plat_y0 - 1, j*nema_holes/2])
                rotate([-90, 0, 0])
                    cylinder(d = 3.2, h = plat_t + 2);
        // idler post bolts, M5, through platform and boss
        for (s = [-1, 1])
            translate([idler_x, plat_y0 - 3, s*idler_spacing/2])
                rotate([-90, 0, 0])
                    cylinder(d = 5.3, h = plat_t + 5);
        // side plate bolts, M5, matching the upper hole row
        for (z = up_row_z)
            translate([ear_x1 - ear_t - 1, 8, z])
                rotate([0, 90, 0])
                    cylinder(d = 5.3, h = ear_t + 2);
    }
}

// ---- Ghost hardware for assembly checks ---------------------
module drive_hardware() {
    // motor body, shaft down
    color("DimGray")
        translate([pulley_x - nema_body/2, plat_y0 + plat_t, -nema_body/2])
            cube([nema_body, nema_len, nema_body]);
    // pulley
    color("Orange")
        translate([pulley_x, 29, 0])
            rotate([-90, 0, 0])
                cylinder(d = idler_flange_d - 2, h = 14);
    // idlers
    color("Orange")
        for (s = [-1, 1])
            translate([idler_x, 29.5, s*idler_spacing/2])
                rotate([-90, 0, 0])
                    cylinder(d = idler_barrel_d, h = idler_h);
    // belt, straight runs only (omega section omitted)
    color("Red", 0.5)
        translate([belt_x - belt_thick/2, belt_h - belt_w/2, -200])
            cube([belt_thick, belt_w, 400]);
}

// ---- Print orientation ---------------------------------------
module motor_bracket_print() {
    rotate([90, 0, 0])           // platform top face to the bed
        translate([0, -(plat_y0 + plat_t), 0])
            motor_bracket();
}

// ---- Demo: full assembly --------------------------------------
use <wheel.scad>
use <side_plate.scad>

demo_mount = true;
if (demo_mount) {
    beam_len = 300;
    s8_beam(length = beam_len);
    %pocket_envelope(length = beam_len);
    for (s = [1, -1], dz = [-wheelbase/2, wheelbase/2])
        translate([0, 0, beam_len/2 + dz]) wheel_on_beam(s, 0);
    for (s = [1, -1])
        translate([0, 0, beam_len/2]) side_plate_beam(s);
    translate([0, 0, beam_len/2]) {
        color("SteelBlue") motor_bracket();
        drive_hardware();
    }
}
