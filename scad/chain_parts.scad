// ============================================================
// chain_parts.scad — cable chain parts on the non-motor side (-X)
//
// Layout (docs/DECISIONS.md, 2026-11-16): a 10 x 10 mm cable chain in an
// aluminum U-channel held on the web, fixed end at the pole end, moving
// end on the carriage. Three printed parts:
//
//   trough_bracket()   one about every 0.4 m. A plate on the web with two
//                      20 x 3 mm disc magnets, a shelf under the channel, a
//                      lip outside it, and a leg down to the bottom flange
//                      that carries the weight, so the magnets only keep it
//                      from tipping. Nothing drilled.
//   chain_bracket()    on the carriage: an ear on the wall's upper holes
//                      (#10-24, like the motor mount ear), an arm over the
//                      channel that the chain's moving end bolts under, and
//                      a tab with the GX16 socket.
//   chain_end_cap()    slides over the channel's pole end; holds the chain's
//                      fixed end and gives the cable a strain-relief slot.
//
// Bought parts (envelopes here): 1-1/4 x 1-1/4 x 1/8 in. 6063 U-channel;
// 10 x 10 mm chain, R28, about 18 x 15 mm outside (listing values, GUESS
// until the chain is in hand).
//
// Coordinates follow s8_beam.scad. Parts are drawn on the -X side; u = -x
// is the distance from the web centerline on that side.
// ============================================================

include <gantry_params.scad>
use <s8_beam.scad>

$fa = 4; $fs = 0.4;

// ---- Bought parts ----------------------------------------------
ch_w = 1.25 * inch;    // channel outside width (u direction)
ch_h = 1.25 * inch;    // channel outside height
ch_t = 0.125 * inch;   // wall and floor
chn_w = 18;            // chain outside width (listing, GUESS)
chn_h = 15;            // chain outside height (listing, GUESS)
chn_r = 28;            // chain bend radius (R28)

// ---- Trough bracket ---------------------------------------------
tb_plate = 5;          // plate on the web
tb_len   = 30;         // along the beam
tb_shelf = 4;          // shelf under the channel
tb_lip   = 2.5;        // lip outside the channel
tb_lip_h = 8;
tb_leg_u0 = 11;        // leg, clear of the web fillet (it ends near u = 10.3)
tb_leg_u1 = 16;        // and clear of the wheels (they start at u = 24.8)
tb_plate_y0 = 22;      // plate bottom, above the fillet
mag_d = 20; mag_h = 3; // disc magnets
mag_fit = 0.4;
mag_y = [38, 82];

ch_u0 = half_tw + tb_plate;      // channel's web-side outer face
ch_u1 = ch_u0 + ch_w;            // channel's outer face
ch_y0 = 67;                      // channel underside
ch_top = ch_y0 + ch_h;
chn_u0 = ch_u0 + (ch_w - chn_w) / 2;   // chain centered in the channel
chn_low = ch_y0 + ch_t;                // lower run bottom
chn_up  = chn_low + chn_h + 0.4;       // upper run bottom
chn_top = chn_up + chn_h;              // upper run top: the moving end's height
fold_top = chn_low + 2 * chn_r + chn_h;

// ---- Carriage chain bracket -----------------------------------------
cb_ear_t  = 4;         // in the 4 mm gap between rim back face and wall
cb_ear_hz = 38;        // half-extent along the beam
cb_ear_y0 = -2.5;      // clear of the deck end walls (-3)
cb_thick_y = rim_d/2 + axle_y + 3;     // above the rims the ear thickens inward
cb_arm_t  = 6;
cb_arm_hz = 12;
cb_arm_y0 = chn_top + 0.5;
cb_arm_u0 = chn_u0 - 1;
cb_tab_u  = [40, 62];  // GX16 tab, beside the channel
cb_tab_h  = 32;
gx16_hole = 16.3;      // GX16 panel thread
cb_end_slot = [chn_u0 + chn_w/2, 20];  // chain end bracket screw slots: u center, spread
cb_rim_clear = rim_d/2 + 1.5;
cb_x1 = plate_x - 0.05;                // ear outer face (against the wall), as u

// ---- End cap ------------------------------------------------------------
ec_len  = 25;
ec_wall = 2.5;
ec_fit  = 0.4;

assert(tb_leg_u1 < 24.8 - 5, "Bracket leg too close to the wheels");
assert(ch_u1 + tb_lip < 50.8, "Channel and lip stick out past the flange tip");
assert(fold_top < 203.2 - fsurf(ch_u0) - 5, "Chain fold hits the top flange");
assert(cb_arm_y0 > ch_top, "Chain bracket arm below the channel top");
echo(str("Channel u ", ch_u0, "-", ch_u1, ", y ", ch_y0, "-", ch_top,
         "; chain top ", chn_top, "; fold top ", fold_top,
         "; leg to wheel ", 24.8 - tb_leg_u1, " mm"));

// u-coordinates helper: draw on +u, mirror to -X
module chain_side() mirror([1, 0, 0]) children();

// ---- Trough bracket ------------------------------------------------------
module trough_bracket_2d() {
    union() {
        // plate on the web
        translate([half_tw, tb_plate_y0]) square([tb_plate, ch_top - tb_plate_y0]);
        // shelf under the channel, with the outer lip
        translate([half_tw, ch_y0 - tb_shelf]) square([ch_u1 + tb_lip - half_tw, tb_shelf]);
        translate([ch_u1, ch_y0 - 0.01]) square([tb_lip, tb_lip_h]);
        // leg down to the flange, foot follows the 1:6 slope
        polygon([[tb_leg_u0, fsurf(tb_leg_u0)], [tb_leg_u1, fsurf(tb_leg_u1)],
                 [tb_leg_u1, ch_y0 - tb_shelf + 0.01], [tb_leg_u0, ch_y0 - tb_shelf + 0.01]]);
        // gusset, plate to leg
        polygon([[half_tw + tb_plate - 0.01, tb_plate_y0], [tb_leg_u0 + 0.01, fsurf(tb_leg_u0) + 8],
                 [tb_leg_u0 + 0.01, ch_y0 - tb_shelf], [half_tw + tb_plate - 0.01, ch_y0 - tb_shelf]]);
    }
}

module trough_bracket() {
    chain_side() difference() {
        translate([0, 0, -tb_len/2]) linear_extrude(height = tb_len) trough_bracket_2d();
        // magnet pockets in the face against the web
        for (y = mag_y)
            translate([half_tw - 0.01, y, 0]) rotate([0, 90, 0])
                cylinder(d = mag_d + mag_fit, h = mag_h + 0.2);
    }
}

// ---- Carriage chain bracket -------------------------------------------------
module chain_bracket() {
    chain_side() difference() {
        union() {
            // ear against the wall
            translate([cb_x1 - cb_ear_t, cb_ear_y0, -cb_ear_hz])
                cube([cb_ear_t, cb_arm_y0 + cb_arm_t - cb_ear_y0, 2 * cb_ear_hz]);
            // thicker above the wheel rims
            translate([cb_x1 - 2 * cb_ear_t, cb_thick_y, -cb_arm_hz])
                cube([2 * cb_ear_t, cb_arm_y0 + cb_arm_t - cb_thick_y, 2 * cb_arm_hz]);
            // arm over the channel
            translate([cb_arm_u0, cb_arm_y0, -cb_arm_hz])
                cube([cb_x1 - cb_arm_u0, cb_arm_t, 2 * cb_arm_hz]);
            // GX16 tab, facing along the beam
            translate([cb_tab_u[0], cb_arm_y0 + cb_arm_t - 0.01, cb_arm_hz - 4])
                cube([cb_tab_u[1] - cb_tab_u[0], cb_tab_h, 4]);
        }
        // wheel rim clearance, both wheels
        for (dz = [-wheelbase/2, wheelbase/2])
            translate([cb_x1 - 2 * cb_ear_t - 1, axle_y, dz])
                rotate([0, 90, 0]) cylinder(r = cb_rim_clear, h = 2 * cb_ear_t + 2);
        // #10 bolts to the wall's upper hole row
        for (z = up_row_z)
            translate([cb_x1 - cb_ear_t - 1, up_row_y, z])
                rotate([0, 90, 0]) cylinder(d = bolt_hole(no10_d), h = cb_ear_t + 2);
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

// ---- Channel end cap (pole end) --------------------------------------------
module chain_end_cap() {
    chain_side() difference() {
        translate([ch_u0 - ec_wall - ec_fit, ch_y0 - ec_wall - ec_fit, -ec_wall])
            cube([ch_w + 2 * (ec_wall + ec_fit), ch_h + ec_wall + ec_fit, ec_len + ec_wall]);
        // sleeve over the channel
        translate([ch_u0 - ec_fit, ch_y0 - ec_fit, 0])
            cube([ch_w + 2 * ec_fit, ch_h + ec_fit + 1, ec_len + 1]);
        // cable slot through the end wall, at the lower run
        translate([chn_u0 + chn_w/2 - 4, chn_low, -ec_wall - 1])
            cube([8, ch_h, ec_wall + 2]);
    }
}

// ---- Ghosts: channel and chain ---------------------------------------------
module channel_ghost(len, z0 = 0) {
    color("Silver", 0.7) chain_side() translate([0, 0, z0]) linear_extrude(height = len)
        difference() {
            translate([ch_u0, ch_y0]) square([ch_w, ch_h]);
            translate([ch_u0 + ch_t, ch_y0 + ch_t]) square([ch_w - 2 * ch_t, ch_h]);
        }
}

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
module trough_sweep(z0, len) chain_side() translate([0, 0, z0]) linear_extrude(height = len) trough_bracket_2d();
module chain_runs_sweep(z0, len) chain_side() translate([0, 0, z0]) linear_extrude(height = len) {
    translate([chn_u0, chn_low]) square([chn_w, chn_h]);
    translate([chn_u0, chn_up]) square([chn_w, chn_h]);
}

demo_chain = true;
if (demo_chain) {
    s8_beam(length = 300);
    for (z = [40, 260]) translate([0, 0, z]) color("Goldenrod") trough_bracket();
    channel_ghost(300);
    translate([0, 0, 150]) color("MediumSeaGreen") chain_bracket();
    color("Tan") chain_end_cap();
}
