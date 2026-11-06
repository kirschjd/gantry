// ============================================================
// side_plate.scad — carriage side plate, 1/4" 6061 flat bar
//
// This part is meant to be CUT AND DRILLED FROM ALUMINUM, not
// printed. The drill_template() module renders a 1 mm thick
// 1:1 template — print it, tape it to the bar, center-punch
// through the marks.
//
// Plate plane is vertical, parallel to the beam. Local 2D frame
// for the outline: X along the beam (Z in beam coords),
// Y vertical, origin at plate center / flange-bottom height.
//
// Hole schedule:
//   2x  12.5 mm  axle studs, at derived axle height
//   5x   5.3 mm  lower accessory row (cross-members, arm plate)
//   3x   5.3 mm  upper accessory row (motor mount, guides, tray)
// ============================================================

include <gantry_params.scad>

plate_len   = 180;
corner_r    = 6;
axle_hole   = 12.5;
acc_hole    = 5.3;    // M5 clearance
// hole rows (low_row_y/z, up_row_y/z) come from gantry_params.scad

// ---- 2D outline and holes -----------------------------------
module plate_outline_2d() {
    hull() for (x = [-1, 1], y = [-1, 1])
        translate([x * (plate_len/2 - corner_r),
                   y * (bar_w/2 - corner_r)])
            circle(r = corner_r);
}

// hole positions in the local frame (plate vertical center is
// midway between plate_top and plate_bot)
mid_y = (plate_top + plate_bot) / 2;

module plate_holes_2d() {
    for (z = [-wheelbase/2, wheelbase/2])
        translate([z, axle_y - mid_y]) circle(d = axle_hole);
    for (z = low_row_z)
        translate([z, low_row_y - mid_y]) circle(d = acc_hole);
    for (z = up_row_z)
        translate([z, up_row_y - mid_y]) circle(d = acc_hole);
}

module plate_2d() {
    difference() {
        plate_outline_2d();
        plate_holes_2d();
    }
}

// ---- 3D plate ------------------------------------------------
module side_plate() {
    color("LightSteelBlue")
        linear_extrude(height = plate_t)
            plate_2d();
}

// Place a plate in beam coordinates on the given side.
// Mapping: local x -> beam Z, local y -> beam Y, extrusion -> beam X.
// (rotate([0,90,0]) mirrors local x into -Z; the plate is
// symmetric along the beam, so this is harmless.)
module side_plate_beam(side = 1) {
    x0 = side > 0 ? plate_x : -(plate_x + plate_t);
    color("LightSteelBlue")
        translate([x0, mid_y, 0])
            rotate([0, 90, 0])
                linear_extrude(height = plate_t)
                    plate_2d();
}

// ---- 1:1 printable drill template ----------------------------
module drill_template() {
    linear_extrude(height = 1)
        difference() {
            plate_outline_2d();
            // small pilot marks instead of full holes
            for (z = [-wheelbase/2, wheelbase/2])
                translate([z, axle_y - mid_y]) circle(d = 2);
            for (z = low_row_z)
                translate([z, low_row_y - mid_y]) circle(d = 2);
            for (z = up_row_z)
                translate([z, up_row_y - mid_y]) circle(d = 2);
        }
}

// ---- Demo: full rolling-carriage assembly --------------------
use <s8_beam.scad>
use <wheel.scad>

demo_plate = true;
if (demo_plate) {
    beam_len = 300;
    s8_beam(length = beam_len);
    %pocket_envelope(length = beam_len);
    for (s = [1, -1], dz = [-wheelbase/2, wheelbase/2])
        translate([0, 0, beam_len/2 + dz])
            wheel_on_beam(s, 0);
    for (s = [1, -1])
        translate([0, 0, beam_len/2])
            side_plate_beam(s);
}
