// ============================================================
// base_station.scad — base station in the beam pocket past the pole
//
// Layout (docs/DECISIONS.md, 2026-11-16 and 2026-12-22): everything is on
// the chain side (-X), in line along the beam, so no wire crosses the web.
// From the pole outward: the electronics box, a gap for plugs, the printer
// PSU. Printed parts:
//
//   bs_box()       flat box. Magnets in its back hold it to the web; two feet
//                  on the bottom flange carry the weight.
//   bs_lid()       front cover with the e-stop.
//   xt60_keeper()  clamps the XT60 in the box wall.
//   psu_mount()    C-shaped saddle, one near each end of the PSU. Same idea:
//                  the flange carries the weight, magnets stop it tipping.
//   xt60_test()    the XT60 pocket cut out of the box, to test the fit.
//
// Local frame, looking at the box front from the -X side (right-handed):
//   a = along the beam, left to right; the pole is on the RIGHT (+Z)
//   b = up; b = 0 is the underside of the box, at height bs_y0
//   d = out of the web toward the viewer; d = 0 is the web face
//
// GUESS = catalog or typical value, not measured on John's part. Check each
// one against the part in hand before printing (list in docs/PLAN.md).
// ============================================================

include <gantry_params.scad>
use <s8_beam.scad>

$fa = 4; $fs = 0.4;

// ---- Bought parts ---------------------------------------------------
// Printer PSU, Chenglian P400W24V (John, 2026-11-16)
psu_l = 255; psu_h = 115; psu_t = 50;
// E-stop, 22 mm mushroom
est_depth  = 48;       // GUESS: behind the panel, contact block and terminals
est_body   = [32, 54]; // GUESS: contact block with wires on its terminals, a x b
est_hole   = 22.5;     // 22 mm standard panel hole
est_head_d = 40;       // GUESS
// Arduino Uno R3, published board outline; USB to the left
uno_w = 68.6; uno_h = 53.4;
uno_holes = [[13.97, 2.54], [15.24, 50.8], [66.04, 7.62], [66.04, 35.56]];
uno_usb_b = 38.1; uno_usb_out = 6.2;   // USB jack center height, overhang past the edge
// Driver breakout board: seller listing for this board style, GUESS for John's
drv_size  = 42;
drv_pitch = 35.56;     // hole square; the slots take about +/-2 mm
// XT60 with female contacts, from the printer harness
xt_w = 16; xt_t = 8.1; // GUESS: housing section, typical XT60
xt_len = 24;           // GUESS: housing length
xt_out = 9;            // GUESS: nose past the wall, goes into the PSU's plug
// Blade fuse holder, in line
fuse_size = [42, 24, 18];              // GUESS
// GX16 9-pin panel socket
gx16_nut_d = 21;       // GUESS: flange and nut
gx16_in = 24;          // GUESS: behind the wall, with solder cups

// ---- Where it sits ----------------------------------------------------
bs_y0      = 22;       // box and PSU saddle underside, above the web fillet
bs_pole    = 150;      // pole center to the box: clears the bolts on the flange
bs_gap     = 90;       // box to PSU, room for the XT60 and USB plugs
bs_beam    = 1219;     // beam past the pole, about 4 ft (John, 2026-11-16)

// ---- Box ----------------------------------------------------------------
bx_wall  = 3;
bx_in    = [160, 120]; // inside, a x b
bx_back  = max(5, mag_h + 2);          // back; grows with a thicker magnet
bx_in_d  = est_depth + 2;              // inside depth: set by the e-stop
bx_a     = bx_in[0] + 2 * bx_wall;
bx_b     = bx_in[1] + 2 * bx_wall;
bx_d     = bx_back + bx_in_d;          // without the lid
bx_post  = 9;          // corner posts for the lid screws
bx_lid_t = 3;
bx_lip   = 1.5;        // lid locating lip
bx_mag_n = [2, 2];     // magnets in the back, a x b
bx_mag_in = 22;        // first magnet center from each edge
bx_foot_w = 14;        // feet, along the beam
bx_foot_d = 42;        // feet reach this far from the web (flange tip is at 47)
no6_tap  = 2.9;        // #6-32 cuts its own thread in PETG
m3_tap   = 2.7;        // M3 the same

// Component positions, inside corner = (0, 0)
uno_at  = [2.5, 12];
drv_at  = [104, 3];    // lower left of the board
est_at  = [104, 90];   // center; sits on the lid
gx_b    = 88;          // GX16 center height
gx_d    = bx_back + 25;
xt_b    = 93;          // XT60 center height
xt_d    = bx_back + 9; // XT60 underside
fuse_at = [34, 84];    // lower left
post_h  = 7;           // board standoffs

xk_a0   = bx_wall;     // XT60 clamp block, from the inside of the wall
xk_a1   = xt_len - xt_out;             // rear of the housing
xk_hb   = 15.5;        // half height
xk_t    = 4;           // keeper thickness
xk_scr  = 11.8;        // screws, from the center

// ---- PSU saddles --------------------------------------------------------
ps_len   = 28;         // along the beam
ps_back  = max(5, mag_h + 2);
ps_floor = 5;
ps_clr   = 0.8;        // total clearance around the PSU, each direction
ps_lip_t = 4;
ps_lip_h = 9;          // front lips, top and bottom; the PSU front stays open
ps_stop  = 4;          // height of the end stop at the bottom edge
ps_stop_t = 3;
ps_mag_n = 2;          // magnets per saddle
ps_mag_in = 26;        // first magnet center from each end of the saddle's back
ps_pd1   = ps_back + psu_t + ps_clr;   // inner face of the lips
ps_b1    = ps_floor + psu_h + ps_clr;  // underside of the top
ps_h     = ps_b1 + ps_floor;

// ---- Derived positions ----------------------------------------------------
bs_box_z = -bs_pole - bx_a;            // box left edge on Z, pole center at 0
bs_psu_z = bs_box_z - bs_gap - psu_l;  // PSU left edge
bs_used  = -bs_psu_z;
// 45-degree underside of the feet meets the flange here (d from the web)
foot_d0  = (bs_y0 - thick_at_web) / (1 - flange_slope);
function flange_b(d) = fsurf(d + half_tw) - bs_y0;   // flange top in local b
function spread(n, lo, hi) = n == 1 ? [(lo + hi) / 2]
                           : [for (i = [0 : n - 1]) lo + (hi - lo) * i / (n - 1)];
bx_mag_a = spread(bx_mag_n[0], bx_mag_in, bx_a - bx_mag_in);
bx_mag_b = spread(bx_mag_n[1], bx_mag_in, bx_b - bx_mag_in);
ps_mag_b = spread(ps_mag_n, ps_mag_in, ps_h - ps_mag_in);
pocket_top = beam_depth - thick_at_web - root_fillet;

assert(bs_y0 > thick_at_web + root_fillet, "Base station sits on the web fillet");
assert(bs_y0 + max(bx_b, ps_h) < pocket_top - 3, "Base station too tall for the pocket");
assert(bs_used < bs_beam - 100, "Base station longer than the beam past the pole");
assert(bx_mag_in > mag_d/2 + 2 && ps_mag_in > mag_d/2 + 2, "Magnet breaks out of an edge");
assert(ps_len > mag_d + mag_fit + 4, "PSU saddle too narrow for the magnet");
assert(ps_mag_n == 1 || (ps_h - 2 * ps_mag_in) / (ps_mag_n - 1) > mag_d + 4, "PSU saddle magnets overlap");
assert(min(bx_back, ps_back) - mag_depth >= 1.5, "Too little plastic over a magnet");
assert(post_h + 1.6 + 8.5 + 15 < bx_in_d, "Jumper wires on the Uno touch the lid");
assert(ps_back + psu_t / 2 < bx_foot_d, "PSU weight falls outside the feet");
echo(str("Base station: box ", bx_a, " x ", bx_b, " x ", bx_d + bx_lid_t, " mm; front ",
         bx_d + bx_lid_t - pocket_depth, " mm past the flange tip, PSU saddles ",
         ps_pd1 + ps_lip_t - pocket_depth, "; ", bs_used, " of ", bs_beam, " mm used; magnets ",
         bx_mag_n[0] * bx_mag_n[1] + 2 * ps_mag_n));

// Local (a, b, d) to beam coordinates, on the -X side: a -> +Z, b -> +Y, d -> -X
module bs_place(z = 0) multmatrix([[0, 0, -1, -half_tw], [0, 1, 0, bs_y0], [1, 0, 0, z], [0, 0, 0, 1]]) children();
// Extrude a profile drawn in (d, b) along a
module along_a(len) multmatrix([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]])
    linear_extrude(height = len) children();
module mag_pocket() translate([0, 0, -0.01]) cylinder(d = mag_d + mag_fit, h = mag_depth + 0.01);

// Foot down to the flange. The 45-degree back edge clears the fillet and
// prints without support.
module foot_2d() polygon([[0, 0.01], [foot_d0, flange_b(foot_d0)],
                          [bx_foot_d, flange_b(bx_foot_d)], [bx_foot_d, 0.01]]);

// ---- Box ----------------------------------------------------------------
module tie_anchor() difference() {     // zip tie bridge, tie runs along b
    translate([-5, -4, -0.01]) cube([10, 8, 5.5]);
    translate([-2.6, -5, 1]) cube([5.2, 10, 2.3]);
}

module bs_box() difference() {
    union() {
        difference() {
            cube([bx_a, bx_b, bx_d]);
            translate([bx_wall, bx_wall, bx_back]) cube([bx_in[0], bx_in[1], bx_in_d + 1]);
        }
        for (a = [0, bx_a - bx_foot_w]) translate([a, 0, 0]) along_a(bx_foot_w) foot_2d();
        // lid screw posts
        for (a = [0, bx_a - bx_post], b = [0, bx_b - bx_post])
            translate([a, b, 0]) cube([bx_post, bx_post, bx_d]);
        translate([bx_wall, bx_wall, bx_back - 0.01]) {
            // Uno
            for (h = uno_holes) translate([uno_at[0] + h[0], uno_at[1] + h[1], 0]) cylinder(d = 6, h = post_h);
            // driver board: posts long enough for a slot
            for (i = [-1, 1], j = [-1, 1]) drv_slot(i, j, 8, post_h);
            // fuse, wire bundle and spare-connector tie points
            for (p = [[fuse_at[0] + 10, fuse_at[1] + 12], [fuse_at[0] + 32, fuse_at[1] + 12],
                      [85, 20], [85, 45]])
                translate([p[0], p[1], 0]) tie_anchor();
        }
        // XT60 clamp block
        translate([xk_a0 - 0.01, bx_wall + xt_b - xk_hb, bx_back - 0.01])
            cube([xk_a1 - xk_a0, 2 * xk_hb, xt_d + xt_t - 0.2 - bx_back]);
    }
    // magnets
    for (a = bx_mag_a, b = bx_mag_b) translate([a, b, 0]) mag_pocket();
    // lid screws
    for (a = [bx_post/2, bx_a - bx_post/2], b = [bx_post/2, bx_b - bx_post/2])
        translate([a, b, bx_d - 14]) cylinder(d = no6_tap, h = 15);
    translate([bx_wall, bx_wall, bx_back]) {
        for (h = uno_holes) translate([uno_at[0] + h[0], uno_at[1] + h[1], 0.3]) cylinder(d = m3_tap, h = post_h);
        for (i = [-1, 1], j = [-1, 1]) translate([0, 0, 0.3]) drv_slot(i, j, m3_tap, post_h);
        // USB jack, left wall
        translate([-bx_wall - 1, uno_at[1] + uno_usb_b - 6.75, post_h + 1.6 - 0.75]) cube([bx_wall + 2, 13.5, 12.5]);
        // GX16 socket, right wall
        translate([bx_in[0] - 1, gx_b, gx_d - bx_back]) rotate([0, 90, 0]) cylinder(d = gx16_hole, h = bx_wall + 2);
        // vents, bottom and top walls
        for (a = [22 : 9 : bx_in[0] - 22], b = [-bx_wall - 1, bx_in[1] - 1])
            translate([a - 1.5, b, 12]) cube([3, bx_wall + 2, 26]);
    }
    // XT60: through the wall and along the block, open toward the lid inside
    translate([-1, bx_wall + xt_b - xt_w/2 - 0.15, xt_d]) cube([xk_a1 + 2, xt_w + 0.3, xt_t + 0.2]);
    for (s = [-1, 1]) translate([(xk_a0 + xk_a1) / 2, bx_wall + xt_b + s * xk_scr, bx_back + 1])
        cylinder(d = m3_tap, h = 30);
}

// Driver board post or slot, radial from the board center
module drv_slot(i, j, d, h) {
    c = [drv_at[0] + drv_size/2, drv_at[1] + drv_size/2];
    hull() for (r = [-1.5, 1.5])
        translate([c[0] + i * (drv_pitch/2 + r), c[1] + j * (drv_pitch/2 + r), 0]) cylinder(d = d, h = h);
}

module bs_lid() difference() {
    union() {
        translate([0, 0, bx_d]) cube([bx_a, bx_b, bx_lid_t]);
        // locating lip, notched for the corner posts
        difference() {
            translate([bx_wall + 0.25, bx_wall + 0.25, bx_d - bx_lip]) cube([bx_in[0] - 0.5, bx_in[1] - 0.5, bx_lip + 0.01]);
            translate([bx_wall + 2, bx_wall + 2, bx_d - bx_lip - 1]) cube([bx_in[0] - 4, bx_in[1] - 4, bx_lip + 1]);
            for (a = [0, bx_a - bx_post], b = [0, bx_b - bx_post])
                translate([a - 0.5, b - 0.5, bx_d - bx_lip - 1]) cube([bx_post + 1, bx_post + 1, bx_lip + 1]);
        }
    }
    translate([bx_wall + est_at[0], bx_wall + est_at[1], bx_d - 1]) cylinder(d = est_hole, h = bx_lid_t + 2);
    for (a = [bx_post/2, bx_a - bx_post/2], b = [bx_post/2, bx_b - bx_post/2])
        translate([a, b, bx_d - 1]) cylinder(d = bolt_hole(no6_d), h = bx_lid_t + 2);
}

// Two prongs drop behind the housing's rear corners, past the solder cups,
// so pushing the plug in can't push the XT60 into the box.
module xt60_keeper() translate([0, bx_wall + xt_b, xt_d + xt_t]) difference() {
    union() {
        translate([xk_a0 + 0.3, -xk_hb, 0]) cube([xk_a1 + 3 - xk_a0 - 0.3, 2 * xk_hb, xk_t]);
        for (s = [-1, 1]) translate([xk_a1 + 0.2, s > 0 ? 6.8 : -9.8, -xt_t + 0.3]) cube([2.8, 3, xt_t]);
    }
    for (s = [-1, 1]) translate([(xk_a0 + xk_a1) / 2, s * xk_scr, -1]) cylinder(d = 3.4, h = xk_t + 2);
}

// The XT60 pocket alone, to test the fit before printing the box
module xt60_test() intersection() {
    bs_box();
    translate([-1, bx_wall + xt_b - xk_hb - 1, mag_depth + 0.1]) cube([xk_a1 + 4, 2 * xk_hb + 2, xt_d + xt_t + 3]);
}

// ---- PSU saddle -----------------------------------------------------------
// side = 1: stop on the right end (+a); -1: on the left. Prints on its outer face,
// the one with the stop, with no support.
module psu_mount(side = 1) difference() {
    union() {
        translate([-ps_len/2, 0, 0]) along_a(ps_len) {
            difference() {
                square([ps_pd1 + ps_lip_t, ps_h]);
                translate([ps_back, ps_floor]) square([psu_t + ps_clr, psu_h + ps_clr]);
                translate([ps_pd1 - 1, ps_floor + ps_lip_h]) square([ps_lip_t + 2, psu_h + ps_clr - 2 * ps_lip_h]);
            }
            foot_2d();
            // gusset from the foot out to the lip
            polygon([[bx_foot_d - 0.01, 0.01], [ps_pd1 + ps_lip_t, 0.01], [bx_foot_d - 0.01, flange_b(bx_foot_d)]]);
        }
        // end stop: a low lip across the opening, on the saddle's outer face
        translate([side > 0 ? ps_len/2 - 0.01 : -ps_len/2 - ps_stop_t + 0.01, 0, 0])
            cube([ps_stop_t, ps_floor + ps_stop, ps_pd1 + ps_lip_t]);
    }
    for (b = ps_mag_b) translate([0, b, 0]) mag_pocket();
}

// ---- Ghosts: bought parts ---------------------------------------------------
module uno_ghost() translate([bx_wall + uno_at[0], bx_wall + uno_at[1], bx_back + post_h]) {
    color("Teal") cube([uno_w, uno_h, 1.6]);
    color("Silver") translate([-uno_usb_out, uno_usb_b - 6, 1.6]) cube([16, 12, 10.9]);
    color("DimGray") translate([-1.8, 3.3, 1.6]) cube([13.5, 9, 10.9]);
    // headers with jumper wires standing up
    color("DimGray") { translate([18, 49.5, 1.6]) cube([47, 2.6, 23.5]); translate([27, 1.2, 1.6]) cube([38, 2.6, 23.5]); }
}
module driver_ghost() translate([bx_wall + drv_at[0], bx_wall + drv_at[1], bx_back + post_h]) {
    color("Crimson") cube([drv_size, drv_size, 1.6]);
    color("LimeGreen") translate([0.5, 8, 1.6]) cube([8, 26, 10]);
    color("DimGray") { translate([13, 11, 1.6]) cube([16, 21, 22]); translate([34, 21, 1.6]) cylinder(d = 8, h = 12); }
}
module estop_ghost() translate([bx_wall + est_at[0], bx_wall + est_at[1], bx_d]) {
    color("Red") translate([0, 0, bx_lid_t + 12]) cylinder(d = est_head_d, h = 14);
    color("Gold") translate([0, 0, bx_lid_t + 0.05]) cylinder(d = 30, h = 12);
    color("Gray") { translate([0, 0, -10]) cylinder(d = 22, h = bx_lid_t + 11);
        translate([-est_body[0]/2, -est_body[1]/2, -est_depth]) cube([est_body[0], est_body[1], est_depth - 0.05]); }
}
module fuse_ghost() color("OrangeRed") translate([bx_wall + fuse_at[0], bx_wall + fuse_at[1], bx_back + 5.6]) cube(fuse_size);
module xt60_ghost() color("Gold") translate([-xt_out, bx_wall + xt_b - xt_w/2, xt_d]) cube([xt_len, xt_w, xt_t]);
module gx16_ghost() color("Silver") translate([bx_a, bx_wall + gx_b, gx_d]) rotate([0, 90, 0]) {
    translate([0, 0, -bx_wall - 2]) cylinder(d = 16, h = 18);
    translate([0, 0, 0.05]) cylinder(d = gx16_nut_d, h = 2);
    translate([0, 0, -gx16_in - bx_wall]) cylinder(d = 14, h = gx16_in);
}
module psu_ghost() color("LightSlateGray") translate([0, ps_floor + ps_clr/2, ps_back + ps_clr/2]) cube([psu_l, psu_h, psu_t]);
module psu_saddles() {
    translate([ps_len/2 - 0.5, 0, 0]) psu_mount(-1);
    translate([psu_l - ps_len/2 + 0.5, 0, 0]) psu_mount(1);
}
module bs_contents() { bs_contents_open(); estop_ghost(); }
module bs_contents_open() { uno_ghost(); driver_ghost(); fuse_ghost(); xt60_ghost(); gx16_ghost(); }
module bs_printed() { bs_box(); bs_lid(); xt60_keeper(); }

// Everything on the beam, pole center at Z = 0
module base_station(lid = true) {
    bs_place(bs_box_z) {
        color("Goldenrod") bs_box();
        color("SteelBlue") xt60_keeper();
        if (lid) { color("Khaki") bs_lid(); estop_ghost(); }
        bs_contents_open();
    }
    bs_place(bs_psu_z) { color("Goldenrod") psu_saddles(); psu_ghost(); }
}

// ---- Clash groups -------------------------------------------------------------
module clash_contents_box() intersection() { bs_printed(); bs_contents(); }
module clash_contents_each() {         // bought parts against each other
    intersection() { uno_ghost(); union() { driver_ghost(); estop_ghost(); fuse_ghost(); xt60_ghost(); gx16_ghost(); } }
    intersection() { estop_ghost(); union() { driver_ghost(); fuse_ghost(); xt60_ghost(); gx16_ghost(); } }
    intersection() { driver_ghost(); union() { fuse_ghost(); xt60_ghost(); gx16_ghost(); } }
    intersection() { fuse_ghost(); xt60_ghost(); }
}
module clash_printed_each() { intersection() { bs_box(); union() { bs_lid(); xt60_keeper(); } } intersection() { bs_lid(); xt60_keeper(); } }
module clash_psu_saddles() intersection() { psu_saddles(); psu_ghost(); }
module clash_base_beam() intersection() {
    union() { bs_place(-bx_a/2) { bs_printed(); bs_contents(); } bs_place(120) { psu_saddles(); psu_ghost(); } }
    translate([0, 0, -200]) s8_beam(length = 700);
}

demo_base = true;
if (demo_base) {
    translate([0, 0, bs_psu_z - 100]) s8_beam(length = bs_used + 200);
    base_station();
}
