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
// Hardware on hand: Zeelo kit (John's listing, 2026-11-16): 5 m GT2 6 mm belt,
// 4x 20T 5 mm bore pulleys, 4x idlers (type and bore not listed), 8 springs,
// 4 clamp blocks. GUESS = read from photos or typical catalog values, not
// measured. Confirm before printing.
belt_w        = 6;      // GT2 belt width, measured (sheet C6)
belt_thick    = 1.4;    // belt body thickness, tooth tip to back (GT2 1.38)
belt_tooth_h  = 0.75;   // GT2 tooth height
// Doubled, teeth meshed: two backs plus one tooth height, plus print clearance.
// The 9 mm design used 2.9, which is two belts stacked tip to tip: loose enough
// for the teeth to unmesh (0.85 mm slack > 0.75 mm tooth), so it doesn't lock.
belt_pair     = 2 * (belt_thick - belt_tooth_h) + belt_tooth_h + 0.3;  // 2.35
belt_x        = 21;     // belt plane, distance from web centerline
belt_h        = 35;     // belt centerline height above flange bottom
idler_spacing = 50;     // omega idler center-to-center, along beam
deflection    = 13;     // belt far-side deflection around the pulley
pulley_teeth  = 20;     // Zeelo listing: 20 teeth
pulley_pitch_d = pulley_teeth * 2 / PI;  // 12.73 for 20T GT2
pulley_bore   = 5;      // Zeelo listing: 5 mm bore
pulley_len    = 16;     // Zeelo listing image: 16 mm long
pulley_band   = 7;      // GUESS: toothed width between flanges
pulley_hub_len = 7;     // GUESS: hub with the set screws, on the motor side
pulley_flange_d = 16;   // Zeelo listing image: 16 mm across
idler_bore     = 5;     // a #10-24 screw passes (John, 2026-11-16), so 5 mm
idler_barrel_d = 12;    // measured: toothed, 12 mm across the teeth (John)
idler_flange_d = 17.8;  // measured (John, 2026-11-16)
idler_h        = 8.5;   // measured overall height (John, 2026-11-16)
nema_body     = 42.3;   // NEMA17
nema_holes    = 31;     // bolt square, M3
nema_pilot    = 26;     // platform clearance for boss + pulley top
nema_len      = 40;     // 42HD4027-02: 40 mm body (datasheet listings say 39.5-40)
nema_shaft    = 20;     // measured on the 42HD4027-02 (John, 2026-11-16)

// ---- Imperial fasteners on hand -----------------------------
// Fgruh kits (photos 13, 14): #6-32, #8-32, #10-24 pan head, nuts, washers.
// Major diameter, hex nut across flats, nut thickness. Holes add a close-fit
// clearance plus hole_comp (printed holes shrink).
no6_d  = 3.51;  no6_nut_af  = 7.94;  no6_nut_h  = 2.78;   // 5/16 AF, 7/64
no8_d  = 4.17;  no8_nut_af  = 8.73;  no8_nut_h  = 3.18;   // 11/32 AF, 1/8
no10_d = 4.83;  no10_nut_af = 9.53;  no10_nut_h = 3.18;   // 3/8 AF, 1/8
close_fit = 0.3;        // added to the major diameter for a bolt hole
function bolt_hole(d) = d + close_fit + hole_comp;

// ---- Magnets on hand ----------------------------------------
// Used by the chain cradles and the base station. Change the size here and
// every pocket follows.
mag_d = 20; mag_h = 3;     // disc magnets, 20 x 3 mm (John, 2026-12-22)
mag_depth = mag_h - 0.1;   // pocket 0.1 mm shallower: the magnet touches the web
mag_fit = 0.3;             // diameter clearance; glue it in

gx16_hole = 16.3;          // GX16 panel thread, chain bracket and base station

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
