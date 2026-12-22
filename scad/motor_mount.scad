// ============================================================
// motor_mount.scad — omega drive bracket for the S8 gantry
//
// One printed part carrying the NEMA17 (shaft DOWN, body above
// the belt line in the pocket), the two omega idler posts, and
// the mounting ears that bolt to the wall's upper hole row
// (y = +8, z = -30/0/+30) with #10-24 from the kit on hand. The
// wall holes are M6 clearance, so #10 passes with washers.
//
// Load path: pulley -> platform -> mounting flange -> side
// plate -> wheels. All drive force stays in the plate plane.
//
// Hardware per bracket:
//   1x NEMA17 (42HD4027-02), 20T GT2 pulley (6 mm belt), 4x M3x8
//     (motor screws stay metric; reuse the printer's)
//   2x bearing idlers, 6 mm belt (bore and height are GUESSES)
//   2x idler post bolts sized to the idler bore: #10-24 x 1" + nut
//      + washer for a 5 mm bore (3 mm bore would need M3: not on hand)
//   3x #10-24 x 3/4" + nut + 2 washers (ears to the wall)
//
// Heights: the pulley's toothed band and both idlers are centered
// on belt_h, so all three follow the belt plane.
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
ear_t   = 8;            // mounting flange thickness
ear_hz  = 38;           // flange half-extent along the beam
ear_y0  = 12;         // flange bottom, 0.5 mm above the deck end walls (-3)
ear_y1  = plat_y0 + plat_t;
ear_x1  = plate_x - 0.05;   // outer face, biased off the plate

// Pulley: toothed band centered on the belt, hub up toward the motor.
pulley_bot = belt_h - pulley_band/2 - 1;     // 1 mm lower flange
pulley_top = pulley_bot + pulley_len;
// Idlers: centered on the belt, hung from the platform on their post bolts.
idler_bot  = belt_h - idler_h/2;
idler_top  = belt_h + idler_h/2;
// Post bolt sized to the idler bore. A spacer boss under the platform
// touches only the bearing's inner race, not the spinning flange.
idler_post_d = idler_bore >= no10_d ? no10_d : 3;   // #10, or M3 (a purchase)
idler_post_hole = bolt_hole(idler_post_d);
idler_boss_d = idler_bore + 3;
ear_hole   = bolt_hole(no10_d);
// The ear sits in the 4 mm gap between the wheel rims' back faces and the
// wall, so it is cut clear of each rim. rim_d is nominal (vendor 50 mm).
rim_clear  = rim_d/2 + 1.5;
ear_web    = sqrt(pow(wheelbase/2 - up_row_z[2], 2) + pow(axle_y - up_row_y, 2))
             - rim_clear - ear_hole/2;
echo(str("Ear: material between the outer bolt holes and the rim cut: ", ear_web, " mm"));
assert(ear_web > 2, "Outer ear holes break into the wheel clearance cut");
motor_face = plat_y0 + plat_t;

assert(pulley_top <= motor_face - 1, "Pulley hub hits the motor face");
assert(motor_face - nema_shaft <= pulley_top - pulley_hub_len,
       "Motor shaft too short to reach the pulley's set screws");
assert(idler_top < plat_y0, "Idler top above the platform underside");
assert(idler_bore >= idler_post_d, "Idler post bolt doesn't fit the idler bore");
echo(str("Pulley ", pulley_bot, "-", pulley_top, " mm; idlers ", idler_bot, "-",
         idler_top, " mm; belt ", belt_h - belt_w/2, "-", belt_h + belt_w/2, " mm"));
echo(str("Idler post grip: ", motor_face - idler_bot, " + nut ", no10_nut_h,
         " + washer 1 = ", motor_face - idler_bot + no10_nut_h + 1, " mm of 25.4 (1 in)"));

module motor_bracket() {
    difference() {
        union() {
            // platform reaching from the pocket to the plate
            translate([plat_x0, plat_y0, -plat_hz])
                cube([ear_x1 - plat_x0, plat_t, 2*plat_hz]);
            // mounting flange against the side plate
            translate([ear_x1 - ear_t, ear_y0, -ear_hz])
                cube([ear_t, ear_y1 - ear_y0, 2*ear_hz]);
            // idler spacer bosses, platform underside down to the idler top
            for (s = [-1, 1])
                translate([idler_x, idler_top, s*idler_spacing/2])
                    rotate([-90, 0, 0])
                        cylinder(d = idler_boss_d, h = plat_y0 - idler_top + 0.5);
        }
        // clearance for the wheel rims, both wheels on this side
        for (dz = [-wheelbase/2, wheelbase/2])
            translate([ear_x1 - ear_t - 1, axle_y, dz])
                rotate([0, 90, 0]) cylinder(r = rim_clear, h = ear_t + 2);
        // NEMA17 pilot (pulley top may rise into it)
        translate([pulley_x, plat_y0 - 1, 0])
            rotate([-90, 0, 0])
                cylinder(d = nema_pilot, h = plat_t + 2);
        // NEMA17 bolt square, M3
        for (i = [-1, 1], j = [-1, 1])
            translate([pulley_x + i*nema_holes/2, plat_y0 - 1, j*nema_holes/2])
                rotate([-90, 0, 0])
                    { cylinder(d = 3.2, h = plat_t + 2); cylinder(d = 6.4, h = 3); }
        // idler post bolts through platform and boss
        for (s = [-1, 1])
            translate([idler_x, idler_top - 1, s*idler_spacing/2])
                rotate([-90, 0, 0])
                    cylinder(d = idler_post_hole, h = motor_face - idler_top + 2);
        // wall bolts, #10, matching the upper hole row
        for (z = up_row_z)
            translate([ear_x1 - ear_t - 1, up_row_y, z])
                rotate([0, 90, 0])
                    { cylinder(d = ear_hole, h = ear_t + 2);
                      cylinder(d = (no10_nut_af + 0.4)/cos(30), h = 1 + 4, $fn = 6); }
    }
}

// ---- Ghost hardware for assembly checks ---------------------
module drive_hardware() {
    // motor body, shaft down
    color("DimGray")
        translate([pulley_x - nema_body/2, motor_face, -nema_body/2])
            cube([nema_body, nema_len, nema_body]);
    // shaft
    color("Silver")
        translate([pulley_x, motor_face - nema_shaft, 0])
            rotate([-90, 0, 0]) cylinder(d = 5, h = nema_shaft);
    // pulley: flanges around the toothed band, hub above
    color("Orange")
        translate([pulley_x, pulley_bot, 0])
            rotate([-90, 0, 0]) {
                cylinder(d = pulley_flange_d, h = pulley_band + 2);
                cylinder(d = 13, h = pulley_len);
            }
    // idlers
    color("Orange")
        for (s = [-1, 1])
            translate([idler_x, idler_bot, s*idler_spacing/2])
                rotate([-90, 0, 0]) {
                    cylinder(d = idler_barrel_d, h = idler_h);
                    cylinder(d = idler_flange_d, h = 1);
                    translate([0, 0, idler_h - 1]) cylinder(d = idler_flange_d, h = 1);
                }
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
