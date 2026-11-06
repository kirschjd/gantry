// ============================================================
// s8_beam.scad — Reference model: S8x18.4 American Standard beam
// Basement gantry project. All units mm.
//
// Coordinate convention (used by the whole project):
//   X = 0 at web centerline
//   Y = 0 at BOTTOM face of bottom flange, +Y up
//   Z = along the beam
//
// Usage from other project files:
//   use <s8_beam.scad>
//   s8_beam(length = 300);          // beam segment
//   %pocket_envelope(length = 300); // ghost of usable bracket space
//
// Book dimensions (AISC) for S8x18.4, cross-checked by field
// measurement (depth 8", flange 4", tip thickness 1/4").
// ============================================================

inch = 25.4;

// ---- Section parameters -----------------------------------
beam_depth   = 8.00  * inch;  // 203.2  out-to-out of flanges
flange_width = 4.00  * inch;  // 101.6  edge to edge
web_thick    = 0.271 * inch;  //   6.9  book value (verify at beam end)
tip_thick    = 0.25  * inch;  //   6.35 measured at flange tip
flange_slope = 1/6;           // ANSI S-shape inner face, ~9.5 deg
root_fillet  = 0.27  * inch;  //   6.9  web-to-flange fillet (approx)
toe_radius   = 0.10  * inch;  //   2.5  flange tip corner (approx)

fillet_segs = 6;              // arc smoothness for the root fillets

// ---- Derived ----------------------------------------------
half_bf = flange_width / 2;
half_tw = web_thick / 2;

// Inner flange surface height at |x| from centerline (bottom flange):
function flange_y(x) = tip_thick + (half_bf - x) * flange_slope;

thick_at_web  = flange_y(half_tw);            // ~14.2 mm (0.56")
pocket_depth  = half_bf - half_tw;            // ~47.4 mm (1.86") per side
pocket_height = beam_depth - 2 * thick_at_web; // ~174.8 mm clear at web

echo(str("S8x18.4  flange thickness at web: ", thick_at_web, " mm"));
echo(str("S8x18.4  pocket depth per side:   ", pocket_depth, " mm"));
echo(str("S8x18.4  pocket height at web:    ", pocket_height, " mm"));

// ---- Root fillet arcs --------------------------------------
// Quarter-circle tangent to the web face (x = half_tw) and,
// approximately, to the flange surface at its web-face height.
// Treating the 9.5-degree sloped face as horizontal here errs
// by < 1 mm on the fat side — conservative for clearance work.
//
// Lower fillet, traversed with the boundary running
// tip -> web -> up:  from (half_tw + r, fy) to (half_tw, fy + r).
function lower_fillet_pts() =
    let (r  = root_fillet,
         fy = thick_at_web,
         cx = half_tw + r,
         cy = fy + r)
    [ for (i = [0 : fillet_segs])
        let (a = 90 * i / fillet_segs)
        [ cx - r * sin(a), cy - r * cos(a) ] ];

// Upper fillet: mirror of the lower about mid-depth, traversed
// web -> flange (so the overall outline stays in order).
function upper_fillet_pts() =
    let (lower = lower_fillet_pts(), n = len(lower))
    [ for (i = [0 : n - 1])
        let (p = lower[n - 1 - i])
        [ p[0], beam_depth - p[1] ] ];

// ---- 2D half profile (x >= 0), mirrored for full section ---
function half_profile() = concat(
    [ [0, 0],
      [half_bf - toe_radius, 0],
      [half_bf, toe_radius],                 // lower toe chamfer
      [half_bf, tip_thick],                  // flange tip, inner corner
      [half_tw + root_fillet,
         flange_y(half_tw + root_fillet)] ], // sloped face, fillet start
    lower_fillet_pts(),                      // ends at (half_tw, fy + r)
    upper_fillet_pts(),                      // starts at mirrored web point
    [ [half_bf, beam_depth - tip_thick],
      [half_bf, beam_depth - toe_radius],
      [half_bf - toe_radius, beam_depth],    // upper toe chamfer
      [0, beam_depth] ]
);

module s8_profile() {
    pts = half_profile();
    union() {
        polygon(pts);
        mirror([1, 0]) polygon(pts);
    }
}

// ---- 3D beam segment ---------------------------------------
module s8_beam(length = 300) {
    color("SlateGray")
        linear_extrude(height = length)
            s8_profile();
}

// ---- Pocket envelopes ---------------------------------------
// The usable rectangular volume inside each web pocket, with a
// safety margin off every steel surface. Design brackets to fit
// inside these boxes; render as a ghost with the % modifier.
// Note: the sloped flange face means the true pocket is deeper
// near the tip at mid-height than this box — the box is the
// guaranteed-safe region.
module pocket_envelope(length = 300, margin = 3) {
    depth  = pocket_depth  - 2 * margin;
    height = pocket_height - 2 * margin;
    translate([half_tw + margin, thick_at_web + margin, 0])
        cube([depth, height, length]);
    mirror([1, 0, 0])
        translate([half_tw + margin, thick_at_web + margin, 0])
            cube([depth, height, length]);
}

// ---- Demo when opened directly ------------------------------
s8_beam(length = 300);
%pocket_envelope(length = 300);
