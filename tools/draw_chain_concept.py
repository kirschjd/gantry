#!/usr/bin/env python3
"""Cable chain concept drawings: build/chain_concept.html.

1. End view (looking along the beam), to scale, from the same numbers as the SCAD.
2. Zoom on the tight spot: chain trough vs. wheel, non-motor side.
3. Side view: how a center-anchored chain folds as the carriage travels.

Concept only (2026-11-16): the trough, chain and bracket are not modeled in SCAD yet.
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
TRAY_BOT = -76.5          # small tray (wall power, size to be redone)
# Chain concept (7x7 mm chain, about 13 x 10 mm outside)
TR_OUT, TR_IN, TR_FLOOR, TR_WALL, TR_TOP = -20.2, -3.6, 20.0, 1.5, 50.0
CH_W, CH_H = 13.0, 10.0


def fs(x):  # bottom flange top surface
    return TIP + (HALF - abs(x)) * SLOPE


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


def end_view():
    v = View(2.0, 380, 452)
    o = ['<svg viewBox="0 0 760 620" class="diagram" role="img" aria-labelledby="ev-t">',
         '<title id="ev-t">End view of the beam and carriage, looking along the beam</title>']
    o.append(v.beam())
    for sgn in (-1, 1):
        o.append(v.wheel(sgn))
        o.append(v.rect(sgn * PLATE_X, WALL_BOT, sgn * (PLATE_X + WALL_T), WALL_TOP, "wall"))
    dx = PLATE_X - 0.05
    o.append(v.rect(-dx, WALL_BOT, dx, WALL_BOT + DECK_T, "deck"))
    for sgn in (-1, 1):
        o.append(v.rect(sgn * dx, WALL_BOT, sgn * (dx - DECK_WALL), -3, "deck"))
    o.append(v.rect(-60, WALL_BOT, 60, TRAY_BOT, "tray"))
    # motor side (+X): mount, motor, pulley, idler, belt
    o.append(v.rect(9, 42, PLATE_X - 0.05, 48, "mount"))
    o.append(v.rect(PLATE_X - 4.05, -2.5, PLATE_X - 0.05, 48, "mount ghost"))
    o.append(v.rect(6.5, 48, 48.8, 88, "motor"))
    o.append(v.rect(5.3, 30.5, 23.3, 39.5, "idler"))
    o.append(v.rect(19.6, 30.5, 35.6, 39.5, "pulley"))
    o.append(v.rect(21.1, 39.5, 34.1, 46.5, "pulley"))
    o.append(v.rect(20.3, 32, 21.7, 38, "belt"))
    # non-motor side (-X): trough, chain runs, bracket
    o.append(v.rect(TR_OUT, fs(-TR_OUT), TR_OUT + TR_WALL, TR_TOP, "trough"))
    o.append(v.rect(TR_OUT, TR_FLOOR, TR_IN, TR_FLOOR + 2, "trough"))
    o.append(v.rect(TR_IN - TR_WALL, TR_FLOOR, TR_IN, TR_TOP, "trough"))
    c0 = TR_OUT + TR_WALL + 0.3
    o.append(v.rect(c0, TR_FLOOR + 2.2, c0 + CH_W, TR_FLOOR + 2.2 + CH_H, "chain"))
    o.append(v.rect(c0, TR_FLOOR + 2.4 + CH_H, c0 + CH_W, TR_FLOOR + 2.4 + 2 * CH_H, "chain"))
    o.append(v.rect(-(PLATE_X - 0.05), -2.5, -(PLATE_X - 4.05), 58, "bracket ghost"))
    o.append(v.rect(-(PLATE_X - 0.05), 52, -9, 58, "bracket ghost"))
    o.append(v.rect(-13, TR_FLOOR + 2.4 + 2 * CH_H - 3, -9, 58, "bracket ghost"))
    # callouts
    calls = [(-14, 150, 1, ""), (70, 130, 2, ""), (-70, 130, 3, ""),
             (27.6, 98, 4, ""), (-12, 70, 5, ""), (-12, 34, 6, ""), (-40, 70, 7, ""),
             (-38, AXLE, 8, ""), (0, -13, 9, ""), (0, -52, 10, "")]
    for x, y, n, _ in calls:
        o.append(f'<circle cx="{v.cx + x * v.s:.1f}" cy="{v.cy - y * v.s:.1f}" r="11" class="callout"/>')
        o.append(v.text(x, y - 2.2, str(n), "cnum"))
    o.append(v.text(-120, 196, "chain side", "lab", "start"))
    o.append(v.text(120, 196, "motor side", "lab", "end"))
    o.append('</svg>')
    return "".join(o)


def zoom_view():
    v = View(9.0, 300, 520)
    o = ['<svg viewBox="0 0 420 560" class="diagram" role="img" aria-labelledby="zv-t">',
         '<title id="zv-t">Close-up of the chain trough next to the wheel</title>',
         '<defs><clipPath id="zc"><rect x="0" y="0" width="420" height="560"/></clipPath></defs><g clip-path="url(#zc)">']
    o.append(v.beam())
    o.append(v.wheel(-1))
    o.append(v.rect(TR_OUT, fs(-TR_OUT), TR_OUT + TR_WALL, TR_TOP, "trough"))
    o.append(v.rect(TR_OUT, TR_FLOOR, TR_IN, TR_FLOOR + 2, "trough"))
    o.append(v.rect(TR_IN - TR_WALL, TR_FLOOR, TR_IN, TR_TOP, "trough"))
    c0 = TR_OUT + TR_WALL + 0.3
    o.append(v.rect(c0, TR_FLOOR + 2.2, c0 + CH_W, TR_FLOOR + 2.2 + CH_H, "chain"))
    o.append(v.rect(c0, TR_FLOOR + 2.4 + CH_H, c0 + CH_W, TR_FLOOR + 2.4 + 2 * CH_H, "chain"))
    # gap dimension
    y = 40
    o.append(f'<line x1="{v.cx + TR_OUT * v.s:.1f}" y1="{v.cy - y * v.s:.1f}" x2="{v.cx - X_IN * v.s:.1f}" y2="{v.cy - y * v.s:.1f}" class="dimline" marker-start="url(#a)" marker-end="url(#a)"/>')
    o.append(v.text((TR_OUT - X_IN) / 2, y + 1.5, f"{X_IN + TR_OUT:.1f} mm", "dim"))
    o.append(v.text((c0 + c0 + CH_W) / 2, TR_FLOOR + 2.2 + CH_H / 2 - 0.6, "lower run", "small"))
    o.append(v.text((c0 + c0 + CH_W) / 2, TR_FLOOR + 2.4 + 1.5 * CH_H - 0.6, "upper run", "small"))
    o.append(v.text(-27.5, 10.5, "wheel", "small", "end"))
    o.append(v.text(-2.5, 14.5, "fillet", "small", "end"))
    o.append(v.text(-2, 48, "web", "small", "end"))
    o.append(v.text(-31, 4, "flange", "small", "start"))
    o.append('</g><defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrow"/></marker></defs></svg>')
    return "".join(o)


def side_view():
    """Side view of the whole beam (top flange, web, bottom flange) at three carriage
    positions. The chain lies on the bottom flange, inside the beam. Vertical is
    stretched so the two chain layers show."""
    T = 2850.0
    W, row_h, left = 1000, 210, 70
    s = (W - 2 * left) / (T + 300)
    x0 = left + 150 * s + T / 2 * s   # px of the fixed point (travel center)

    def X(mm):
        return x0 + mm * s

    xa, xb = X(-T / 2 - 150), X(T / 2 + 150)
    o = [f'<svg viewBox="0 0 {W} {row_h * 3 + 90}" class="diagram wide" role="img" aria-labelledby="sv-t">',
         '<title id="sv-t">Side view of the beam: how the chain folds inside it as the carriage moves</title>']
    states = [(-T / 2, "Carriage at the pole end"), (0.0, "Carriage at mid-beam"), (T / 2, "Carriage at the far end")]
    for i, (c, label) in enumerate(states):
        top = 20 + i * row_h
        y_tf = top + 26            # top flange
        y_bf = top + 130           # bottom flange (top face of it)
        y_floor = y_bf - 6         # trough floor, sitting on the flange
        y_low = y_floor - 9        # lower run
        y_up = y_floor - 27        # upper run / shelf level
        o.append(f'<text x="{left}" y="{top + 6}" class="lab" text-anchor="start">{label}</text>')
        # beam: top flange, web (shaded), bottom flange
        o.append(f'<rect x="{xa}" y="{y_tf}" width="{xb - xa}" height="{y_bf - y_tf}" class="webband"/>')
        o.append(f'<rect x="{xa}" y="{y_tf - 7}" width="{xb - xa}" height="7" class="flange"/>')
        o.append(f'<rect x="{xa}" y="{y_bf}" width="{xb - xa}" height="7" class="flange"/>')
        # pole under the beam at the pole end, outlet on it
        o.append(f'<rect x="{xa}" y="{y_bf + 7}" width="12" height="{row_h - 150}" class="pole"/>')
        # trough on the bottom flange, shelf over the pole-end half, fixed feed cable
        o.append(f'<line x1="{xa + 14}" y1="{y_floor}" x2="{xb}" y2="{y_floor}" class="troughline"/>')
        o.append(f'<line x1="{xa + 14}" y1="{y_up + 6}" x2="{X(0)}" y2="{y_up + 6}" class="shelf"/>')
        o.append(f'<path d="M {xa + 6} {y_bf + row_h - 150} L {xa + 6} {y_floor - 3} L {X(0)} {y_floor - 3}" class="feed"/>')
        o.append(f'<rect x="{X(0) - 5}" y="{y_floor - 14}" width="10" height="14" class="fixed"/>')
        # chain: lower run from the anchor toward the fold, upper run back to the carriage
        L2 = (T / 2 - c) / 2
        bend = T / 2 - L2
        rr = (y_low - y_up) / 2
        o.append(f'<path d="M {X(0)} {y_low} L {X(bend)} {y_low} A {rr} {rr} 0 0 0 {X(bend)} {y_up} L {X(c)} {y_up}" class="chainpath"/>')
        # carriage: wheels on the bottom flange, wall plate, deck under the beam
        for dz in (-55, 55):
            o.append(f'<circle cx="{X(c + dz)}" cy="{y_bf - 12}" r="12" class="wheelc"/>')
        o.append(f'<rect x="{X(c - 90)}" y="{y_bf - 34}" width="{180 * s}" height="56" class="carriage"/>')
        o.append(f'<rect x="{X(c - 72)}" y="{y_bf + 14}" width="{144 * s}" height="8" class="deckr"/>')
        o.append(f'<line x1="{X(c)}" y1="{y_bf - 34}" x2="{X(c)}" y2="{y_up}" class="bracketline"/>')
        if i == 0:
            o.append(f'<text x="{X(400)}" y="{y_tf + 18}" class="small" text-anchor="start">top flange</text>')
            o.append(f'<text x="{X(400)}" y="{(y_tf + y_bf) / 2 - 8}" class="small" text-anchor="start">inside the beam, beside the web</text>')
            o.append(f'<text x="{X(400)}" y="{y_bf + 20}" class="small" text-anchor="start">bottom flange: wheels and chain trough sit on it</text>')
            o.append(f'<text x="{xa + 18}" y="{y_bf + 40}" class="small" text-anchor="start">pole, outlet</text>')
    yl = 20 + 3 * row_h + 4
    items = [("chainpath", "chain (on the flange, in the trough)"), ("feed", "fixed cable from the outlet"),
             ("shelf", "shelf for the upper run"), ("fixed", "chain anchor, mid-beam")]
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
    "Motor side (decided): belt, pulley, two idlers, motor on the mount. Unchanged by this proposal.",
    "Chain side: the space between the web and the wheels on the other side, empty today.",
    "Motor and pulley at belt height. The idlers sit behind and in front of the pulley (dashed).",
    "Chain trough, a printed U-channel sitting on the flange against the web. Its floor clears the fillet.",
    "Chain, two layers: the lower run lies in the trough, and the upper run slides on top of it.",
    "Chain bracket (dashed): bolts to the wall's upper holes like the motor mount, reaches in between the two wheels, and holds the chain's moving end.",
    "Wheels. In this view they look like they overlap the bracket, but the bracket sits between them along the beam.",
    "Deck (unchanged).",
    "Tray (size to redo for wall power; no battery bay).",
]


def main():
    page = f"""<title>Gantry Cable Chain</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
/* Layout: one column of to-scale drawings, each with numbered or plain notes beneath. Matches the Phase 2 pages. */
:root{{--bg:#f3f5f6;--panel:#ffffff;--ink:#1d262c;--muted:#566570;--line:#d3dade;--steel:#8a98a3;--accent:#b8502a;--wheel:#a9b2b8;--wall:#62a3cc;--deck:#c9613c;--tray:#c9b458;--mount:#3f74a8;--motor:#4a4f55;--belt:#c0392b;--chain:#2d7a4f;--trough:#d8a64a;--feed:#b8502a;
--display:"Barlow Condensed","Arial Narrow",sans-serif;--body:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#14191d;--panel:#1d242a;--ink:#e6ebee;--muted:#9aa8b2;--line:#323d45;--steel:#6d7b86;--accent:#e57f55;--wheel:#8b959c;--wall:#4a8ab3;--deck:#c66a48;--tray:#bfa94e;--mount:#5b92c8;--motor:#9aa3ab;--belt:#e8665a;--chain:#62c08b;--trough:#dcae4b;--feed:#e57f55;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#14191d;--panel:#1d242a;--ink:#e6ebee;--muted:#9aa8b2;--line:#323d45;--steel:#6d7b86;--accent:#e57f55;--wheel:#8b959c;--wall:#4a8ab3;--deck:#c66a48;--tray:#bfa94e;--mount:#5b92c8;--motor:#9aa3ab;--belt:#e8665a;--chain:#62c08b;--trough:#dcae4b;--feed:#e57f55;color-scheme:dark}}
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
.tray{{fill:none;stroke:var(--tray);stroke-width:1.5;stroke-dasharray:6 4}}
.mount{{fill:var(--mount)}}
.ghost{{opacity:.45}}
.bracket{{fill:var(--chain);stroke:var(--chain);stroke-dasharray:4 3}}
.motor{{fill:var(--motor)}}
.pulley{{fill:var(--accent)}}
.idler{{fill:none;stroke:var(--accent);stroke-width:1.2;stroke-dasharray:3 2}}
.belt{{fill:var(--belt)}}
.trough{{fill:var(--trough)}}
.chain{{fill:var(--chain);opacity:.9}}
.callout{{fill:var(--panel);stroke:var(--ink);stroke-width:1.3}}
.diagram text{{fill:var(--ink);font-family:var(--body)}}
.cnum{{font:600 13px var(--mono)}}
.lab{{font-size:13px}}
.small{{font-size:12px;fill:var(--muted)}}
.dim{{font:600 13px var(--mono)}}
.dimline{{stroke:var(--ink);stroke-width:1.2}}
.arrow{{fill:var(--ink)}}
.beamline{{stroke:var(--steel);stroke-width:7}}
.troughline{{stroke:var(--trough);stroke-width:3}}
.shelf{{stroke:var(--trough);stroke-width:3;stroke-dasharray:8 4}}
.feed{{fill:none;stroke:var(--feed);stroke-width:2}}
.pole{{fill:var(--steel)}}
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
<p class="eyebrow">Gantry · wall power · concept, 2026-11-16</p>
<h1>Gantry Cable Chain</h1>
<p class="sum">Where a cable chain would run, and why it stays clear of the wheels. Drawn to scale from the model's numbers. The trough, chain and bracket are a sketch, not modeled or clash-checked yet.</p>
</header>

<section>
<h2>1. Looking along the beam</h2>
<p>The motor and belt use one side of the web. The chain would use the other side, which is empty today.</p>
<div class="fig">{end_view()}</div>
<ol class="notes">{"".join(f"<li>{c}</li>" for c in CALLOUTS)}</ol>
</section>

<section>
<h2>2. The tight spot</h2>
<p>Close-up of the chain side. The chain and its trough fit between the web and where the wheel starts. That leaves about 4.6 mm, based on nominal numbers, so the measuring trip will check it.</p>
<div class="fig zoomwrap">{zoom_view()}</div>
<ul class="plain">
<li>The trough floor sits above the fillet (the curve where web meets flange), about 20 mm above the flange bottom.</li>
<li>The wheel only touches the flange from 24.8 mm out from the web centerline. Nothing on the wheel reaches further in.</li>
<li>Fallback if it's tighter than drawn: a 5 x 5 mm chain, about 3 mm narrower.</li>
</ul>
</section>

<section>
<h2>3. How the chain folds as the carriage moves</h2>
<p>Seen from the side, with the whole beam drawn. The chain is in the same place as in drawing 1: inside the beam, on the bottom flange beside the web. It's anchored at mid-beam, its other end rides with the carriage, and it folds back on itself, so it's always two layers lying in the trough. Nothing hangs below the beam.</p>
<div class="fig scroll">{side_view()}</div>
<ul class="plain">
<li>Pole end: the chain is all upper run, stretched 1.4 m from the middle. On this half the upper run rests on a shelf in the trough, because a small chain can't hold itself up over that distance.</li>
<li>Far end: the chain is all lower run, lying flat in the trough with the fold at the carriage.</li>
<li>The fixed cable from the outlet at the pole runs along the trough floor under the shelf to the anchor at mid-beam. It never moves.</li>
<li>About 1.6 m of chain and 2.9 m of trough. The trough clips onto the flange in sections, with no drilling.</li>
</ul>
</section>
</div>
"""
    OUT.write_text(page)
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size / 1000:.0f} kB")


if __name__ == "__main__":
    main()
