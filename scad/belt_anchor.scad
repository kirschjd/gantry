// ============================================================
// belt_anchor.scad — GT2 belt end anchor for the S8x18.4 gantry
//
// Clamps the BOTTOM flange tip in the end dead-zones of the
// span (where the carriage body prevents wheel travel anyway),
// so the wheel track stays clear. Two 8-32 screws, used as set
// screws, press the sloped flange face; the hooked lower jaw
// reacts underneath.
// Nothing is drilled.
//
// TENSIONING: the clamp is the tensioner. Mesh the belt loop
// in the channel, pull hand-tight, slide the clamp along the
// beam to tension, tighten the set screws. Retension the same
// way. Tension the 6 mm belt to about 15 N; see
// tools/check_drive.py for the sag and force numbers.
//
// BELT TERMINATION: belt doubles back and meshes tooth-to-tooth
// in a belt_pair channel (self-locking under tension), inserted
// from the top; an 8-32 bolt caps the slot as retention. The
// channel width is a tight fit: print a test piece first.
//
// Hardware per anchor (Fgruh kits on hand):
//   2x 8-32 x 3/4" pan head + captive nut + jam nut (clamp)
//   1x 8-32 x 1-1/4" pan head + nut (retention pin)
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

screw_hole = bolt_hole(no8_d);   // 8-32 clamp screw, 4.77
nut_af     = no8_nut_af + 0.4;   // captive 8-32 nut, across flats + fit
nut_h      = no8_nut_h + 0.5;
pin_hole   = bolt_hole(no8_d);   // 8-32 retention pin over the belt loop
boss_over  = 8;                  // boss above the belt top; holds the pin

top_out = fsurf(half_bf - gd) + clr + uj;   // ~18.5, flat body top
boss_top = belt_h + belt_w/2 + boss_over;   // 46
boss_in  = 11.5;        // boss inner face (toward web)
boss_bot = fsurf(boss_in) + 1.5;            // clear the sloped flange face

echo(str("Anchor body top: ", top_out, " mm; boss top: ", boss_top, " mm"));
// Fastener fit, in mm. Clamp screw: head must stay clear of the top face
// with the tip on the flange. Pin: through the boss plus a nut.
clamp_reach = top_out - fsurf(half_bf - 14);
pin_grip    = 30 - boss_in;
echo(str("Clamp screw: top face to flange ", clamp_reach, " mm; 3/4 in screw leaves ",
         19.05 - clamp_reach, " mm under the head for a jam nut and travel"));
echo(str("Pin: boss ", pin_grip, " + nut ", no8_nut_h, " = ", pin_grip + no8_nut_h,
         " mm of 31.75 (1-1/4 in)"));
assert(pin_grip + no8_nut_h < 31.75, "8-32 x 1-1/4 pin is too short");
assert(19.05 - clamp_reach > no8_nut_h + 1, "No room for a jam nut on the clamp screw");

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
                cube([ 30 - boss_in,
                       boss_top - boss_bot,
                       body_len ]);
        }

        // belt channel: open at Z=0 (belt exits to the span) and
        // open at the top for drop-in loading of the meshed loop
        translate([belt_x - belt_pair/2, belt_h - belt_w/2 - 0.5, -1])
            cube([belt_pair, boss_top + 2, chan_len + 1]);

        // loop pocket: the belt folds around a vertical 8-32 screw
        translate([belt_x, belt_h - belt_w/2 - 0.5, chan_len - 5]) rotate([-90, 0, 0])
            cylinder(d = 11, h = 40, $fn = 48);
        translate([belt_x, 0, chan_len - 5]) rotate([-90, 0, 0]) {
            cylinder(d = pin_hole, h = 60, $fn = 24);
            cylinder(d = nut_af / cos(30), h = boss_bot + nut_h, $fn = 6); }

        // two 8-32 clamp screws pressing the sloped flange face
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

// ---- Belt channel test piece -----------------------------------
// Print this before the anchor. Mesh two belt ends tooth to tooth and
// push them into each slot: the right slot takes the pair by hand and
// won't let it pull apart sideways. Notches mark the slot: 1 = narrowest.
module belt_channel_test(widths = [belt_pair - 0.2, belt_pair, belt_pair + 0.2]) {
    pitch = 9;
    difference() {
        cube([pitch * len(widths) + 4, 12, belt_w + 4]);
        for (i = [0 : len(widths) - 1]) {
            translate([4 + i*pitch, 2, 2]) cube([widths[i], 20, belt_w + 3]);
            for (k = [0 : i])
                translate([4 + i*pitch + widths[i]/2 - 0.6 + (k - i/2)*2, -1, belt_w + 2.5])
                    cube([1.2, 2, 2]);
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
