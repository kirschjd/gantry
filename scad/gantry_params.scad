// ============================================================
// gantry_params.scad — shared dimensions for the S8 gantry
//
// Include (not use) this file so variables are visible:
//   include <gantry_params.scad>
//
// Single source of truth for the carriage geometry chain:
//   beam section -> wheel -> axle height -> side plate
// Correct any measured value here and everything downstream
// re-derives.
// ============================================================

inch = 25.4;

// ---- Beam section (S8x18.4; keep in sync with s8_beam.scad)
half_bf      = 2.000  * inch;   // 50.8  flange half width
half_tw      = 0.1355 * inch;   //  3.44 web half thickness
tip_thick    = 0.25   * inch;   //  6.35 flange tip (measured)
flange_slope = 1/6;             //  S-shape inner face

function fsurf(x) = tip_thick + (half_bf - x) * flange_slope;

// ---- Wheel --------------------------------------------------
// [M] = measured 2026-10-28 (single reading, one wheel)
// [V] = vendor screenshot, NOT yet measured
rim_d       = 50;    // [V] rim (guide flange) outer diameter
rim_w       = 6;     // [M] rim width (vendor said 7)
tread_d_big = 39;    // [V] tread diameter at the rim end
tread_d_sml = 34;    // [M] tread diameter at the small end (vendor said 32)
tread_len   = 28;    // [M] tread length along the axis
hub_boss_w  = 4;     // [M] hex nut standing proud of rim back face (vendor ~5)
stud_d      = 12;    // [V] assumed M12, not measured
stud_len    = 38;    // [M] free stud length past the hex (listing said 60)

// Contact-mode check: the wheel touches at its small end only if
// its taper is shallower than the flange slope. Above this large-
// end diameter, contact jumps to the rim end and axle_y is wrong.
tread_d_big_limit = tread_d_sml + 2 * tread_len * flange_slope;
assert(tread_d_big < tread_d_big_limit,
       "Wheel taper steeper than flange: contact moves to rim end");

// ---- Carriage placement ------------------------------------
rim_clr   = 2;       // gap between rim inner face and flange tip
plate_clr = 0;       // plate seats directly on the hex (add washer thickness here if used)
plate_t   = 0.25 * inch;   // 6.35, 1/4" 6061 flat bar
bar_w     = 2.5  * inch;   // 63.5, flat bar width (plate height)
wheelbase = 110;     // axle spacing along the beam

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

// ---- Derived geometry (do not edit) -------------------------
// Wheel taper is shallower than the flange slope, so contact is
// a ring at the small tread end; that pins the axle height.
x_rim   = half_bf + rim_clr;          // rim inner face
x_inner = x_rim - tread_len;          // small tread end (contact)
axle_y  = fsurf(x_inner) + tread_d_sml / 2;   // axle centerline height
plate_x = x_rim + rim_w + hub_boss_w + plate_clr;  // plate inner face
plate_top = 40;                       // plate top edge above flange bottom
plate_bot = plate_top - bar_w;        // ~ -23.5, below the beam

// ---- Side plate hole schedule (shared with motor mount) -----
low_row_y = -15;
up_row_y  = 8;
low_row_z = [-60, -30, 0, 30, 60];
up_row_z  = [-30, 0, 30];   // inboard of wheel hubs

echo(str("Axle height above flange bottom: ", axle_y, " mm"));
echo(str("Contact ring at x = ", x_inner, " mm from web centerline"));
echo(str("Plate inner faces at +/- ", plate_x, " mm (span ", 2*plate_x, ")"));
echo(str("Plate extends ", -plate_bot, " mm below the beam"));
echo(str("Stud budget past hub: plate ", plate_t, " + washer 2 + nut 10 = ",
         plate_t + 12, " of ", stud_len, " mm"));
echo(str("Taper limit for B: ", tread_d_big_limit, " mm"));
