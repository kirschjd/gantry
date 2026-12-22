// ============================================================
// as_built_views.scad: the carriage as it hangs on the beam today
//
// For review renders only, never for printing. Printed parts use
// their real geometry. The nuts, washers and screws are simple
// shapes placed where the 2026-11-12 photos show them; see the
// as_built entries in params/assembly.json. The far wall is assumed
// to match the wall the photos show.
//
// This file includes petg_carriage.scad rather than using it, so
// the as-built -D flags reach the printed parts. Render it with
// tools/render_views.sh.
// ============================================================

include <petg_carriage.scad>
part = "none";          // turn off petg_carriage's own output

view_beam_len = 400;

// Display sizes, read from the photos. Nothing is designed from these.
washer_od    = 24;      // ordinary M12 washer
lock_od      = 21;      // split lock washer
lock_t       = 3;
nut_af       = 18;      // M12 nut
screw_head_d = 8.4;     // deck screws, scaled from photos 15 and 19
screw_head_h = 2.5;

// Screws are in the two end holes of the lower row only.
screw_z = [low_row_z[0], low_row_z[len(low_row_z) - 1]];

module stud_stack() {
    color("DimGray") cylinder(d = washer_od, h = m12_washer_t);
    color("Black") translate([0, 0, m12_washer_t]) cylinder(d = lock_od, h = lock_t);
    color("Gray") translate([0, 0, m12_washer_t + lock_t])
        cylinder(d = nut_af / cos(30), h = m12_nut_h, $fn = 6);
}

// Outward along X from a wall's outer face
module on_wall(side, y, z) {
    translate([side * (plate_x + petg_plate_t), y, z]) rotate([0, side * 90, 0]) children();
}

module as_built() {
    color("SeaGreen") s8_beam(length = view_beam_len);
    translate([0, 0, view_beam_len/2]) {
        for (s = [1, -1]) {
            for (dz = [-wheelbase/2, wheelbase/2]) {
                color("DimGray") wheel_on_beam(s, dz);
                on_wall(s, axle_y, dz) stud_stack();
            }
            color("LightSteelBlue") petg_side_plate_beam(s);
            color("White") for (z = screw_z)
                on_wall(s, low_row_y, z)
                    scale([1, 1, 2 * screw_head_h / screw_head_d])
                        difference() {
                            sphere(d = screw_head_d);
                            translate([0, 0, -screw_head_d]) cube(2 * screw_head_d, center = true);
                        }
        }
        color("LightSlateGray") carriage_deck();
    }
}

beam_horizontal() as_built();
