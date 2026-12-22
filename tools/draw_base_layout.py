#!/usr/bin/env python3
"""Draw the wiring layout inside the base station box: build/base_layout.svg.

The wires come from params/connections.json and the component positions from
scad/base_station.scad, so the drawing can't disagree with either. Only the routes are
set here. Fails if a wire inside the box has no route. Cut length is the route plus
slack, rounded up to 10 mm; wires to the e-stop get enough extra to lay the lid open.

Also writes build/base_layout.md, the cut list as a table.
"""
import json
import math
from html import escape as E
from pathlib import Path

from scad_inventory import evaluate

ROOT = Path(__file__).resolve().parent.parent
NAMES = ["bx_in", "bx_wall", "uno_at", "uno_w", "uno_h", "uno_usb_b", "drv_at", "drv_size", "est_at", "est_body",
         "est_head_d", "gx_b", "xt_b", "xt_w", "xk_a1", "fuse_at", "fuse_size", "gx16_in"]
SLACK, LID_SLACK = 40, 120
S = 6  # px per mm
BASE_ITEMS = {"psu", "fuse", "estop", "driver", "uno", "gx16_base"}
COLOR = {"power+": "#c62828", "power-": "#222222", "logic": "#1565c0", "motor": "#2e7d32", "estop": "#e07b00"}


def terminals(v):
    """(item, pin) -> (a, b), mm from the inside lower-left corner, looking at the box front."""
    ux, uy = v["uno_at"]
    dx, dy = v["drv_at"]
    n = v["drv_size"]
    ex, ey = v["est_at"]
    fx, fy = v["fuse_at"]
    fl, fh, _ = v["fuse_size"]
    top, bot = ey + v["est_body"][1] / 2 - 4, ey - v["est_body"][1] / 2 + 4
    gx = v["bx_in"][0] - v["gx16_in"]
    t = {
        ("psu", "XT60 +"): (v["xk_a1"] - v["bx_wall"], v["xt_b"] + 3.6),
        ("psu", "XT60 -"): (v["xk_a1"] - v["bx_wall"], v["xt_b"] - 3.6),
        ("fuse", "in"): (fx, fy + fh / 2), ("fuse", "out"): (fx + fl, fy + fh / 2),
        ("estop", "NC1"): (ex - 8, top), ("estop", "NC2"): (ex - 8, bot),
        ("estop", "NO1"): (ex + 8, bot), ("estop", "NO2"): (ex + 8, top),
        # Arduino Uno R3 header positions, from the board's lower-left corner
        **{("uno", p): (ux + x, uy + 50.8) for p, x in {"D9": 39.1, "D8": 41.7, "D7": 45.7, "D2": 58.4}.items()},
        ("uno", "5V"): (ux + 38.1, uy + 2.5), ("uno", "GND"): (ux + 40.6, uy + 2.5),
        ("uno", "GND 2"): (ux + 43.2, uy + 2.5),   # the Uno's second GND pin, for the e-stop
    }
    for i, p in enumerate(["VM", "GND", "A1", "A2", "B1", "B2"]):       # along the top edge
        t["driver", p] = (dx + 5 + i * (n - 10) / 5, dy + n - 4)
    for i, p in enumerate(["GND_IO", "VIO", "EN", "DIR", "STEP"]):      # up the left edge
        t["driver", p] = (dx + 4, dy + 6 + i * 6)
    for i, p in enumerate("1234"):
        t["gx16_base", p] = (gx, v["gx_b"] - 4.5 + 3 * i)
    return t


def routes(t):
    """Points between the two ends of each wire, by connection id."""
    y = {p: t["driver", p][1] for p in ("STEP", "DIR", "EN", "VIO", "GND_IO")}
    top = {p: t["uno", p] for p in ("D9", "D8", "D7", "D2")}
    drv = {p: t["driver", p][0] for p in ("VM", "GND", "A1", "A2", "B1", "B2")}
    gx = t["gx16_base", "1"][0]
    r = {
        "psu_pos": [], "fuse_estop": [(84, t["fuse", "in"][1]), (84, t["estop", "NC1"][1])],
        "psu_neg": [(24, 89.4), (24, 80), (82, 80), (82, 51), (drv["GND"], 51)],
        "estop_vm": [(t["estop", "NC2"][0], 56), (drv["VM"], 56)],
        "logic_vio": [(t["uno", "5V"][0], 6), (82, 6), (82, y["VIO"])],
        "logic_gnd": [(t["uno", "GND"][0], 9), (79, 9), (79, y["GND_IO"])],
        "estop_sense": [(t["estop", "NO1"][0], 59), (78, 59), (78, 68), (top["D2"][0], 68)],
        "estop_sense_gnd": [(125, t["estop", "NO2"][1]), (125, 54), (75, 54), (75, 3), (t["uno", "GND 2"][0], 3)],
    }
    for i, (cid, d, p) in enumerate([("step", "D9", "STEP"), ("dir", "D8", "DIR"), ("enable", "D7", "EN")]):
        lane, x = 72 + 2.5 * (2 - i), 94 - 3 * i
        r[cid] = [(top[d][0], lane), (x, lane), (x, y[p])]
    for i, (cid, p) in enumerate([("drv_a1", "A1"), ("drv_a2", "A2"), ("drv_b1", "B1"), ("drv_b2", "B2")]):
        x = gx - 4 - 2.2 * (3 - i)
        lane = 52 + 2 * (3 - i)
        r[cid] = [(drv[p], lane), (x, lane), (x, t["gx16_base", str(i + 1)][1])]
    return r


def style(c):
    if "estop" in c["id"] and c["kind"] == "signal":
        return "estop"
    if c["kind"] == "motor":
        return "motor"
    if "AWG red" in c.get("wire", ""):
        return "power+"
    return "power-" if "AWG black" in c.get("wire", "") else "logic"


def main():
    v = {k: json.loads(x) for k, x in evaluate(ROOT / "scad/base_station.scad", NAMES).items()}
    missing = set(NAMES) - set(v)
    if missing:
        raise SystemExit(f"base_station.scad has no value for {sorted(missing)}")
    W, H = v["bx_in"]
    conns = json.loads((ROOT / "params/connections.json").read_text())["connections"]
    inside = [c for c in conns if {c["from"]["item"], c["to"]["item"]} <= BASE_ITEMS]
    t = terminals(v)
    r = routes(t)
    if {c["id"] for c in inside} != set(r):
        raise SystemExit(f"Routes and connections.json differ: {sorted({c['id'] for c in inside} ^ set(r))}")

    mx, my = 30, 14  # margins, mm
    X = lambda a: round((a + mx) * S, 1)          # noqa: E731
    Y = lambda b: round((H - b + my) * S, 1)      # noqa: E731
    o = []

    def box(a, b, w, h, fill, label="", dy=0, cls="lab"):
        o.append(f'<rect x="{X(a)}" y="{Y(b + h)}" width="{w * S:.1f}" height="{h * S:.1f}" rx="4" fill="{fill}" stroke="#55606a"/>')
        if label:
            o.append(f'<text x="{X(a + w / 2)}" y="{Y(b + h / 2 + dy)}" text-anchor="middle" class="{cls}">{E(label)}</text>')

    w = v["bx_wall"]
    o.append(f'<rect x="{X(-w)}" y="{Y(H + w)}" width="{(W + 2 * w) * S}" height="{(H + 2 * w) * S}" rx="6" fill="#d9a441"/>')
    o.append(f'<rect x="{X(0)}" y="{Y(H)}" width="{W * S}" height="{H * S}" fill="#fbf7ee"/>')
    box(*v["uno_at"], v["uno_w"], v["uno_h"], "#cfe8e6", "Arduino Uno")
    box(*v["drv_at"], v["drv_size"], v["drv_size"], "#f6d5d8", "TMC2209 board", -8)
    box(*v["fuse_at"], v["fuse_size"][0], v["fuse_size"][1], "#ffd9c4", "3 A fuse", 6)
    ex, ey = v["est_at"]
    eb = v["est_body"]
    box(ex - eb[0] / 2, ey - eb[1] / 2, eb[0], eb[1], "#e7e9eb")
    o.append(f'<circle cx="{X(ex)}" cy="{Y(ey)}" r="{v["est_head_d"] / 2 * S}" fill="none" stroke="#c62828" stroke-width="2" stroke-dasharray="7 5"/>')
    o.append(f'<text x="{X(ex)}" y="{Y(ey) - 4}" text-anchor="middle" class="lab">E-stop</text><text x="{X(ex)}" y="{Y(ey) + 14}" text-anchor="middle" class="pin">on the lid</text>')
    box(-12, v["xt_b"] - v["xt_w"] / 2, v["xk_a1"] - w + 12, v["xt_w"], "#ffe48a")
    box(W - v["gx16_in"], v["gx_b"] - 8, v["gx16_in"] + 15, 16, "#dfe3e6", "GX16")
    box(-7, v["uno_at"][1] + v["uno_usb_b"] - 6, 16, 12, "#d3d7da", "USB", cls="pin")
    for y, a, b in ((v["xt_b"] + 11, "24 V in from", "the PSU (XT60)"), (v["uno_at"][1] + v["uno_usb_b"] + 11, "USB to", "the Mac Mini")):
        o.append(f'<text x="{X(-29)}" y="{Y(y) - 8}" class="lab">{a}</text><text x="{X(-29)}" y="{Y(y) + 9}" class="lab">{b}</text>')
    o.append(f'<text x="{X(W + 5)}" y="{Y(v["gx_b"] + 14)}" class="lab">To the chain,</text><text x="{X(W + 5)}" y="{Y(v["gx_b"] + 14) + 17}" class="lab">pole side</text>')

    rows = []
    for c in inside:
        a = t[c["from"]["item"], c["from"]["pin"]]
        b = t["uno", "GND 2"] if c["id"] == "estop_sense_gnd" else t[c["to"]["item"], c["to"]["pin"]]
        pts = [a, *r[c["id"]], b]
        length = sum(math.dist(p, q) for p, q in zip(pts, pts[1:])) + SLACK
        if "estop" in (c["from"]["item"], c["to"]["item"]):
            length += LID_SLACK
        length = math.ceil(length / 10) * 10
        col = COLOR[style(c)]
        rows.append((c, length, col))
        path = " ".join(f"{X(p[0])},{Y(p[1])}" for p in pts)
        thick = 4 if "18 AWG" in c.get("wire", "") else 2.4
        o.append(f'<polyline points="{path}" fill="none" stroke="#fff" stroke-width="{thick + 2}" stroke-linejoin="round" opacity=".7"/>')
        o.append(f'<polyline points="{path}" fill="none" stroke="{col}" stroke-width="{thick}" stroke-linejoin="round"/>')
        for p in (a, b):
            o.append(f'<circle cx="{X(p[0])}" cy="{Y(p[1])}" r="4" fill="{col}"/>')
    for (item, pin), (a, b) in t.items():
        if item == "uno":
            if pin == "GND 2":
                continue
            up = pin.startswith("D")
            anchor = {"5V": "end", "GND": "start"}.get(pin, "middle")
            o.append(f'<text x="{X(a)}" y="{Y(b - 4.2) if up else Y(b + 2)}" text-anchor="{anchor}" class="tiny">{E(pin)}</text>')
        elif item == "driver" and b > v["drv_at"][1] + v["drv_size"] - 6:
            o.append(f'<text x="{X(a)}" y="{Y(b - 4)}" text-anchor="middle" class="tiny">{E(pin)}</text>')
        elif item == "driver":
            o.append(f'<text x="{X(a + 1.6)}" y="{Y(b - .8)}" class="tiny">{E(pin)}</text>')
        elif item == "estop":
            o.append(f'<text x="{X(a)}" y="{Y(b + 2) if b < v["est_at"][1] else Y(b - 4)}" text-anchor="middle" class="tiny">{E(pin)}</text>')

    y0 = (H + 2 * my) * S + 26
    cw = [150, 190, 190, 130, 130]
    head = ["Wire", "From", "To", "Type", "Cut length"]
    x0 = 20

    def line(y, cells, cls):
        x = x0 + 26
        for s, cwid in zip(cells, cw):
            o.append(f'<text x="{x}" y="{y}" class="{cls}">{E(s)}</text>')
            x += cwid

    line(y0, head, "lab")
    md = ["| Wire | From | To | Type | Cut length |", "|---|---|---|---|---|"]
    for i, (c, length, col) in enumerate(rows, 1):
        y = y0 + 21 * i
        o.append(f'<rect x="{x0}" y="{y - 10}" width="16" height="10" fill="{col}"/>')
        cells = [c["id"], f'{c["from"]["item"]} {c["from"]["pin"]}', f'{c["to"]["item"]} {c["to"]["pin"]}', c["wire"], f"{length} mm"]
        line(y, cells, "cell")
        md.append("| " + " | ".join([f"`{cells[0]}`", *cells[1:]]) + " |")
    width, height = (W + 2 * mx) * S, y0 + 21 * (len(rows) + 1)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">'
           "<style>text{font-family:Arial,Helvetica,sans-serif;fill:#1d262c}.lab{font-size:15px;font-weight:bold}"
           ".cell{font-size:14px}.pin{font-size:12px}.tiny{font-size:10px}</style>"
           f'<rect width="100%" height="100%" fill="#fff"/>{"".join(o)}</svg>')
    out = ROOT / "build/base_layout.svg"
    out.write_text(svg)
    (ROOT / "build/base_layout.md").write_text("\n".join(md) + "\n")
    print(f"build/base_layout.svg, base_layout.md: {len(rows)} wires, {sum(x[1] for x in rows) / 1000:.1f} m in total")


if __name__ == "__main__":
    main()
