// ============================================================
// belt_anchor.scad — GT2 belt end anchor for the S8x18.4 gantry
//
// Clamps the BOTTOM flange tip in the end dead-zones of the
// span (where the carriage body prevents wheel travel anyway),
// so the wheel track stays clear. Two M5 set screws press the
// sloped flange face; the hooked lower jaw reacts underneath.
// Nothing is drilled.
//
// TENSIONING: the clamp is the tensioner. Mesh the belt loop
// in the channel, pull hand-tight, slide the clamp along the
// beam to tension, tighten the set screws. Retension the same
// way. (GT2 sag over 2.4 m at ~50 N tension is ~1 mm, so no
// intermediate belt supports are needed.)
//
// BELT TERMINATION: belt doubles back and meshes tooth-to-tooth
// in a 2.9 mm channel (self-locking under tension), inserted
// from the top; an M3 bolt caps the slot as retention.
//
// Coordinates follow s8_beam.scad: X=0 web centerline, Y=0
// bottom of bottom flange, Z along beam. This part is drawn in
// the +X pocket; mirror([1,0,0]) for the other side.
//
// Print orientation: stand on the Z=0 face (belt exit face
// down). Every layer is then the same cross-section — no
// supports, and layer lines run across the load path.
// Material: PETG-CF or ASA. 5+ perimeters, 40%+ infill.
// ============================================================

use <s8_beam.scad>
include <gantry_params.scad>

// Belt plane (belt_x, belt_h), belt sizes, and beam section values
// all come from gantry_params.scad — single source of truth.

// ---- Clamp parameters ---------------------------------------
gd        = 22;     // grip depth: jaw reach inward from flange tip
jo        = 12;     // body width outboard of the flange tip
lj        = 6;      // lower jaw thickness (protrudes below beam)
uj        = 8;      // upper jaw thickness above the sloped face
clr       = 0.5;    // assembly clearance over the sloped face
tip_clr   = 0.4;    // clearance at the flange tip side
body_len  = 40;     // along the beam
chan_len  = 28;     // belt channel depth (loop length inside)

screw_hole = 5.3;   // M5 clearance
nut_af     = 8.1;   // M5 nut across flats (+ fit)
nut_h      = 4.2;
pin_hole   = 3.2;   // M3 retention pin over the belt loop

top_out = fsurf(half_bf - gd) + clr + uj;   // ~18.5, flat body top
boss_top = belt_h + belt_w/2 + 6;           // ~45.5
boss_in  = belt_x - belt_pair/2 - 4;        // boss inner face (toward web)
boss_bot = fsurf(boss_in) + 1.5;            // clear the sloped flange face

echo(str("Anchor body top: ", top_out, " mm; boss top: ", boss_top, " mm"));

// ---- 2D clamp cross-section (XY, extruded in Z) -------------
module clamp_profile() {
    difference() {
        // solid body
        polygon([
            [half_bf - gd, -lj],
            [half_bf + jo, -lj],
            [half_bf + jo, top_out],
            [half_bf - gd, top_out]
        ]);
        // flange cavity (contact at bottom, clearance on slope/tip);
        // -0.05 bias keeps CSG unambiguous, printed seat still contacts
        polygon([
            [half_bf - gd - 1, -0.05],
            [half_bf + tip_clr, -0.05],
            [half_bf + tip_clr, tip_thick + clr],
            [half_bf - gd - 1, fsurf(half_bf - gd - 1) + clr]
        ]);
    }
}

// ---- Full anchor ---------------------------------------------
module belt_anchor() {
    difference() {
        union() {
            // clamp body
            linear_extrude(height = body_len) clamp_profile();
            // riser + belt boss, bridging from body toward the web;
            // bottom follows from the flange slope at the inner face
            translate([boss_in, boss_bot, 0])
                cube([ (half_bf - gd + 10) - boss_in,
                       boss_top - boss_bot,
                       body_len ]);
        }

        // belt channel: open at Z=0 (belt exits to the span) and
        // open at the top for drop-in loading of the meshed loop
        translate([belt_x - belt_pair/2, belt_h - belt_w/2 - 0.5, -1])
            cube([belt_pair, boss_top + 2, chan_len + 1]);

        // M3 retention pin across the channel, above the belt
        translate([belt_x - belt_pair/2 - 20, belt_h + belt_w/2 + 2.5, chan_len/2])
            rotate([0, 90, 0])
                cylinder(d = pin_hole, h = 60, $fn = 24);

        // two M5 set screws pressing the sloped flange face
        for (z = [10, body_len - 10])
            translate([half_bf - 14, 0, z]) {
                translate([0, fsurf(half_bf - 14) - 1, 0])
                    rotate([-90, 0, 0])
                        cylinder(d = screw_hole, h = 40, $fn = 32);
                // captured hex nut pocket, open to the top face
                translate([0, top_out - nut_h, 0])
                    rotate([-90, 30, 0])
                        cylinder(d = nut_af / cos(30), h = nut_h + 1, $fn = 6);
            }
    }
}

// ---- Print orientation ---------------------------------------
module belt_anchor_print() {
    translate([0, 0, 0])
        rotate([0, 0, 0])           // Z=0 face is already the base:
            translate([-(half_bf - gd), lj, 0])
                belt_anchor();      // shifted near origin for the plate
}

// ---- Demo assembly --------------------------------------------
demo = true;
if (demo) {
    s8_beam(length = 400);
    %pocket_envelope(length = 400);
    color("DarkOrange") translate([0, 0, 20]) belt_anchor();
    // ghost belt running down the span
    color("Red", 0.6)
        translate([belt_x - 0.7, belt_h - belt_w/2, 20])
            cube([1.4, belt_w, 380]);
}
