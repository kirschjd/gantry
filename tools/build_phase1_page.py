#!/usr/bin/env python3
"""Build the Phase 1 review page and the written measuring procedure.

Inputs: review/phase1/scad_inventory_2026-11-06.json, build/equivalence/results.json
(run tools/check_equivalence.py first), and build/views/ (run tools/render_views.sh first).
Outputs: build/phase1/page.html and docs/procedures/phase1_measure.md.

The measuring items live here, once, and generate both outputs. Model values come from
the inventory, so the sheet can't drift from the SCAD.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INV = json.loads((ROOT / "review/phase1/scad_inventory_2026-11-06.json").read_text())
EQ = json.loads((ROOT / "build/equivalence/results.json").read_text())
OUT = ROOT / "build/phase1"
PROC = ROOT / "docs/procedures/phase1_measure.md"


def v(file, name):
    return next(float(r["value"]) for r in INV if r["file"] == file and r["name"] == name)


P, B, C = "gantry_params", "s8_beam", "petg_carriage"
wall_t = v(C, "petg_plate_t")
plate_x, plate_bot = v(P, "plate_x"), v(P, "plate_bot")
outside = 2 * (plate_x + wall_t)
stud_left = v(P, "stud_len") - wall_t - 13.3  # washer 2.5 + nut 10.8, from petg_carriage.scad


def fmt(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


# code, kind (num|text|photo), label, model value in mm or None, hint
GROUPS = [
    ("A", "Carriage on the beam", "The as-built record. This is where differences from the model show up.", [
        ("A1", "photo", "Photos: both walls, the underside, and one close-up of a wheel", None, "Send these in chat."),
        ("A2", "text", "Does it roll the full length? Any tight spots?", None, "Push it by hand, end to end. Note where it binds."),
        ("A3", "num", "Gap, rim inner face to flange tip", v(P, "rim_clr"), "Both sides. Note it if they differ."),
        ("A4", "num", "Wall thickness", wall_t, ""),
        ("A5", "num", "Axle spacing, center to center", v(P, "wheelbase"), "Along the beam."),
        ("A6", "num", "Overall width, outside of wall to outside of wall", outside, ""),
        ("A7", "num", "Gap, deck wall top to beam underside", v(C, "beam_clear"), ""),
        ("A8", "num", "Deck underside below the flange bottom", -plate_bot, ""),
        ("A9", "num", "Stud sticking out past the nut", stud_left, ""),
        ("A10", "text", "Which wall holes did you ream to 6.4 mm?", None, "All 8, or only the 5 in the lower row the deck uses? Printed size is 5.6 mm."),
        ("A11", "text", "Anything else changed to make it fit?", None, "Washers, shims, filing, extra bolts. One sentence each is fine."),
    ]),
    ("B", "Wheels", "Three values are still vendor numbers. A second wheel also checks your one-wheel readings.", [
        ("B1", "num", "Rim outer diameter", v(P, "rim_d"), "Vendor value."),
        ("B2", "num", "Tread diameter at the rim end", v(P, "tread_d_big"), "Vendor value."),
        ("B3", "text", "Stud thread size", None, "Modeled as M12, which is assumed. Does an M12 nut fit?"),
        ("B4", "num", "Tread diameter at the small end, second wheel", v(P, "tread_d_sml"), "This value sets the axle height."),
        ("B5", "num", "Hub hex across flats", None, "Optional. Only needed for an anti-spin pocket."),
    ]),
    ("C", "Beam and basement", "Sets travel, motor placement, and power routing.", [
        ("C1", "num", "Flange width", v(B, "flange_width"), "Take it near both ends. Note it if they differ."),
        ("C2", "num", "Flange tip thickness", v(B, "tip_thick"), ""),
        ("C3", "num", "Web thickness", v(B, "web_thick"), "Book value. Only if a beam end is reachable."),
        ("C4", "num", "Usable travel for the carriage center", None, "Roll to each end and mark the center. About 3000 mm expected. A belt anchor note in the SCAD assumed 2400."),
        ("C5", "num", "Floor to flange bottom", None, ""),
        ("C6", "text", "Beam slope along its length", None, "Phone level on the flange, degrees and which way it falls. Sets whether the carriage drifts with the motor off."),
        ("C7", "photo", "Photos: each beam end, including what's around it", None, "Walls, posts, ducts, and room for a motor or clamp."),
        ("C8", "text", "Anything crossing or touching the flange track?", None, "Hangers, clamps, splices, paint runs, rust, with rough distance from one end."),
        ("C9", "text", "Nearest outlet to each end", None, "Rough distance is fine."),
        ("C10", "text", "Wi-Fi at each end and the middle", None, "Bars, or dBm if your phone shows it."),
    ]),
    ("D", "Parts on hand", "Decides how little you need to buy. Do this wherever the parts are stored.", [
        ("D1", "photo", "Photo: the old Elegoo printer, or what's left of it", None, "It may already have switches, belts, pulleys, a supply, and cables."),
        ("D2", "text", "Printer model", None, ""),
        ("D3", "photo", "Photo: stepper motor label", None, "How many do you have?"),
        ("D4", "photo", "Photo: belts and pulleys beside a ruler", None, ""),
        ("D5", "num", "Belt width", v(P, "belt_w"), "The SCAD assumes 9 mm. The plan guessed 6 mm."),
        ("D6", "text", "Longest belt you have, and how many", None, "Fixed motor needs about 6 m. Omega needs about 3 m."),
        ("D7", "text", "Pulleys and idlers: teeth and bore", None, ""),
        ("D8", "photo", "Photo: power supply labels", None, "12 V or 24 V, and amps."),
        ("D9", "text", "Controller boards, drivers, limit switches, wire", None, "Include any ESP32. A photo in chat is fine."),
    ]),
]

FINDINGS = [
    ("Printed walls differ from the source",
     "The walls have 5.6 mm holes reamed to 6.4. The source now models 6.7. Their record goes in as an as-built change. The sheet asks which holes you reamed, because the motor mount uses the upper row."),
    ("Belt width conflict",
     "The SCAD assumes a 9 mm belt, and the idlers are sized for it. The plan guessed 6 mm on hand. Sheet item D5 settles this."),
    ("Unprinted parts still use M5",
     "<code>motor_mount</code>, <code>belt_anchor</code>, and <code>side_plate</code> are M5, but your hardware is M6. The redesign can absorb this."),
    ("Hand-synced values",
     "Five beam values lived in both <code>s8_beam</code> and <code>gantry_params</code>, kept in sync by a comment. The migration removed this."),
    ("Numbers hidden in geometry",
     "A variable inventory can't see inline numbers. Examples are the 11 mm hub radius in <code>wheel</code>, the 0.3 in <code>hex_comp_ok</code>, and the hard-coded 8 in <code>motor_mount</code> that should be <code>up_row_y</code>. The ones in printed parts are now named values. The rest wait for the redesign."),
    ("Misleading heading",
     "<code>plate_top</code> and the hole rows sit under &ldquo;derived, do not edit&rdquo;, but they're design choices. They're classified as inputs."),
    ("Motor mount export warning",
     "It exports as a possibly invalid mesh. It has never been printed, so I left it for the redesign."),
]

DECISIONS_DONE = [
    ("Migrate only the printed chain now",
     "Move <code>gantry_params</code>, <code>s8_beam</code>, <code>wheel</code>, and <code>petg_carriage</code>: 59 values. Leave the belt, motor mount, anchor, and aluminum plate in SCAD until the Phase 2 design. Those files may be redesigned, so migrating them now could be wasted work."),
    ("Compute derived values in Python",
     "The generator computes values like <code>axle_y</code> and writes them to <code>params.scad</code>. The Python checks then use the same numbers, with no second copy of the formulas. The cost is that SCAD files no longer show the formula in place."),
    ("Treat vendor-tagged values as nominal",
     "You said the params are what you measured, but <code>rim_d</code>, <code>tread_d_big</code>, and <code>stud_d</code> are tagged vendor or assumed. I'd record them as nominal until sheet items B1 to B3 confirm them, with no change to the geometry."),
]


def section_svg():
    """End view from the real model values. Callouts match the sheet codes."""
    half_bf = v(P, "half_bf"); tip = v(P, "tip_thick"); slope = v(P, "flange_slope"); half_tw = v(P, "half_tw")
    x_inner = v(P, "x_inner"); x_rim = v(P, "x_rim"); axle = v(P, "axle_y"); rim_w = v(P, "rim_w")
    r_s, r_b, r_r = v(P, "tread_d_sml") / 2, v(P, "tread_d_big") / 2, v(P, "rim_d") / 2
    boss = v(P, "hub_boss_w"); stud_r = v(P, "stud_d") / 2; stud_len = v(P, "stud_len")
    top = v(P, "plate_top"); wt = v(C, "wall_t"); dt = v(C, "deck_t"); x1 = v(C, "deck_x1"); wtop = v(C, "wall_top")
    fy = lambda x: tip + (half_bf - x) * slope
    Y = lambda y: -y
    def poly(pts, cls):
        d = " ".join(f"{fmt(x)},{fmt(Y(y))}" for x, y in pts)
        return f'<polygon class="{cls}" points="{d}"/>'
    def rect(x0, y0, x1_, y1_, cls):
        return poly([(x0, y0), (x1_, y0), (x1_, y1_), (x0, y1_)], cls)
    parts = []
    for s in (1, -1):
        parts.append(poly([(s * half_tw, 62), (s * half_tw, fy(half_tw)), (s * half_bf, tip), (s * half_bf, 0), (0, 0), (0, 62)], "steel"))
        parts.append(poly([(s * x_inner, axle - r_s), (s * x_rim, axle - r_b), (s * x_rim, axle + r_b), (s * x_inner, axle + r_s)], "wheel"))
        parts.append(rect(s * x_rim, axle - r_r, s * (x_rim + rim_w), axle + r_r, "wheel"))
        parts.append(rect(s * (x_rim + rim_w), axle - 11, s * plate_x, axle + 11, "wheel"))
        parts.append(rect(s * plate_x, axle - stud_r, s * (plate_x + stud_len), axle + stud_r, "stud"))
        parts.append(rect(s * plate_x, plate_bot, s * (plate_x + wall_t), top, "wall"))
        parts.append(rect(s * (x1 - wt), plate_bot, s * x1, wtop, "deck"))
    parts.append(rect(-x1, plate_bot, x1, plate_bot + dt, "deck"))
    def call(code, x, y, tx, ty):
        return (f'<line class="lead" x1="{fmt(x)}" y1="{fmt(Y(y))}" x2="{fmt(tx)}" y2="{fmt(Y(ty))}"/>'
                f'<circle class="tag" cx="{fmt(tx)}" cy="{fmt(Y(ty))}" r="6.2"/>'
                f'<text class="tagt" x="{fmt(tx)}" y="{fmt(Y(ty) + 1.8)}" text-anchor="middle">{code}</text>')
    def span_h(x0, x_1, y, code):
        return (f'<line class="dim" x1="{fmt(x0)}" y1="{fmt(Y(y))}" x2="{fmt(x_1)}" y2="{fmt(Y(y))}"/>'
                f'<line class="dim" x1="{fmt(x0)}" y1="{fmt(Y(y) - 2)}" x2="{fmt(x0)}" y2="{fmt(Y(y) + 2)}"/>'
                f'<line class="dim" x1="{fmt(x_1)}" y1="{fmt(Y(y) - 2)}" x2="{fmt(x_1)}" y2="{fmt(Y(y) + 2)}"/>'
                + call(code, 0, y, 0, y))
    parts += [
        call("A3", (half_bf + x_rim) / 2, 3.5, 36, -13),
        call("A7", half_bf + 2, -1.5, 90, -6),
        call("A4", plate_x + wall_t / 2, top - 3, 88, 50),
        call("B1", x_rim + rim_w / 2, axle + r_r - 1, 62, 58),
        call("B2", x_rim - 2, axle + r_b - 1, 40, 56),
        call("B3", plate_x + stud_len - 3, axle, 104, 40),
        call("A9", plate_x + stud_len - 12, axle - stud_r, 104, 14),
        call("C2", -half_bf + 2, 3, -34, -11),
        call("C3", -half_tw, 45, -28, 50),
        call("A8", -80, -11.75, -96, -11.75),
    ]
    parts.append('<line class="dim" x1="-80" y1="0" x2="-80" y2="23.5"/><line class="dim" x1="-84" y1="0" x2="-52" y2="0"/><line class="dim" x1="-84" y1="23.5" x2="-64" y2="23.5"/>')
    parts.append(span_h(-outside / 2, outside / 2, plate_bot - 8, "A6"))
    return ('<svg class="section" viewBox="-112 -70 224 112" role="img" '
            'aria-label="End view of the carriage on the beam, with sheet codes marking where to measure">'
            + "".join(parts) + "</svg>")


def write_procedure():
    lines = [
        "# Procedure: Phase 1 measuring session", "",
        "Generated by `tools/build_phase1_page.py`. Don't edit by hand.", "",
        "**Goal:** capture the real carriage, beam, and parts on hand, so the model describes what exists.",
        "", "**Mode:** practical experiment", "",
        "**Parts/tools:** calipers, tape measure, phone (level app, camera, this sheet), ruler for photos, M12 nut.",
        "", "**Safety:** nothing is powered. Use a stable step for the overhead work. Keep fingers clear of the wheels when rolling.",
        "", "**Time estimate:** about 40 minutes, in one trip. Group D can happen wherever the parts are stored.", "",
        "**Pass criteria:** every item has a value or a note that it couldn't be reached. Optional items may be blank.",
        "", "**Record:** type values on the page's Measure tab, where Claude can read them. Send photos in chat. Claude writes differences from the model to `params/assembly.json`.", "",
        "## Steps", "",
    ]
    for g, title, why, items in GROUPS:
        lines += [f"### {g}. {title}", "", why, ""]
        for code, kind, label, model, hint in items:
            m = f" (model: {fmt(model)} mm)" if model is not None else ""
            h = f" {hint}" if hint else ""
            lines.append(f"- [ ] **{code}** {label}{m}.{h}".replace("?.", "?"))
        lines.append("")
    PROC.parent.mkdir(parents=True, exist_ok=True)
    PROC.write_text("\n".join(lines))


def inventory_html():
    order = ["gantry_params", "s8_beam", "wheel", "petg_carriage", "side_plate", "motor_mount", "belt_anchor"]
    out = []
    for f in order:
        rows = [r for r in INV if r["file"] == f]
        counts = {"input": 0, "derived": 0, "helper": 0}
        for r in rows:
            counts[r["class"]] += 1
        trs = []
        for r in rows:
            trs.append(
                f'<tr class="s-{r["scope"]}"><td class="n">{html.escape(r["name"])}</td>'
                f'<td class="num">{html.escape(r["value"][:34])}</td>'
                f'<td><span class="pill c-{r["class"]}">{r["class"]}</span></td>'
                f'<td>{r["scope"]}</td><td>{r["source"]}</td>'
                f'<td class="note">{html.escape(r["note"])}</td></tr>')
        migrate = sum(1 for r in rows if r["scope"] == "now")
        status = f"{migrate} moved" if migrate else "stays for now"
        out.append(
            f'<details{" open" if f == "gantry_params" else ""}><summary><code>{f}</code>'
            f'<span class="sum">{len(rows)} variables, {status}</span></summary>'
            '<div class="scroll"><table><thead><tr><th>Name</th><th>Value</th><th>Class</th><th>When</th>'
            f'<th>Source</th><th>Note</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div></details>')
    return "".join(out)


def items_html():
    out = []
    for g, title, why, items in GROUPS:
        rows = []
        for code, kind, label, model, hint in items:
            m = f'<span class="model">Model {fmt(model)} mm</span>' if model is not None else ""
            h = f'<p class="hint">{html.escape(hint)}</p>' if hint else ""
            field_id = f"m-{code}"
            if kind == "photo":
                ctl = f'<label class="sent"><input type="checkbox" id="{field_id}" data-code="{code}"> Sent in chat</label>'
            elif kind == "num":
                ctl = f'<input id="{field_id}" data-code="{code}" type="text" inputmode="decimal" autocomplete="off" placeholder="mm, or a note">'
            else:
                ctl = f'<input id="{field_id}" data-code="{code}" type="text" autocomplete="off" placeholder="Short answer">'
            rows.append(
                f'<li class="item" data-item="{code}"><div class="lab"><span class="code">{code}</span>'
                f'<label for="{field_id}">{html.escape(label)}</label></div>{m}{h}{ctl}</li>')
        out.append(f'<section class="group"><h3>{g}. {title}</h3><p class="why">{why}</p><ul>{"".join(rows)}</ul></section>')
    return "".join(out)


CSS = """
/* Layout: one narrow reading column, two tabs. Built for a phone held in one hand. */
:root{--bg:#f3f5f6;--panel:#ffffff;--ink:#1d262c;--muted:#566570;--line:#d3dade;--steel:#5a6b78;--accent:#b8502a;--accent-ink:#ffffff;--good:#2d7a4f;--warn:#a06800;--wheel:#a9b2b8;--wall:#62a3cc;--deck:#c9613c;--stud:#55606a;
--display:"Barlow Condensed","Arial Narrow",sans-serif;--body:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#14191d;--panel:#1d242a;--ink:#e6ebee;--muted:#9aa8b2;--line:#323d45;--steel:#7b8d9a;--accent:#e57f55;--accent-ink:#1b1009;--good:#62c08b;--warn:#dcae4b;--wheel:#8b959c;--wall:#4a8ab3;--deck:#c66a48;--stud:#a2adb5;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#14191d;--panel:#1d242a;--ink:#e6ebee;--muted:#9aa8b2;--line:#323d45;--steel:#7b8d9a;--accent:#e57f55;--accent-ink:#1b1009;--good:#62c08b;--warn:#dcae4b;--wheel:#8b959c;--wall:#4a8ab3;--deck:#c66a48;--stud:#a2adb5;color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:15px/1.5 var(--body)}
.wrap{max-width:760px;margin:0 auto;padding-block:20px 72px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
h1{font:600 2.1rem/1.1 var(--display);letter-spacing:.01em;margin:0;text-wrap:balance}
h2{font:600 1.5rem/1.2 var(--display);margin:32px 0 8px;text-wrap:balance}
h3{font:600 1.25rem/1.2 var(--display);margin:0 0 2px}
p{margin:0 0 10px;max-width:65ch}
.sub{color:var(--muted);margin-top:6px}
code{font:.88em var(--mono)}
.tabs{display:flex;gap:6px;margin:18px 0 0;border-bottom:1px solid var(--line)}
.tabs a{font:600 1.1rem var(--display);color:var(--muted);text-decoration:none;padding:8px 14px;border-bottom:3px solid transparent;margin-bottom:-1px}
.tabs a[aria-current="page"]{color:var(--ink);border-bottom-color:var(--accent)}
a:focus-visible,summary:focus-visible,button:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.ask{display:grid;gap:10px;margin:0;padding:0;list-style:none}
.ask li{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:12px 14px}
.ask b{display:block;font:600 1.15rem var(--display)}
.ask p{margin:2px 0 0}
.finds{margin:0;padding:0;list-style:none}
.finds li{padding:10px 0;border-top:1px solid var(--line)}
.finds b{display:block}
.finds p{margin:0;color:var(--muted)}
.views{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.views figure:first-child{grid-column:1/-1}
.views figure{margin:0;background:#f8f8f8;border:1px solid var(--line);border-radius:4px;overflow:hidden}
.views figcaption{font:.78rem var(--mono);color:#40505b;padding:2px 8px 6px}
.views img{display:block;width:100%;height:auto}
details{border-top:1px solid var(--line)}
summary{cursor:pointer;padding:10px 0;display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline}
.sum{color:var(--muted);font-size:.86rem}
.scroll{overflow-x:auto;margin-bottom:12px}
table{border-collapse:collapse;font-size:.84rem;min-width:640px;width:100%}
th{font-weight:600;text-align:left;color:var(--muted);border-bottom:1px solid var(--line);padding:4px 8px 4px 0}
td{padding:5px 8px 5px 0;border-bottom:1px solid var(--line);vertical-align:top}
.n,.num{font-family:var(--mono);font-variant-numeric:tabular-nums;white-space:nowrap}
.note{color:var(--muted);min-width:220px}
tr.s-later .n,tr.s-stay .n{color:var(--muted)}
.pill{font-size:.76rem;padding:0 6px;border-radius:3px;border:1px solid currentColor}
.c-input{color:var(--accent)}.c-derived{color:var(--steel)}.c-helper{color:var(--muted)}
.proc{display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 12px;margin:0;font-size:.92rem}
.proc dt{color:var(--muted)}.proc dd{margin:0}
.section{display:block;width:100%;height:auto;margin:12px 0 4px;background:var(--panel);border:1px solid var(--line);border-radius:4px}
.steel{fill:var(--steel)}.wheel{fill:var(--wheel)}.wall{fill:var(--wall)}.deck{fill:var(--deck)}.stud{fill:var(--stud)}
.lead,.dim{stroke:var(--ink);stroke-width:.5;fill:none}
.tag{fill:var(--accent)}
.tagt{fill:var(--accent-ink);font:600 5px var(--mono)}
.bar{position:sticky;top:env(safe-area-inset-top,0px);z-index:5;background:var(--bg);padding:10px 0;display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;justify-content:space-between;border-bottom:1px solid var(--line);margin-top:16px}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:10;background:var(--bg)}
#progress{font-variant-numeric:tabular-nums;font-weight:600}
#save{font-size:.84rem;color:var(--muted)}
#save.ok{color:var(--good)}#save.warn{color:var(--warn)}
button{font:600 .9rem var(--body);background:var(--accent);color:var(--accent-ink);border:0;border-radius:4px;padding:8px 12px;cursor:pointer}
.group{margin-top:24px}
.why{color:var(--muted);margin-bottom:6px}
.group ul{list-style:none;margin:0;padding:0}
.item{padding:12px 0;border-top:1px solid var(--line);display:grid;gap:5px}
.lab{display:flex;gap:10px;align-items:baseline}
.lab label{font-weight:500}
.code{font:600 .82rem var(--mono);color:var(--accent);min-width:2.4em}
.model{font:.82rem var(--mono);color:var(--muted)}
.hint{font-size:.86rem;color:var(--muted);margin:0}
.item input[type=text]{width:100%;font:16px var(--body);color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:4px;padding:9px 10px}
.item.done .code{color:var(--good)}
.sent{display:flex;gap:8px;align-items:center;min-height:32px}
.sent input{width:20px;height:20px;accent-color:var(--accent)}
#fallback{width:100%;min-height:140px;font:13px var(--mono);margin-top:8px;background:var(--panel);color:var(--ink);border:1px solid var(--line)}
"""

JS = """
const KEY='gantry-phase1-measure';
const LABELS=__LABELS__;
const fields=[...document.querySelectorAll('[data-code]')];
const byCode=Object.fromEntries(fields.map(f=>[f.dataset.code,f]));
const state={};
let db=null;
const saveEl=document.getElementById('save');
function setSave(t,c){saveEl.textContent=t;saveEl.className=c||''}
function readLocal(){try{return JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){return{}}}
function writeLocal(){try{localStorage.setItem(KEY,JSON.stringify(state))}catch(e){}}
function paint(code){const f=byCode[code];if(!f)return;const v=state[code];
  if(f.type==='checkbox'){f.checked=v===true}else if(document.activeElement!==f){f.value=v==null?'':String(v)}
  f.closest('.item').classList.toggle('done',v===true||(typeof v==='string'&&v.trim()!==''))}
function progress(){const n=fields.filter(f=>{const v=state[f.dataset.code];return v===true||(typeof v==='string'&&v.trim()!=='')}).length;
  document.getElementById('progress').textContent=n+' of '+fields.length+' done'}
function hasValue(v){return v===true||(typeof v==='string'&&v.trim()!=='')}
async function push(code){writeLocal();
  if(!db){setSave('Saved on this phone only. Use Copy results when done.','warn');return}
  try{const d=db.doc('measurements/'+code);
    if(hasValue(state[code])){await d.set({code,label:LABELS[code],value:state[code],updated:new Date().toISOString()})}else{await d.delete()}
    setSave('Saved. Claude can read this.','ok')}
  catch(e){setSave('Saved on this phone only. It will retry on your next change.','warn');pending.add(code)}}
const pending=new Set();
async function flush(){for(const c of [...pending]){pending.delete(c);await push(c)}}
fields.forEach(f=>{
  const code=f.dataset.code;
  const ev=f.type==='checkbox'?'change':'input';
  f.addEventListener(ev,()=>{state[code]=f.type==='checkbox'?f.checked:f.value;writeLocal();progress();
    f.closest('.item').classList.toggle('done',hasValue(state[code]));
    if(f.type==='checkbox'){flush();push(code)}});
  if(f.type!=='checkbox')f.addEventListener('change',()=>{flush();push(code)});
});
document.getElementById('copy').addEventListener('click',async()=>{
  const text=Object.keys(LABELS).filter(c=>hasValue(state[c])).map(c=>c+' '+LABELS[c]+': '+(state[c]===true?'sent':state[c])).join('\\n')||'Nothing entered yet.';
  const box=document.getElementById('fallback');
  try{await navigator.clipboard.writeText(text);setSave('Copied. Paste it into chat.','ok');box.hidden=true}
  catch(e){box.hidden=false;box.value=text;box.select();setSave('Select the text below and copy it.','warn')}
});
function show(){const m=location.hash==='#measure'?'measure':'review';
  document.getElementById('review').hidden=m!=='review';document.getElementById('measure').hidden=m!=='measure';
  document.querySelectorAll('.tabs a').forEach(a=>{if(a.getAttribute('href')==='#'+m)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')})}
window.addEventListener('hashchange',show);show();
Object.assign(state,readLocal());Object.keys(state).forEach(paint);progress();
setSave('Connecting…');
(async()=>{
  try{db=window.claude&&await window.claude.use('db')}catch(e){db=null}
  if(!db){setSave('Saved on this phone only. Use Copy results when done.','warn');return}
  const timer=setTimeout(()=>setSave('Slow connection. Values stay on this phone until it returns.','warn'),10000);
  try{const snap=await db.collection('measurements').get();clearTimeout(timer);
    const remote={};snap.docs.forEach(d=>{const x=d.data();if(x)remote[d.id]=x.value});
    Object.assign(state,remote);
    Object.keys(readLocal()).forEach(c=>{if(!(c in remote)&&hasValue(readLocal()[c]))pending.add(c)});
    Object.keys(state).forEach(paint);progress();writeLocal();await flush();setSave('Connected. Values save as you go.','ok')}
  catch(e){clearTimeout(timer);setSave('Saved on this phone only. Use Copy results when done.','warn')}
})();
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    write_procedure()
    labels = {c: l for _, _, _, items in GROUPS for c, _, l, _, _ in items}
    views = [("iso", "iso"), ("under", "from below"), ("end", "along the beam"), ("side", "side"), ("top", "top")]
    figs = "".join(f'<figure><img src="views/{n}.png" alt="Carriage on the beam, {c} view" loading="lazy" width="1200" height="800"><figcaption>{c}</figcaption></figure>' for n, c in views)
    finds = "".join(f"<li><b>{t}</b><p>{d}</p></li>" for t, d in FINDINGS)
    asks = "".join(f"<li><b>{t}</b><p>{d}</p></li>" for t, d in DECISIONS_DONE)
    checks = "".join(f'<tr><td class="n">{r["part"]}</td><td>{"Pass" if r["pass"] else "FAIL"}</td><td class="num">{html.escape(r["detail"])}</td></tr>' for r in EQ)
    total = sum(len(g[3]) for g in GROUPS)
    page = f"""<title>Gantry Phase 1</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>{CSS}</style>
<div class="wrap">
<h1>Gantry Phase 1</h1>
<p class="sub">Digitizing the S8 beam carriage. Use the Measure tab at home.</p>
<nav class="tabs" aria-label="Sections"><a href="#review">Review</a><a href="#measure">Measure</a></nav>

<div id="review">
<h2>Migration finished</h2>
<p>The printed parts' numbers now live in JSON, and their geometry didn't change. Nothing needs your review right now. The next step is the measuring trip on the Measure tab.</p>
<h2>Geometry check</h2>
<p>Each part rendered from the new JSON, compared with the reference from before the migration. A pass needs bounding box and every vertex within 0.01 mm, and volume within 0.1%.</p>
<div class="scroll"><table><thead><tr><th>Part</th><th>Result</th><th>Measured difference</th></tr></thead><tbody>{checks}</tbody></table></div>
<h2>Decisions you accepted</h2>
<ol class="ask">{asks}</ol>
<h2>What the inventory found</h2>
<ul class="finds">{finds}</ul>
<h2>Current model</h2>
<p>Rendered from the fixed cameras every later review will use, with your field changes applied. The walls show their reamed 6.4 mm holes.</p>
<div class="views">{figs}</div>
<h2>Every variable, before the migration</h2>
<p>{len(INV)} variables across 7 files. An input is an independent number that moves to JSON. A derived value is computed from inputs. A helper stays in SCAD. <code>now</code> moved in this migration, and <code>later</code> waits for Phase 2.</p>
{inventory_html()}
</div>

<div id="measure" hidden>
<h2>Measuring session</h2>
<dl class="proc">
<dt>Goal</dt><dd>Capture the real carriage, beam, and parts on hand.</dd>
<dt>Time</dt><dd>About 40 minutes, in one trip.</dd>
<dt>Bring</dt><dd>Calipers, tape, phone, ruler for photos, M12 nut.</dd>
<dt>Safety</dt><dd>Nothing is powered. Use a stable step for overhead work, and keep fingers clear of the wheels when rolling.</dd>
<dt>Done when</dt><dd>Every item has a value or a note that you couldn't reach it. B5 is optional.</dd>
</dl>
{section_svg()}
<p class="hint">End view drawn from the model. Tags match the codes below. A5 runs along the beam, so it isn't shown.</p>
<div class="bar"><span id="progress">0 of {total} done</span><span id="save" role="status"></span><button id="copy" type="button">Copy results</button></div>
<textarea id="fallback" hidden aria-label="Results to copy"></textarea>
{items_html()}
</div>
</div>
<script>{JS.replace("__LABELS__", json.dumps(labels))}</script>
"""
    (OUT / "page.html").write_text(page)
    print(f"{OUT / 'page.html'}: {len(page)} bytes, {total} sheet items")


if __name__ == "__main__":
    main()
