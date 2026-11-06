// ============================================================
// gantry_params.scad — shared dimensions for the S8 gantry
//
// Include (not use) this file so variables are visible:
//   include <gantry_params.scad>
//
// Carriage values come from params/*.json, through the generated
// build/params.scad. Correct a measured value there. Everything
// still in this file is for parts not yet migrated.
// ============================================================

include <../build/params.scad>

// Fail loudly: a missing include would silently drop geometry.
assert(!is_undef(axle_y), "build/params.scad is missing. Run tools/generate_params.py.");

// Contact-mode check: the wheel touches at its small end only if
// its taper is shallower than the flange slope. Above this large-
// end diameter, contact jumps to the rim end and axle_y is wrong.
assert(tread_d_big < tread_d_big_limit,
       "Wheel taper steeper than flange: contact moves to rim end");

// ---- Not migrated yet: waits for the Phase 2 design ---------
inch = 25.4;
plate_t = 0.25 * inch;   // 6.35, 1/4" 6061 flat bar

// ---- Belt & omega drive -------------------------------------
belt_w        = 9;      // GT2 belt width
belt_thick    = 1.4;    // belt body thickness
belt_pair     = 2.9;    // doubled, teeth meshed (anchor channel)
belt_x        = 21;     // belt plane, distance from web centerline
belt_h        = 35;     // belt centerline height above flange bottom
idler_spacing = 50;     // omega idler center-to-center, along beam
deflection    = 13;     // belt far-side deflection around the pulley
pulley_pitch_d = 12.73; // 20T GT2
idler_barrel_d = 12;    // smooth flanged GT2 idler, 5 mm bore
idler_flange_d = 18;
idler_h        = 11;    // barrel height for 9 mm belt
nema_body     = 42.3;   // NEMA17
nema_holes    = 31;     // bolt square, M3
nema_pilot    = 26;     // platform clearance for boss + pulley top
nema_len      = 40;

// omega geometry: pulley on the tooth (+X) side, idlers on the back
pulley_x = belt_x + deflection - pulley_pitch_d/2;   // ~27.6
idler_x  = belt_x - belt_thick/2 - idler_barrel_d/2; // ~14.3

echo(str("Axle height above flange bottom: ", axle_y, " mm"));
echo(str("Contact ring at x = ", x_inner, " mm from web centerline"));
echo(str("Plate inner faces at +/- ", plate_x, " mm (span ", 2*plate_x, ")"));
echo(str("Plate extends ", -plate_bot, " mm below the beam"));
echo(str("Stud budget past hub: plate ", plate_t, " + washer 2 + nut 10 = ",
         plate_t + 12, " of ", stud_len, " mm"));
echo(str("Taper limit for B: ", tread_d_big_limit, " mm"));
