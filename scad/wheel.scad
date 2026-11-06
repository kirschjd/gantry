// ============================================================
// wheel.scad — candidate trolley wheel (vendor dims, unverified)
//
// Local frame: axis along Z, small tread face at Z=0, rim and
// stud toward +Z (the plate side).
//
// wheel_on_beam(side, z) places a wheel in beam coordinates
// (s8_beam.scad convention): axis along X at the derived axle
// height, small end inboard, stud pointing outboard.
//   side = +1 for the +X pocket side, -1 for -X
// ============================================================

include <gantry_params.scad>

$fa = 4; $fs = 0.4;

module wheel() {
    color("Silver") rotate_extrude() polygon([
        [0, 0],
        [tread_d_sml/2, 0],                    // small tread face
        [tread_d_big/2, tread_len],            // tapered tread
        [rim_d/2, tread_len],                  // rim front face
        [rim_d/2, tread_len + rim_w],          // rim OD
        [hub_boss_r, tread_len + rim_w],               // back face to boss
        [hub_boss_r, tread_len + rim_w + hub_boss_w],  // hub boss
        [0, tread_len + rim_w + hub_boss_w]
    ]);
    color("DimGray")
        translate([0, 0, tread_len + rim_w + hub_boss_w])
            cylinder(d = stud_d, h = stud_len);
}

module wheel_on_beam(side = 1, z = 0) {
    translate([0, axle_y, z])
        mirror([side > 0 ? 0 : 1, 0, 0])
            translate([x_inner, 0, 0])
                rotate([0, 90, 0])
                    wheel();
}

// ---- Demo when opened directly ------------------------------
use <s8_beam.scad>
demo_wheel = true;
if (demo_wheel) {
    s8_beam(length = 200);
    wheel_on_beam( 1, 100);
    wheel_on_beam(-1, 100);
}
