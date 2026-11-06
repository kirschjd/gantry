// ============================================================
// petg_carriage.scad — all-PETG trial carriage for the S8 gantry
//
// Unpowered rolling carriage, fully printable:
//   2x petg_side_plate   — thick printed stand-in for the 1/4"
//                          aluminum plate; same hole schedule
//   1x carriage_deck     — ties the plates together below the
//                          beam; doubles as the hang-from platform
//
// The upper hole row (y = +8) is kept, so the motor_mount.scad
// bracket bolts on later without changing anything.
//
// Select what to render/export with `part`:
//   openscad -D 'part="plate"' -o petg_plate.stl petg_carriage.scad
//   openscad -D 'part="deck"'  -o petg_deck.stl  petg_carriage.scad
//   part = "assembly" (default) shows everything on the beam.
//
// Hardware (whole carriage):
//   4x wheels, 4x M12 nut + M12 fender washer (outside the plates)
//   10x M6x25 SHCS + 10x M6 nut (plates to deck, nuts captive)
//
// Print notes (PETG):
//   plate: flat on the bed, 5 walls, 40% gyroid. Holes print
//          vertical, so they come out round.
//   deck:  slab on the bed, walls up; drop the M6 nuts into the
//          slots from the top after printing. 4 walls, 30% infill.
//   PETG creeps under a clamped nut: snug the M12 nuts, don't
//   crank them, and re-check after a week.
// ============================================================

include <gantry_params.scad>
use <s8_beam.scad>
use <wheel.scad>

$fa = 4; $fs = 0.4;

part = "assembly";      // "assembly" | "plate" | "deck" | "print_set"

// ---- PETG plate ----------------------------------------------
// Dimensions come from params/assembly.json. hex_af = 0 turns off the
// optional hex pocket that keys the wheel's hex nut, so the stud can't
// spin while tightening. Set it once the size is measured.

module petg_plate_2d() {
    difference() {
        hull() for (x = [-1, 1], y = [-1, 1])
            translate([x * (plate_len_p/2 - corner_r_p),
                       y * (bar_w/2 - corner_r_p)])
                circle(r = corner_r_p);
        for (z = [-wheelbase/2, wheelbase/2])
            translate([z, axle_y - mid_y]) circle(d = axle_hole_p);
        for (z = low_row_z)
            translate([z, low_row_y - mid_y]) circle(d = wall_hole_d);
        for (z = up_row_z)
            translate([z, up_row_y - mid_y]) circle(d = wall_hole_d);
    }
}

// Local frame: plate lies flat, Z = 0 is the INNER face (wheel side)
module petg_side_plate() {
    difference() {
        linear_extrude(height = petg_plate_t) petg_plate_2d();
        if (hex_af > 0)
            for (z = [-wheelbase/2, wheelbase/2])
                translate([z, axle_y - mid_y, -0.01])
                    rotate([0, 0, 30])
                        cylinder(d = (hex_af + hole_comp) / cos(30),
                                 h = hex_depth + 0.01, $fn = 6);
    }
}

// Placed in beam coordinates; inner face at x = ±plate_x
module petg_side_plate_beam(side = 1) {
    color("LightSkyBlue")
        translate([side * plate_x, mid_y, 0])
            rotate([0, side * 90, 0])
                rotate([0, 0, side > 0 ? 0 : 0])
                    petg_side_plate();
}

// ---- Deck / cross-member ---------------------------------------
// Dimensions come from params/assembly.json.

module carriage_deck() {
    difference() {
        union() {
            // slab
            translate([-deck_x1, plate_bot, -deck_hz])
                cube([2 * deck_x1, deck_t, 2 * deck_hz]);
            // end walls
            for (s = [-1, 1])
                translate([s > 0 ? deck_x1 - wall_t : -deck_x1, plate_bot, -deck_hz])
                    cube([wall_t, wall_top - plate_bot, 2 * deck_hz]);
        }
        for (s = [-1, 1], z = low_row_z) {
            // M6 bolt through each wall, matching the plate's lower row
            translate([s * (deck_x1 + 1), low_row_y, z])
                rotate([0, -s * 90, 0])
                    cylinder(d = deck_hole_d, h = wall_t + 2);
            // captive nut slot, open to the wall top
            translate([s * (deck_x1 - wall_t/2) - m6_nut_h/2,
                       low_row_y - m6_nut_af/2 - nut_slot_clear, z - m6_nut_af/2])
                cube([m6_nut_h, wall_top - low_row_y + m6_nut_af/2 + 1, m6_nut_af]);
        }
        // hang-point grid through the slab
        for (x = hang_x, z = hang_z)
            translate([x, plate_bot - 1, z])
                rotate([-90, 0, 0])
                    cylinder(d = deck_hole_d, h = deck_t + 2);
    }
}

// ---- Print layouts ----------------------------------------------
module plate_print()  { petg_side_plate(); }
module deck_print() {
    // slab on the bed, walls up, nut slots open upward
    translate([0, 0, -plate_bot])
        rotate([90, 0, 0])
            mirror([0, 0, 1]) carriage_deck();
}

// ---- Echoes -------------------------------------------------------
echo(str("PETG plate: ", plate_len_p, " x ", bar_w, " x ", petg_plate_t, " mm"));
echo(str("Stud budget (PETG): plate ", petg_plate_t, " + washer ", m12_washer_t, " + nut ", m12_nut_h, " = ",
         petg_plate_t + m12_washer_t + m12_nut_h, " of ", stud_len, " mm"));
echo(str("Deck: ", 2*deck_x1, " wide x ", 2*deck_hz, " long; bottom ",
         -plate_bot, " mm below beam; wall tops ", beam_clear, " mm below beam"));

// ---- Output selection -----------------------------------------------
// Display-only: lay the beam horizontal (beam Z -> world X, beam Y -> world Z)
module beam_horizontal() { multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0]]) children(); }

module carriage_assembly(beam_len = 400) {
    s8_beam(length = beam_len);
    translate([0, 0, beam_len/2]) {
        for (s = [1, -1], dz = [-wheelbase/2, wheelbase/2])
            wheel_on_beam(s, dz);
        for (s = [1, -1]) petg_side_plate_beam(s);
        color("Coral") carriage_deck();
    }
}

if (part == "assembly") {
    beam_horizontal() carriage_assembly();
} else if (part == "plate") {
    plate_print();
} else if (part == "deck") {
    deck_print();
} else if (part == "print_set") {
    for (i = [0, 1]) translate([0, i * (bar_w + 10), 0]) plate_print();
    translate([0, -(deck_hz + bar_w/2 + 15), 0]) rotate([0, 0, 90]) deck_print();
}
