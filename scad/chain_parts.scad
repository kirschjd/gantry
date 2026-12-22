// ============================================================
// chain_parts.scad — cable chain parts on the non-motor side (-X)
//
// Layout (docs/DECISIONS.md, 2026-11-16/17): a 10 x 10 mm cable chain on
// the web, fixed end at the pole end, moving end on the carriage. No
// channel: the chain bends only one way, so its lower run spans the gaps
// between short cradles, and the upper run rides on the lower run.
// Three printed parts:
//
//   cradle()           one about every 0.3 m. A plate on the web with one
//                      20 x 3 mm disc magnet, a cradle (floor and two walls)
//                      that guides both chain runs, flared ends so the fold
//                      rolls in without catching, and a leg down to the
//                      bottom flange that carries the weight. Nothing drilled.
//   end_cradle()       the cradle at the pole end, with an end wall: the
//                      chain's fixed-end bracket screws to its floor (#6) and
//                      the cable leaves through a slot.
//   chain_bracket()    on the carriage: an ear on the wall's upper holes
//                      (#10-24, like the motor mount ear), an arm over the
//                      cradles that the chain's moving end bolts under, and
//                      a tab with the GX16 socket.
//
// Test before printing all of them: lay the chain across two blocks 0.3 m
// apart and push the fold along by hand. If it sags or snags, the fallback
// is cheap plastic strips held by printed holders (John, 2026-11-17).
//
// Coordinates follow s8_beam.scad. Parts are drawn on the -X side; u = -x
// is the distance from the web centerline on that side.
// ============================================================

include <gantry_params.scad>
use <s8_beam.scad>

$fa = 4; $fs = 0.4;

// ---- Bought part ------------------------------------------------
chn_w = 17;            // chain outside width (Klanata listing 14 x 17, GUESS)
chn_h = 14;            // chain outside height
chn_r = 28;            // bend radius (R28)

// ---- Cradle -------------------------------------------------------
cr_plate  = 5;         // plate on the web; it is also the cradle's inner wall
cr_len    = 60;        // along the beam
cr_floor  = 4;
cr_wall   = 3;         // outer wall
cr_gap    = 1.5;       // chain to each wall
cr_flare  = 8;         // lead-in at each end of the floor and walls
cr_y0     = 66;        // floor underside
cr_wall_top = 6;       // walls stop this far below the chain top, under the carriage arm
cr_leg_u0 = 11;        // leg, clear of the web fillet (it ends near u = 10.3)
cr_leg_u1 = 16;        // and clear of the wheels (they start at u = 24.8)
cr_plate_y0 = 22;      // plate bottom, above the fillet
mag_d = 20; mag_h = 3; // disc magnet
mag_y = 52;            // magnet center height
mag_depth = mag_h - 0.1;   // pocket 0.1 mm shallower: the magnet touches the web
mag_fit = 0.3;         // diameter clearance; glue it in

cr_u0   = half_tw + cr_plate;          // inner face of the cradle (plate face)
chn_u0  = cr_u0 + cr_gap;              // chain inner face
cr_u1   = chn_u0 + chn_w + cr_gap;     // outer wall inner face
cr_u2   = cr_u1 + cr_wall;             // outer wall outer face
chn_low = cr_y0 + cr_floor;            // lower run bottom
chn_up  = chn_low + chn_h + 0.4;       // upper run bottom
chn_top = chn_up + chn_h;              // upper run top: the moving end's height
cr_top  = chn_top - cr_wall_top;
fold_top = chn_low + 2 * chn_r + chn_h;

// ---- Carriage chain bracket -----------------------------------------
cb_ear_t  = 8;         // in the 4 mm gap between rim back face and wall
cb_ear_hz = 38;        // half-extent along the beam
cb_ear_y0 = 12;      // clear of the deck end walls (-3)
cb_thick_y = rim_d/2 + axle_y + 3;     // above the rims the ear thickens inward
cb_arm_t  = 6;
cb_arm_hz = 12;
cb_arm_y0 = chn_top + 0.5;
cb_arm_u0 = chn_u0 - 1;
cb_tab_u  = [40, 62];  // GX16 tab, beside the chain
cb_tab_h  = 32;
gx16_hole = 16.3;      // GX16 panel thread
cb_end_slot = [chn_u0 + chn_w/2, 20];  // chain end bracket screw slots: u center, spread
cb_rim_clear = rim_d/2 + 1.5;
cb_x1 = plate_x - 0.05;                // ear outer face (against the wall), as u

// ---- End cradle ---------------------------------------------------------
ec_wall = 4;           // end wall at the pole end
ec_slot = 9;           // cable slot width

assert(cr_leg_u1 < 24.8 - 5, "Cradle leg too close to the wheels");
assert(cr_u2 < 50.8, "Cradle sticks out past the flange tip");
assert(fold_top < 203.2 - fsurf(cr_u0) - 5, "Chain fold hits the top flange");
assert(cb_arm_y0 > cr_top, "Chain bracket arm below the cradle walls");
assert(mag_y + mag_d/2 < cr_y0 && mag_y - mag_d/2 > cr_plate_y0, "Magnet outside the plate");
echo(str("Cradle u ", cr_u0, "-", cr_u2, ", floor ", cr_y0, "-", chn_low, ", walls to ", cr_top,
         "; chain top ", chn_top, "; fold top ", fold_top, "; leg to wheel ", 24.8 - cr_leg_u1, " mm"));

// u-coordinates helper: draw on +u, mirror to -X
module chain_side() mirror([1, 0, 0]) children();

// ---- Cradle --------------------------------------------------------------
// Cross-section in (u, y).
module cradle_2d() {
    union() {
        // plate on the web, up to the cradle wall top
        translate([half_tw, cr_plate_y0]) square([cr_plate, cr_top - cr_plate_y0]);
        // floor
        translate([half_tw, cr_y0]) square([cr_u2 - half_tw, cr_floor]);
        // outer wall
        translate([cr_u1, cr_y0]) square([cr_wall, cr_top - cr_y0]);
        // leg down to the flange, foot follows the 1:6 slope
        polygon([[cr_leg_u0, fsurf(cr_leg_u0)], [cr_leg_u1, fsurf(cr_leg_u1)],
                 [cr_leg_u1, cr_y0 + 0.01], [cr_leg_u0, cr_y0 + 0.01]]);
        // gusset, plate to leg
        polygon([[half_tw + cr_plate - 0.01, cr_plate_y0], [cr_leg_u0 + 0.01, fsurf(cr_leg_u0) + 8],
                 [cr_leg_u0 + 0.01, cr_y0], [half_tw + cr_plate - 0.01, cr_y0]]);
    }
}

// The chain-facing surfaces flare open at both ends, so the fold rolls in.
module cradle_flares() {
    for (s = [-1, 1])
        translate([0, 0, s * cr_len / 2])
            hull() {
                // floor top drops and walls open out by cr_flare/2 at the very end
                translate([cr_u0 - cr_flare/2, chn_low - cr_flare/2, -0.01]) cube([cr_u1 - cr_u0 + cr_flare, 60, 0.02]);
                translate([cr_u0, chn_low, -s * cr_flare]) cube([cr_u1 - cr_u0, 60, 0.02]);
            }
}

module cradle_body() {
    difference() {
        translate([0, 0, -cr_len/2]) linear_extrude(height = cr_len) cradle_2d();
        cradle_flares();
        // magnet pocket in the face against the web
        translate([half_tw - 0.01, mag_y, 0]) rotate([0, 90, 0])
            cylinder(d = mag_d + mag_fit, h = mag_depth + 0.01);
    }
}

module cradle() chain_side() cradle_body();

// ---- End cradle (pole end) ------------------------------------------------
// End wall at -Z (the pole side). The chain's fixed-end bracket screws to the
// floor with two #6-32 x 1/2" and nuts; the cable leaves through the slot.
module end_cradle() chain_side() difference() {
    union() {
        cradle_body();
        translate([half_tw, cr_y0, -cr_len/2 - ec_wall]) cube([cr_u2 - half_tw, cr_top - cr_y0, ec_wall]);
    }
    translate([chn_u0 + chn_w/2 - ec_slot/2, chn_low, -cr_len/2 - ec_wall - 1]) cube([ec_slot, 60, ec_wall + 2]);
    for (dz = [-15, 5])
        translate([chn_u0 + chn_w/2, cr_y0 - 1, dz]) rotate([-90, 0, 0])
            cylinder(d = bolt_hole(no6_d), h = cr_floor + 2);
}

// ---- Carriage chain bracket -------------------------------------------------
module chain_bracket() {
    chain_side() difference() {
        union() {
            // ear against the wall
            translate([cb_x1 - cb_ear_t, cb_ear_y0, -cb_ear_hz])
                cube([cb_ear_t, cb_arm_y0 + cb_arm_t - cb_ear_y0, 2 * cb_ear_hz]);
            // thicker above the wheel rims
            translate([cb_x1 - cb_ear_t, cb_thick_y, -cb_arm_hz])
                cube([cb_ear_t, cb_arm_y0 + cb_arm_t - cb_thick_y, 2 * cb_arm_hz]);
            // arm over the cradles
            translate([cb_arm_u0, cb_arm_y0, -cb_arm_hz])
                cube([cb_x1 - cb_arm_u0, cb_arm_t, 2 * cb_arm_hz]);
            // GX16 tab, facing along the beam
            translate([cb_tab_u[0], cb_arm_y0 + cb_arm_t - 0.01, cb_arm_hz - 4])
                cube([cb_tab_u[1] - cb_tab_u[0], cb_tab_h, 4]);
        }
        // wheel rim clearance, both wheels
        for (dz = [-wheelbase/2, wheelbase/2])
            translate([cb_x1 - cb_ear_t - 1, axle_y, dz])
                rotate([0, 90, 0]) cylinder(r = cb_rim_clear, h = cb_ear_t + 2);
        // #10 bolts to the wall's upper hole row
        for (z = up_row_z)
            translate([cb_x1 - cb_ear_t - 1, up_row_y, z])
                rotate([0, 90, 0]) { cylinder(d = bolt_hole(no10_d), h = cb_ear_t + 2);
                    cylinder(d = (no10_nut_af + 0.4)/cos(30), h = 1 + 4, $fn = 6); }
        // GX16 socket hole
        translate([(cb_tab_u[0] + cb_tab_u[1]) / 2, cb_arm_y0 + cb_arm_t + cb_tab_h / 2, cb_arm_hz - 5])
            cylinder(d = gx16_hole, h = 6);
        // slots for the chain's moving-end bracket (#6), along the beam
        for (s = [-1, 1])
            hull() for (dz = [-3, 3])
                translate([cb_end_slot[0], cb_arm_y0 - 1, s * cb_end_slot[1] / 2 + dz])
                    rotate([-90, 0, 0]) cylinder(d = bolt_hole(no6_d), h = cb_arm_t + 2);
    }
}

// ---- Ghost: the chain -------------------------------------------------------
// Lower run from z_fixed to the fold at z_bend, upper run back to the carriage at z_car.
module chain_ghost(z_fixed, z_bend, z_car) {
    color("SeaGreen", 0.9) chain_side() {
        translate([chn_u0, chn_low, z_fixed]) cube([chn_w, chn_h, z_bend - z_fixed]);
        translate([chn_u0, chn_up, z_car]) cube([chn_w, chn_h, z_bend - z_car]);
        // the fold, a half ring
        translate([chn_u0, chn_low + chn_r + chn_h / 2, z_bend])
            rotate([0, 90, 0]) rotate([0, 0, 90])
                rotate_extrude(angle = 180)
                    translate([chn_r - chn_h / 2 + 0.5, 0]) square([chn_h, chn_w]);
    }
}

// ---- Sweeps for the clash check: a part's profile along the whole beam -------
module cradle_sweep(z0, len) chain_side() translate([0, 0, z0]) linear_extrude(height = len) cradle_2d();
module chain_runs_sweep(z0, len) chain_side() translate([0, 0, z0]) linear_extrude(height = len) {
    translate([chn_u0, chn_low]) square([chn_w, chn_h]);
    translate([chn_u0, chn_up]) square([chn_w, chn_h]);
}

demo_chain = true;
if (demo_chain) {
    s8_beam(length = 360);
    for (z = [60, 300]) translate([0, 0, z]) color("Goldenrod") cradle();
    translate([0, 0, 180]) color("MediumSeaGreen") chain_bracket();
    chain_ghost(40, 300, 180);
}
