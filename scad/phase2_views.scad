// ============================================================
// phase2_views.scad — Phase 2 mockups: the carriage with the
// omega drive, each printable part on its own, and the
// clash probes used by tools/check_clashes.py.
//
//   openscad -D 'view="assembly"' -o x.png phase2_views.scad
//
// The beam is shortened to 700 mm. The anchors really sit about
// 2850 mm apart, at the ends of the usable travel.
// ============================================================

include <gantry_params.scad>
use <s8_beam.scad>
use <wheel.scad>
use <petg_carriage.scad>
use <motor_mount.scad>
use <belt_anchor.scad>
use <chain_parts.scad>

$fa = 4; $fs = 0.4;

view = "assembly";   // assembly | anchor | mount | mount_hw | channel_test | trough | chainbr | endcap | chain_hw | clash_*
show_len = 700;      // shortened beam for the mockup

// Belt path in the belt plane (X across, Z along), extruded belt_w in Y.
// Straight runs at belt_x, around the idlers' outer side and the far side
// of the pulley. Visual only: the checks compute the real lengths.
module omega_belt(len = show_len, at = 0) {
    r = pulley_pitch_d/2 + belt_thick/2;
    t = belt_thick;
    module seg(a, b) hull() { translate(a) circle(d = t, $fn = 8); translate(b) circle(d = t, $fn = 8); }
    color("Red", 0.85)
        translate([0, belt_h - belt_w/2, 0])
            rotate([-90, 0, 0]) mirror([0, 1, 0])
                linear_extrude(height = belt_w) {
                    seg([belt_x, -at], [belt_x, -idler_spacing/2]);
                    seg([belt_x, idler_spacing/2], [belt_x, len - at]);
                    for (s = [-1, 1])
                        seg([belt_x, s*idler_spacing/2],
                            [pulley_x + r*cos(115), s*r*sin(115)]);
                    for (a = [-115 : 5 : 110])
                        seg([pulley_x + r*cos(a), r*sin(a)],
                            [pulley_x + r*cos(a + 5), r*sin(a + 5)]);
                }
}

module carriage_built() {
    for (s = [1, -1], dz = [-wheelbase/2, wheelbase/2]) wheel_on_beam(s, dz);
    for (s = [1, -1]) petg_side_plate_beam(s);
    color("Coral") carriage_deck();
}

module carriage_phase2() {
    carriage_built();
    color("SteelBlue") motor_bracket();
    drive_hardware_no_belt();
    color("MediumSeaGreen") chain_bracket();
}

// drive_hardware() also draws a straight belt; this view draws the omega.
module drive_hardware_no_belt() {
    difference() { drive_hardware(); translate([belt_x - 1, belt_h - belt_w/2 - 0.1, -500]) cube([2, belt_w + 0.2, 1000]); }
}

// Part views: beam Y (up) becomes world Z.
module zup() rotate([90, 0, 0]) children();

module s8_beam_short() translate([0, 0, -120]) s8_beam(length = 240);

module beam_h() { multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0]]) children(); }

if (view == "assembly") {
    beam_h() {
        s8_beam(length = show_len);
        translate([0, 0, show_len/2]) carriage_phase2();
        color("DarkOrange") translate([0, 0, 10]) belt_anchor();
        color("DarkOrange") translate([0, 0, show_len - 10]) mirror([0, 0, 1]) belt_anchor();
        translate([0, 0, show_len/2]) omega_belt(len = show_len - 2*10 - 28, at = show_len/2 - 10 - 28);
        // chain side: channel on magnet brackets, end cap at the pole end, chain to the carriage
        channel_ghost(show_len - 30, 30);
        for (z = [110, show_len/2, show_len - 80]) translate([0, 0, z]) color("Goldenrod") trough_bracket();
        translate([0, 0, 30]) color("Tan") chain_end_cap();
        chain_ghost(35, show_len/2 + 140, show_len/2);
    }
} else if (view == "anchor") {
    zup() belt_anchor();
} else if (view == "mount") {
    zup() motor_bracket();
} else if (view == "mount_hw") {
    zup() { color("SteelBlue") motor_bracket(); drive_hardware_no_belt(); omega_belt(len = 120, at = 60); }
} else if (view == "trough") {
    zup() trough_bracket();
} else if (view == "chainbr") {
    zup() chain_bracket();
} else if (view == "endcap") {
    zup() chain_end_cap();
} else if (view == "chain_hw") {
    zup() { s8_beam_short(); channel_ghost(240, -120); color("Goldenrod") trough_bracket();
            color("MediumSeaGreen") translate([0, 0, 0]) chain_bracket(); chain_ghost(-120, 90, 0); }
} else if (view == "channel_test") {
    belt_channel_test();
// ---- clash probes: each should be empty -----------------------
} else if (view == "clash_mount_wheels") {
    intersection() { motor_bracket(); carriage_built(); }
} else if (view == "clash_drive_carriage") {
    intersection() { drive_hardware_no_belt(); union() { carriage_built(); translate([0, 0, -200]) s8_beam(length = 400); } }
} else if (view == "clash_chainbr_carriage") {
    intersection() { chain_bracket(); union() { carriage_built(); translate([0, 0, -200]) s8_beam(length = 400); } }
} else if (view == "clash_trough_carriage") {
    // trough brackets, channel and both chain runs swept along the beam vs. every moving part
    intersection() {
        union() { trough_sweep(-250, 500); chain_runs_sweep(-250, 500); channel_ghost(500, -250); }
        union() { carriage_built(); motor_bracket(); drive_hardware_no_belt(); chain_bracket(); }
    }
} else if (view == "clash_trough_beam") {
    intersection() { trough_sweep(-100, 200); translate([0, 0, -200]) s8_beam(length = 400); }
} else if (view == "clash_mount_beam") {
    intersection() { motor_bracket(); translate([0, 0, -200]) s8_beam(length = 400); }
}
