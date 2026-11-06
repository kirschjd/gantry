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


P = "gantry_params"


def fmt(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


# code, kind (num|text|photo), label, model value in mm or None, hint
# Each item must change a decision. See "Measuring" in CLAUDE.md before adding one.
GROUPS = [
    ("A", "Carriage", "Whether it works and what you changed. It already sits on the beam, so its dimensions don't need checking.", [
        ("A1", "photo", "Photos: both walls, the underside, and one close-up of a wheel", None, "Send these in chat."),
        ("A2", "text", "Does it roll the full length? Any tight spots?", None, "Push it by hand, end to end. Note where it binds."),
        ("A3", "text", "Which wall holes did you ream to 6.4 mm?", None, "All 8, or only the 5 in the lower row the deck uses? Printed size is 5.6 mm."),
        ("A4", "text", "Anything else changed to make it fit?", None, "Washers, shims, filing, extra bolts. One sentence each is fine."),
        ("A5", "text", "Does an M12 nut fit the wheel stud?", None, "The stud size is assumed, not measured."),
    ]),
    ("B", "Beam and basement", "Sets motor placement and power routing. Rough numbers are fine, because homing finds the exact travel later.", [
        ("B1", "num", "Usable travel for the carriage center", None, "Tape, to the nearest few cm. About 3000 mm expected."),
        ("B2", "num", "Floor to flange bottom", None, "To the nearest few cm."),
        ("B3", "text", "Beam slope along its length", None, "Phone level on the flange, degrees and which way it falls. Sets whether the carriage drifts with the motor off."),
        ("B4", "photo", "Photos: each beam end, including what's around it", None, "Walls, posts, ducts, and room for a motor or clamp."),
        ("B5", "text", "Anything crossing or touching the flange track?", None, "Hangers, clamps, splices, paint runs, rust, with rough distance from one end."),
        ("B6", "text", "Nearest outlet to each end", None, "Rough distance is fine."),
        ("B7", "text", "Wi-Fi at each end and the middle", None, "Bars, or dBm if your phone shows it."),
    ]),
    ("C", "Parts on hand", "Sets what the design can use and how little you need to buy. Do this wherever the parts are stored.", [
        ("C1", "photo", "Photo: the fastener parts list", None, "Phase 2 design waits on this. An order confirmation works too, and you can send that from anywhere."),
        ("C2", "photo", "Photo: the old Elegoo printer, or what's left of it", None, "It may already have switches, belts, pulleys, a supply, and cables."),
        ("C3", "text", "Printer model", None, ""),
        ("C4", "photo", "Photo: stepper motor label", None, "How many do you have?"),
        ("C5", "photo", "Photo: belts and pulleys beside a ruler", None, ""),
        ("C6", "num", "Belt width", v(P, "belt_w"), "Calipers or ruler. The SCAD assumes 9 mm. The plan guessed 6 mm."),
        ("C7", "text", "Longest belt you have, and how many", None, "Fixed motor needs about 6 m. Omega needs about 3 m."),
        ("C8", "text", "Pulleys and idlers: teeth and bore", None, ""),
        ("C9", "photo", "Photo: power supply labels", None, "12 V or 24 V, and amps."),
        ("C10", "text", "Controller boards, drivers, limit switches, wire", None, "Include any ESP32. A photo in chat is fine."),
    ]),
]

FINDINGS = [
    ("Printed walls differ from the source",
     "The walls have 5.6 mm holes reamed to 6.4. The source now models 6.7. Their record goes in as an as-built change. The sheet asks which holes you reamed, because the motor mount uses the upper row."),
    ("Belt width conflict",
     "The SCAD assumes a 9 mm belt, and the idlers are sized for it. The plan guessed 6 mm on hand. Sheet item C6 settles this."),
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
    ("Keep vendor-tagged values as nominal",
     "You said the params are what you measured, but <code>rim_d</code>, <code>tread_d_big</code>, and <code>stud_d</code> are tagged vendor or assumed. They stay nominal, with no change to the geometry. Only the stud gets checked, because nothing yet depends on the other two."),
]


def write_procedure():
    lines = [
        "# Procedure: Phase 1 measuring session", "",
        "Generated by `tools/build_phase1_page.py`. Don't edit by hand.", "",
        "**Goal:** get the facts that change design decisions. Rough is fine unless an item says otherwise.",
        "", "**Mode:** practical experiment", "",
        "**Parts/tools:** tape measure, phone (level app, camera, this sheet), ruler or calipers for the belt, M12 nut.",
        "", "**Safety:** nothing is powered. Use a stable step for the overhead work. Keep fingers clear of the wheels when rolling.",
        "", "**Time estimate:** about 20 minutes, in one trip. Group C can happen wherever the parts are stored.", "",
        "**Pass criteria:** every item has a value or a note that it couldn't be reached.",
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
<dt>Goal</dt><dd>Get the facts that change design decisions. Rough is fine unless an item says otherwise.</dd>
<dt>Time</dt><dd>About 20 minutes, in one trip.</dd>
<dt>Bring</dt><dd>Tape, phone, ruler or calipers for the belt, M12 nut.</dd>
<dt>Safety</dt><dd>Nothing is powered. Use a stable step for overhead work, and keep fingers clear of the wheels when rolling.</dd>
<dt>Done when</dt><dd>Every item has a value or a note that you couldn't reach it.</dd>
</dl>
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
