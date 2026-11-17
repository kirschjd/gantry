#!/usr/bin/env python3
"""Cable chain concept drawings: build/chain_concept.html.

Layout decided 2026-11-16: base station in the beam pocket past the pole, cable chain anchored at the pole end,
carried by printed cradles on the web (2026-11-17: no channel), non-motor side.

1. End view (looking along the beam), to scale, from the same numbers as the SCAD.
2. Close-up: a cradle and the wheel below it.
3. Side view: how the pole-anchored chain folds as the carriage travels.

Concept only: the trough brackets, carriage chain bracket and fixed-end bracket are not
modeled in SCAD or clash-checked yet. Chain size is a placeholder until one is picked.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/chain_concept.html"

# Section numbers (mm), from build/params.scad and the SCAD files
BF, TIP, DEPTH, HW, SLOPE = 101.6, 6.35, 203.2, 6.8834 / 2, 1 / 6
HALF = BF / 2
AXLE, X_IN, X_RIM, RIM_W, HUB_W = 27.683, 24.8, 52.8, 6, 4
R_SML, R_BIG, R_RIM, R_HUB = 17, 19.5, 25, 11
PLATE_X, WALL_T, WALL_TOP, WALL_BOT = 62.8, 10, 40, -23.5
DECK_T, DECK_WALL = 6, 12
# Cradle envelope, chain side (-X), matching scad/chain_parts.scad: the plate face at
# HW + 5, the outer wall's outer face at about 31.4 mm, the floor underside at 66 mm.
CH_OUT, CH_T = 23.0, 3.0           # cradle width beyond the plate face; wall thickness
BR_T = 5.0                         # plate on the web (magnet set into it)
TR_X0 = -(HW + BR_T)               # plate face (cradle inner wall)
TR_X1 = TR_X0 - CH_OUT             # outer wall's outer face
TR_Y0 = 70.0                       # floor top
BR_SHELF = 4.0                     # floor thickness
# Chain: 10 x 10 mm inside, 14 x 17 mm outside (Klanata listing; GUESS until in hand)
CHAIN_W, CHAIN_H = 17.0, 14.0


def fs(x):  # bottom flange top surface
    return TIP + (HALF - abs(x)) * SLOPE


def tread_top(x):  # top of the wheel tread at |x| between X_IN and X_RIM
    x = min(max(abs(x), X_IN), X_RIM)
    return AXLE + R_SML + (x - X_IN) / (X_RIM - X_IN) * (R_BIG - R_SML)


CLEAR = TR_Y0 - BR_SHELF - tread_top(TR_X1)   # bracket shelf to the wheel tread below


class View:
    def __init__(self, s, cx, cy):
        self.s, self.cx, self.cy = s, cx, cy

    def p(self, x, y):
        return f"{self.cx + x * self.s:.1f},{self.cy - y * self.s:.1f}"

    def rect(self, x0, y0, x1, y1, cls, extra=""):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        return (f'<rect x="{self.cx + x0 * self.s:.1f}" y="{self.cy - y1 * self.s:.1f}" '
                f'width="{(x1 - x0) * self.s:.1f}" height="{(y1 - y0) * self.s:.1f}" class="{cls}" {extra}/>')

    def poly(self, pts, cls):
        return f'<polygon points="{" ".join(self.p(*q) for q in pts)}" class="{cls}"/>'

    def text(self, x, y, t, cls="lab", anchor="middle"):
        return f'<text x="{self.cx + x * self.s:.1f}" y="{self.cy - y * self.s:.1f}" class="{cls}" text-anchor="{anchor}">{t}</text>'

    def beam(self):
        r = 6.86
        a = fs(HW + r)
        p = self.p
        d = (f"M {p(-HALF, 0)} L {p(HALF, 0)} L {p(HALF, TIP)} L {p(HW + r, a)} "
             f"Q {p(HW, fs(HW))} {p(HW, a + r)} L {p(HW, DEPTH - a - r)} "
             f"Q {p(HW, DEPTH - fs(HW))} {p(HW + r, DEPTH - a)} L {p(HALF, DEPTH - TIP)} L {p(HALF, DEPTH)} "
             f"L {p(-HALF, DEPTH)} L {p(-HALF, DEPTH - TIP)} L {p(-HW - r, DEPTH - a)} "
             f"Q {p(-HW, DEPTH - fs(HW))} {p(-HW, DEPTH - a - r)} L {p(-HW, a + r)} "
             f"Q {p(-HW, fs(HW))} {p(-HW - r, a)} L {p(-HALF, TIP)} Z")
        return f'<path d="{d}" class="beam"/>'

    def wheel(self, sgn):
        out = [self.poly([(sgn * X_IN, AXLE + R_SML), (sgn * X_RIM, AXLE + R_BIG),
                          (sgn * X_RIM, AXLE - R_BIG), (sgn * X_IN, AXLE - R_SML)], "wheel"),
               self.rect(sgn * X_RIM, AXLE - R_RIM, sgn * (X_RIM + RIM_W), AXLE + R_RIM, "wheel"),
               self.rect(sgn * (X_RIM + RIM_W), AXLE - R_HUB, sgn * PLATE_X, AXLE + R_HUB, "hub"),
               self.rect(sgn * PLATE_X, AXLE - 6, sgn * (PLATE_X + WALL_T + 14), AXLE + 6, "hub"),
               self.rect(sgn * (PLATE_X + WALL_T), AXLE - 9.5, sgn * (PLATE_X + WALL_T + 11), AXLE + 9.5, "hub")]
        return "".join(out)

    def trough(self):
        """Cradle (as in scad/chain_parts.scad) and both chain layers, chain side."""
        u0 = HW + 5                     # plate face = cradle inner wall
        cu0 = u0 + 1.5                  # chain inner face
        cu1 = cu0 + CHAIN_W + 1.5       # outer wall inner face
        y0, fl = 66, 4                  # floor underside, thickness
        low = y0 + fl
        top = low + 2 * CHAIN_H + 0.4 - 6
        o = [self.rect(-HW, 22, -u0, top, "bracketp"),                     # plate on the web
             self.rect(-11, fs(11), -16, y0, "bracketp"),                  # leg to the flange
             self.rect(-u0, 22, -11, y0, "bracketp"),                      # gusset
             self.rect(-HW, y0, -(cu1 + 3), low, "bracketp"),               # floor
             self.rect(-cu1, y0, -(cu1 + 3), top, "bracketp"),              # outer wall
             self.rect(-HW - 0.1, 42, -HW - 3.0, 62, "magnet")]             # disc magnet
        o.append(self.rect(-cu0, low + 0.2, -(cu0 + CHAIN_W), low + 0.2 + CHAIN_H, "chain"))
        o.append(self.rect(-cu0, low + 0.6 + CHAIN_H, -(cu0 + CHAIN_W), low + 0.6 + 2 * CHAIN_H, "chain"))
        return "".join(o)


def end_view():
    v = View(2.0, 380, 452)
    o = ['<svg viewBox="0 0 760 520" class="diagram" role="img" aria-labelledby="ev-t">',
         '<title id="ev-t">End view of the beam and carriage, looking along the beam</title>']
    o.append(v.beam())
    for sgn in (-1, 1):
        o.append(v.wheel(sgn))
        o.append(v.rect(sgn * PLATE_X, WALL_BOT, sgn * (PLATE_X + WALL_T), WALL_TOP, "wall"))
    dx = PLATE_X - 0.05
    o.append(v.rect(-dx, WALL_BOT, dx, WALL_BOT + DECK_T, "deck"))
    for sgn in (-1, 1):
        o.append(v.rect(sgn * dx, WALL_BOT, sgn * (dx - DECK_WALL), -3, "deck"))
    # motor side (+X)
    o.append(v.rect(9, 42, PLATE_X - 0.05, 48, "mount"))
    o.append(v.rect(PLATE_X - 4.05, -2.5, PLATE_X - 0.05, 48, "mount ghost"))
    o.append(v.rect(6.5, 48, 48.8, 88, "motor"))
    o.append(v.rect(5.3, 30.5, 23.3, 39.5, "idler"))
    o.append(v.rect(19.6, 30.5, 35.6, 39.5, "pulley"))
    o.append(v.rect(21.1, 39.5, 34.1, 46.5, "pulley"))
    o.append(v.rect(20.3, 32, 21.7, 38, "belt"))
    # chain side (-X): raised trough, chain bracket from the wall
    o.append(v.trough())
    ear_x0, ear_x1 = -(PLATE_X - 0.05), -(PLATE_X - 4.05)
    arm_y0 = TR_Y0 + CH_OUT + 8
    o.append(v.rect(ear_x0, -2.5, ear_x1, arm_y0 + 6, "bracket ghost"))
    o.append(v.rect(ear_x0, arm_y0, -14, arm_y0 + 6, "bracket ghost"))
    o.append(v.rect(-18, TR_Y0 + CH_T + 2 * CHAIN_H - 4, -14, arm_y0 + 6, "bracket ghost"))
    o.append(f'<circle cx="{v.cx + -48 * v.s:.1f}" cy="{v.cy - (arm_y0 + 14) * v.s:.1f}" r="16" class="gx"/>')
    calls = [(-14, 175, 1), (70, 130, 2), (-90, 160, 3), (27.6, 98, 4), (-8, 112, 5),
             (-26, 58, 6), (-70, 100, 7), (-38, AXLE, 8), (0, -13, 9), (-48, arm_y0 + 26, 10)]
    for x, y, n in calls:
        o.append(f'<circle cx="{v.cx + x * v.s:.1f}" cy="{v.cy - y * v.s:.1f}" r="11" class="callout"/>')
        o.append(v.text(x, y - 2.2, str(n), "cnum"))
    o.append(v.text(-120, 196, "chain side", "lab", "start"))
    o.append(v.text(120, 196, "motor side", "lab", "end"))
    o.append('</svg>')
    return "".join(o)


def zoom_view():
    v = View(6.0, 330, 650)
    o = ['<svg viewBox="0 0 420 600" class="diagram" role="img" aria-labelledby="zv-t">',
         '<title id="zv-t">Close-up of a cradle above the wheel</title>',
         '<defs><clipPath id="zc"><rect x="0" y="0" width="420" height="600"/></clipPath>'
         '<marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrow"/></marker></defs>'
         '<g clip-path="url(#zc)">']
    o.append(v.beam())
    o.append(v.wheel(-1))
    o.append(v.trough())
    # vertical clearance from the bracket shelf down to the wheel tread
    xd = TR_X1 - 1
    y0, y1 = tread_top(xd), TR_Y0 - BR_SHELF
    o.append(f'<line x1="{v.cx + xd * v.s:.1f}" y1="{v.cy - y0 * v.s:.1f}" x2="{v.cx + xd * v.s:.1f}" y2="{v.cy - y1 * v.s:.1f}" class="dimline" marker-start="url(#a)" marker-end="url(#a)"/>')
    o.append(v.text(xd - 2, (y0 + y1) / 2 - 1, f"{CLEAR:.0f} mm", "dim", "end"))
    o.append(v.text(TR_X0 - CH_T - 1 - CHAIN_W / 2, TR_Y0 + CH_T + CHAIN_H / 2 - 1, "lower run", "small"))
    o.append(v.text(TR_X0 - CH_T - 1 - CHAIN_W / 2, TR_Y0 + CH_T + 1.5 * CHAIN_H - 1, "upper run", "small"))
    o.append(v.text(-30, 30, "wheel", "small", "end"))
    o.append(v.text(-1, 102, "web", "small", "end"))
    o.append(v.text(-6.5, TR_Y0 + 21, "magnet", "small", "start"))
    o.append(v.text(-20, TR_Y0 - 10, "bracket", "small", "middle"))
    o.append(v.text(-40, 96, "cradle", "small", "start"))
    o.append('</g></svg>')
    return "".join(o)


def side_view():
    """Side view of the whole beam at three carriage positions, chain fixed at the pole end.
    Vertical is stretched so the two chain layers show."""
    T = 2850.0
    W, row_h, left = 1000, 210, 40
    s = (W - 2 * left) / (T + 750)

    def X(mm):
        return left + 600 * s + (mm + T / 2) * s

    F = -T / 2 - 100                  # chain fixed end, just past the pole-end travel limit
    L = T + 160                       # chain length (fold radius aside)
    xa, xb = X(-T / 2 - 600), X(T / 2 + 150)   # beam continues past the pole
    xp = X(-T / 2 - 150)                        # pole
    o = [f'<svg viewBox="0 0 {W} {row_h * 3 + 90}" class="diagram wide" role="img" aria-labelledby="sv-t">',
         '<title id="sv-t">Side view of the beam: how the pole-anchored chain folds as the carriage moves</title>']
    states = [(-T / 2, "Carriage at the pole end"), (0.0, "Carriage at mid-beam"), (T / 2, "Carriage at the far end")]
    for i, (c, label) in enumerate(states):
        top = 20 + i * row_h
        y_tf = top + 26
        y_bf = top + 130
        y_floor = y_bf - 40          # raised trough floor (on the web)
        y_low = y_floor - 9
        y_up = y_floor - 27
        o.append(f'<text x="{left}" y="{top + 6}" class="lab" text-anchor="start">{label}</text>')
        o.append(f'<rect x="{xa}" y="{y_tf}" width="{xb - xa}" height="{y_bf - y_tf}" class="webband"/>')
        o.append(f'<rect x="{xa}" y="{y_tf - 7}" width="{xb - xa}" height="7" class="flange"/>')
        o.append(f'<rect x="{xa}" y="{y_bf}" width="{xb - xa}" height="7" class="flange"/>')
        o.append(f'<rect x="{xp - 6}" y="{y_bf + 7}" width="12" height="{row_h - 150}" class="pole"/>')
        bx0, bx1 = X(-T / 2 - 580), X(-T / 2 - 190)
        o.append(f'<rect x="{bx0}" y="{y_tf + 22}" width="{bx1 - bx0}" height="{y_bf - y_tf - 30}" class="basebox"/>')
        o.append(f'<line x1="{X(-T / 2 - 120)}" y1="{y_floor}" x2="{xb}" y2="{y_floor}" class="troughline"/>')
        o.append(f'<path d="M {bx1} {y_floor - 6} L {X(F)} {y_floor - 6}" class="feed"/>')
        o.append(f'<rect x="{X(F) - 5}" y="{y_floor - 14}" width="10" height="14" class="fixed"/>')
        bend = (L + F + c) / 2
        rr = (y_low - y_up) / 2
        o.append(f'<path d="M {X(F)} {y_low} L {X(bend)} {y_low} A {rr} {rr} 0 0 0 {X(bend)} {y_up} L {X(c)} {y_up}" class="chainpath"/>')
        for dz in (-55, 55):
            o.append(f'<circle cx="{X(c + dz)}" cy="{y_bf - 12}" r="12" class="wheelc"/>')
        o.append(f'<rect x="{X(c - 90)}" y="{y_bf - 34}" width="{180 * s}" height="56" class="carriage"/>')
        o.append(f'<rect x="{X(c - 72)}" y="{y_bf + 14}" width="{144 * s}" height="8" class="deckr"/>')
        o.append(f'<line x1="{X(c)}" y1="{y_bf - 34}" x2="{X(c)}" y2="{y_up}" class="bracketline"/>')
        if i == 0:
            o.append(f'<text x="{X(700)}" y="{y_tf + 18}" class="small" text-anchor="start">top flange</text>')
            o.append(f'<text x="{X(700)}" y="{y_floor - 32}" class="small" text-anchor="start">cradles on the web, inside the beam</text>')
            o.append(f'<text x="{X(700)}" y="{y_bf + 20}" class="small" text-anchor="start">bottom flange: the wheels ride here</text>')
            o.append(f'<text x="{bx0 + 4}" y="{y_tf + 40}" class="small" text-anchor="start">base station</text>')
            o.append(f'<text x="{xp + 10}" y="{y_bf + 40}" class="small" text-anchor="start">pole</text>')
    yl = 20 + 3 * row_h + 4
    items = [("chainpath", "chain (on the cradles)"), ("feed", "short fixed cable from the base station"),
             ("troughline", "cradles about 0.3 m apart (the chain spans the gaps)"), ("fixed", "chain fixed end, pole end")]
    for k, (cls, t) in enumerate(items):
        xx, yy = left + (k % 2) * 430, yl + (k // 2) * 22
        if cls == "fixed":
            o.append(f'<rect x="{xx}" y="{yy - 9}" width="10" height="12" class="fixed"/>')
        else:
            o.append(f'<line x1="{xx}" y1="{yy - 3}" x2="{xx + 28}" y2="{yy - 3}" class="{cls}"/>')
        o.append(f'<text x="{xx + 36}" y="{yy}" class="small" text-anchor="start">{t}</text>')
    o.append(f'<text x="{left}" y="{yl + 48}" class="small" text-anchor="start">Seen from the chain side. Horizontal to scale (2850 mm travel); vertical not to scale, stretched so the chain layers show.</text>')
    o.append('</svg>')
    return "".join(o)


CALLOUTS = [
    "Beam web. The wheels ride the bottom flange on both sides of it.",
    "Motor side: belt, pulley, two idlers, motor on the mount. Unchanged.",
    "Chain side: empty today, clear along the run (John, 2026-11-16).",
    "Motor and pulley at belt height. The idlers sit behind and in front of the pulley (dashed).",
    "Cradle: a printed plate on the web with a disc magnet, a floor and walls that guide the chain, and a leg down to the flange that carries the weight. About 10, 0.3 m apart. No drilling.",
    "The chain in two layers inside the cradle walls: 10 x 10 mm inside, about 14 x 17 mm outside. Between cradles it spans the gap on its own.",
    "Carriage chain bracket (dashed): bolts to the wall's upper holes like the motor mount ear, rises past the wheels, reaches over the cradles, and holds the chain's moving end from above.",
    "Wheels, well below the cradles. The bracket's ear sits between the two wheels along the beam, as the motor mount ear does.",
    "Deck: the lowest part of the carriage now that the battery tray is gone.",
    "GX16 socket on the bracket: the chain cable plugs in here, and a short lead goes to the motor.",
]


def main():
    page = f"""<title>Gantry Cable Chain</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
/* Layout: one column of to-scale drawings, each with numbered or plain notes beneath. Matches the Phase 2 pages. */
:root{{--bg:#f3f5f6;--panel:#ffffff;--ink:#1d262c;--muted:#566570;--line:#d3dade;--steel:#8a98a3;--accent:#b8502a;--wheel:#a9b2b8;--wall:#62a3cc;--deck:#c9613c;--mount:#3f74a8;--motor:#4a4f55;--belt:#c0392b;--chain:#2d7a4f;--trough:#b9c2c8;--brk:#d8a64a;--magnet:#7a4fa0;--feed:#b8502a;
--display:"Barlow Condensed","Arial Narrow",sans-serif;--body:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#14191d;--panel:#1d242a;--ink:#e6ebee;--muted:#9aa8b2;--line:#323d45;--steel:#6d7b86;--accent:#e57f55;--wheel:#8b959c;--wall:#4a8ab3;--deck:#c66a48;--mount:#5b92c8;--motor:#9aa3ab;--belt:#e8665a;--chain:#62c08b;--trough:#c8d0d6;--brk:#dcae4b;--magnet:#b38be0;--feed:#e57f55;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#14191d;--panel:#1d242a;--ink:#e6ebee;--muted:#9aa8b2;--line:#323d45;--steel:#6d7b86;--accent:#e57f55;--wheel:#8b959c;--wall:#4a8ab3;--deck:#c66a48;--mount:#5b92c8;--motor:#9aa3ab;--belt:#e8665a;--chain:#62c08b;--trough:#c8d0d6;--brk:#dcae4b;--magnet:#b38be0;--feed:#e57f55;color-scheme:dark}}
body{{background:var(--bg);color:var(--ink);font:15px/1.5 var(--body)}}
.wrap{{max-width:900px;margin:0 auto;padding-block:20px 48px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:grid;gap:26px}}
h1{{font:600 2.1rem/1.05 var(--display);margin:0;text-wrap:balance}}
h2{{font:600 1.45rem/1.15 var(--display);margin:0;text-wrap:balance}}
p{{margin:0;max-width:68ch}}
.eyebrow{{font:600 .78rem var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin:0 0 4px}}
.sum{{color:var(--muted);font-size:.9rem}}
section{{display:grid;gap:10px;min-width:0}}
.fig{{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px;min-width:0}}
.scroll{{overflow-x:auto}}
.diagram{{width:100%;height:auto;display:block}}
.diagram.wide{{min-width:680px}}
.zoomwrap{{max-width:420px}}
ol.notes{{margin:0;padding-left:22px;display:grid;gap:5px;font-size:.93rem}}
ul.plain{{margin:0;padding-left:18px;display:grid;gap:5px;font-size:.93rem}}
.beam{{fill:var(--steel);stroke:none}}
.wheel{{fill:var(--wheel);stroke:var(--panel);stroke-width:.6}}
.hub{{fill:var(--wheel);opacity:.75}}
.wall{{fill:var(--wall);opacity:.85}}
.deck{{fill:var(--deck)}}
.mount{{fill:var(--mount)}}
.ghost{{opacity:.45}}
.bracket{{fill:var(--chain);stroke:var(--chain);stroke-dasharray:4 3}}
.bracketp{{fill:var(--brk)}}
.magnet{{fill:var(--magnet)}}
.channel{{fill:var(--trough);stroke:var(--steel);stroke-width:.5}}
.gx{{fill:none;stroke:var(--chain);stroke-width:2}}
.motor{{fill:var(--motor)}}
.pulley{{fill:var(--accent)}}
.idler{{fill:none;stroke:var(--accent);stroke-width:1.2;stroke-dasharray:3 2}}
.belt{{fill:var(--belt)}}
.chain{{fill:var(--chain);opacity:.9}}
.callout{{fill:var(--panel);stroke:var(--ink);stroke-width:1.3}}
.diagram text{{fill:var(--ink);font-family:var(--body)}}
.cnum{{font:600 13px var(--mono)}}
.lab{{font-size:13px}}
.small{{font-size:12px;fill:var(--muted)}}
.dim{{font:600 13px var(--mono)}}
.dimline{{stroke:var(--ink);stroke-width:1.2}}
.arrow{{fill:var(--ink)}}
.troughline{{stroke:var(--brk);stroke-width:5;stroke-dasharray:6 22}}
.feed{{fill:none;stroke:var(--feed);stroke-width:2}}
.pole{{fill:var(--steel)}}
.basebox{{fill:var(--panel);stroke:var(--ink);stroke-width:1.5}}
.fixed{{fill:var(--ink)}}
.chainpath{{fill:none;stroke:var(--chain);stroke-width:4;stroke-linejoin:round}}
.carriage{{fill:var(--wall);opacity:.55}}
.webband{{fill:var(--steel);opacity:.18}}
.flange{{fill:var(--steel)}}
.wheelc{{fill:var(--wheel)}}
.deckr{{fill:var(--deck)}}
.bracketline{{stroke:var(--chain);stroke-width:2;stroke-dasharray:4 3}}
</style>
<div class="wrap">
<header>
<p class="eyebrow">Gantry · wall power · layout decided 2026-11-16</p>
<h1>Gantry Cable Chain</h1>
<p class="sum">Where the cable chain runs and how it folds. Drawn to scale from the model's numbers. The parts are modeled in <code>scad/chain_parts.scad</code> and clash-checked; renders are on the mockups page. The chain's size comes from a listing until one is in hand.</p>
</header>

<section>
<h2>1. Looking along the beam</h2>
<p>The motor and belt use one side of the web. The chain uses the other side, carried by printed cradles on the web, above the wheels.</p>
<div class="fig">{end_view()}</div>
<ol class="notes">{"".join(f"<li>{c}</li>" for c in CALLOUTS)}</ol>
</section>

<section>
<h2>2. A cradle and the wheel</h2>
<p>Close-up of the chain side. The cradle sits above the wheels, about {CLEAR:.0f} mm above the treads. Only its leg comes down to the flange, between the web fillet and the wheels, 8.8 mm clear of them. The leg carries the weight; the magnet keeps the cradle from tipping.</p>
<div class="fig zoomwrap">{zoom_view()}</div>
<ul class="plain">
<li>One disc magnet sits in the plate, glued in a pocket a hair shallower than the magnet so it touches the web. It only resists tipping, not the weight.</li>
<li>Between cradles nothing is under the chain: its links can't bend downward, so the lower layer spans the 0.3 m gap. That gets tested by hand before all the cradles are printed.</li>
</ul>
</section>

<section>
<h2>3. How the chain folds as the carriage moves</h2>
<p>The base station sits in the beam's pocket on the far side of the pole, outside the travel. The chain's fixed end is just inside the pole, a short cable run from the base station. Its other end rides with the carriage. It folds back on itself once, and the upper layer always lies on the lower layer, so the trough is plain all the way along and nothing hangs.</p>
<div class="fig scroll">{side_view()}</div>
<ul class="plain">
<li>Carriage near the pole: the chain is mostly folded over itself, with the fold about halfway down the beam.</li>
<li>Carriage at the far end: the chain is stretched out flat, with the fold at the carriage.</li>
<li>About 3 m of chain on about 10 cradles. The only fixed cable is the short run inside the beam from the base station to the chain's fixed end.</li>
</ul>
</section>
</div>
"""
    OUT.write_text(page)
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size / 1000:.0f} kB; clearance {CLEAR:.1f} mm")


if __name__ == "__main__":
    main()
