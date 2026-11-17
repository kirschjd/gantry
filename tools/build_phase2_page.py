#!/usr/bin/env python3
"""Build the Phase 2 mockups page: build/phase2_page.html.

Reads the renders (tools/render_phase2.sh), the check outputs (check_drive.py,
check_power.py), the wiring diagram (build_wiring.py), params/connections.json, and the
Phase 2 sections of docs/OPEN_QUESTIONS.md. Run those first. Publish the HTML as the
Phase 2 mockups artifact (URL in CLAUDE.md).
"""
import base64
import html
import io
import json
import re
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build"
OUT = B / "phase2_page.html"
E = html.escape


def img(name, width=900, alt=""):
    im = Image.open(B / "phase2" / f"{name}.png").convert("RGB")
    im.thumbnail((width, width))
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    data = base64.b64encode(buf.getvalue()).decode()
    return f'<img src="data:image/png;base64,{data}" alt="{E(alt)}" loading="eager">'


def md_inline(s):
    s = E(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", s)


def bullets(section_start):
    q = (ROOT / "docs/OPEN_QUESTIONS.md").read_text()
    a = q.index(section_start)
    b = q.find("\n## ", a + 1)
    body = q[a:b if b > 0 else None]
    items = re.findall(r"^- (.+?)(?=^- |\Z|^\n)", body, re.M | re.S)
    return [md_inline(" ".join(i.split())) for i in items]


def wiring_svg():
    svg = (B / "wiring/wiring.svg").read_text()
    svg = re.sub(r"^<\?xml.*?\?>\s*", "", svg, flags=re.S)
    svg = re.sub(r"<!DOCTYPE.*?>\s*", "", svg, flags=re.S)
    return svg


def pin_table():
    conns = json.loads((ROOT / "params/connections.json").read_text())["connections"]
    rows = []
    for c in conns:
        f, t = c["from"], c["to"]
        rows.append(f'<tr><td><span class="kind k-{c["kind"]}">{c["kind"]}</span></td>'
                    f'<td>{E(f["item"])} <span class="pin">{E(f.get("pin", ""))}</span></td>'
                    f'<td>{E(t["item"])} <span class="pin">{E(t.get("pin", ""))}</span></td>'
                    f'<td class="sum">{E(c.get("note", ""))}</td></tr>')
    return "\n".join(rows)


LAYOUT_SVG = """
<svg viewBox="0 0 1000 300" role="img" aria-labelledby="lay-t" class="diagram">
<title id="lay-t">Beam layout, side view</title>
<!-- schematic: travel to scale (about 0.29 px/mm); the beam past the pole is not -->
<line x1="20" y1="70" x2="980" y2="70" class="beam"/>
<text x="700" y="58" class="lab">S8 beam, bottom flange</text>
<rect x="24" y="38" width="66" height="28" class="basebox"/>
<text x="24" y="28" class="lab">base station, in the beam past the pole</text>
<line x1="90" y1="62" x2="496" y2="62" class="chainl"/>
<text x="300" y="54" class="lab chaint" text-anchor="middle">cable chain, inside the beam on the web</text>
<rect x="104" y="62" width="12" height="20" class="anchor"/>
<rect x="958" y="62" width="12" height="20" class="anchor"/>
<text x="110" y="104" class="lab" text-anchor="middle">anchor</text>
<text x="964" y="104" class="lab" text-anchor="middle">anchor</text>
<line x1="116" y1="78" x2="958" y2="78" class="belt"/>
<text x="540" y="94" class="lab" text-anchor="middle">6 mm GT2 belt, static, about 3050 mm between anchors</text>
<rect x="470" y="70" width="53" height="22" class="carriage"/>
<text x="496" y="116" class="lab" text-anchor="middle">carriage</text>
<line x1="140" y1="150" x2="940" y2="150" class="dim"/>
<line x1="140" y1="142" x2="140" y2="158" class="dim"/>
<line x1="940" y1="142" x2="940" y2="158" class="dim"/>
<text x="540" y="144" class="num" text-anchor="middle">2850 mm travel, carriage center (B1)</text>
<line x1="20" y1="268" x2="980" y2="268" class="floor"/>
<text x="24" y="288" class="lab">floor</text>
<line x1="880" y1="70" x2="880" y2="268" class="dim"/>
<text x="872" y="200" class="num" text-anchor="end">1830 mm to flange (B2)</text>
<line x1="600" y1="92" x2="600" y2="268" class="dim2"/>
<text x="608" y="230" class="num">about 1806 mm under the deck</text>
<line x1="98" y1="74" x2="98" y2="268" class="pole"/>
<text x="106" y="180" class="lab">pole</text>
<rect x="108" y="226" width="30" height="20" class="outlet"/>
<text x="144" y="240" class="lab">outlet, 40 cm from the beam</text>
</svg>
"""

BLOCK_MERMAID = """
flowchart LR
  mini["Mac Mini, 3 ft away"] -- "USB: commands and 5 V" --> uno
  subgraph base["Base station on the pole"]
    psu["24 V supply"] --> fuse["Fuse 3 A"] --> bus["Terminal block"]
    bus --> estop["E-stop NC"] --> drv["TMC2209"]
    uno["Arduino Uno"] -- "STEP, DIR, EN, UART" --> drv
    estop -. "aux NO" .-> uno
  end
  drv -- "GX16, Ethernet cable in the chain" --> mot["42HD4027-02 on the carriage"] --> belt["20T pulley on the 6 mm belt"]
"""

PARTS = [
    ("part_mount", "Motor mount", "Redesigned · not printed",
     ["Pulley band and idlers centered on the belt at 35 mm (<code>belt_h</code>).",
      "Ears bolt to the walls' upper holes: 3x #10-24 x 3/4\" with nuts and washers.",
      "Idler posts: 2x #10-24 x 1\", sized to a 5 mm idler bore. Spacer bosses touch the inner race only.",
      "Ear raised 1.5 mm to clear the deck end walls, and cut clear of the wheel rims. Both were clashes.",
      "Motor screws stay M3 x 8."],
     ["idler bore 5 mm", "idler height 9 mm", "pulley 20T, 16 mm long", "rim diameter 50 mm"]),
    ("part_mount_hw", "Motor mount with hardware", "Ghost hardware",
     ["Motor shaft down, pulley hub up toward the motor.",
      "Belt wraps the far side of the pulley and runs outside both idlers (omega)."], []),
    ("part_anchor", "Belt anchor (x2)", "Redesigned · not printed",
     ["Clamps the bottom flange tip at each beam end. Nothing drilled.",
      "2x 8-32 x 3/4\" clamp screws with captive and jam nuts. The retention pin is an 8-32 x 1-1/4\".",
      "Belt channel 2.35 mm for a meshed pair. The old 2.9 mm let the teeth unmesh, so it didn't lock.",
      "Slide the clamp along the flange to tension the belt, about 15 N."], ["channel fit (test piece)"]),
    ("part_chain_hw", "Chain side: bracket, channel, chain", "New · chain parts on the beam",
     ["Looking at the non-motor side. The channel (grey) sits on magnet brackets (gold) on the web; the chain (green) lies in it in two layers and folds back at the end.",
      "The carriage's chain bracket (green) comes up from the wall, over the channel, and holds the chain's moving end. Its tab carries the GX16 socket.",
      "Swept clash check: brackets, channel and chain against every moving part, over the whole travel. Clear."], []),
    ("part_trough", "Trough bracket (x8)", "New · not printed",
     ["A plate on the web with two 20 x 3 mm disc magnets, and a shelf under the channel with a lip outside it.",
      "A leg down to the bottom flange carries the weight; the magnets only stop it tipping. The leg is 8.8 mm clear of the wheels.",
      "30 mm long. About 0.4 m apart, one straddling the channel joint. Nothing drilled."], ["chain 18 x 15 mm outside (listing)"]),
    ("part_chainbr", "Chain bracket (on the carriage)", "New · not printed",
     ["Ear bolts to the non-motor wall's upper holes with 3x #10-24 x 3/4\", cut clear of the wheel rims like the motor mount ear.",
      "Arm over the channel, 0.5 mm above the chain, with two #6 slots for the chain's moving-end bracket.",
      "Tab with the GX16 socket. A short lead goes down the wall, under the deck and up to the motor on the other side."], []),
    ("part_endcap", "Channel end cap (pole end)", "New · not printed",
     ["Slides over the channel's pole end. The cable leaves through the slot in its end wall.",
      "The chain's fixed-end bracket screws to the channel floor just inside it."], []),
    ("part_channel_test", "Belt channel test piece", "New · print first",
     ["Slots 2.15, 2.35, 2.55 mm. Notches mark them 1, 2, 3.",
      "The right slot takes a meshed belt pair by hand and won't let it pull apart sideways.",
      "About 10 minutes of printing. Sets the anchor's channel."], []),
]

ASM = [("asm_wide", "Carriage on a shortened beam (700 mm), both anchors"),
       ("asm_iso", "Motor side: mount and motor"),
       ("asm_under", "From below: the deck is the lowest part"),
       ("asm_end", "Looking along the beam"),
       ("asm_side", "Motor side, square on"),
       ("asm_anchor", "Belt anchor on the flange tip"),
       ("asm_chain", "Chain side: channel, brackets, chain and the carriage's chain bracket")]


def main():
    drive = json.loads((B / "drive_check.json").read_text())
    power = json.loads((B / "power_budget.json").read_text())
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True, check=True).stdout.strip()
    f = drive["force_N"]
    b6, b9 = drive["belts"]["6 mm"], drive["belts"]["9 mm"]
    st = power["states_W"]

    asm = "\n".join(f'<figure>{img(n, 1000, c)}<figcaption>{E(c)}</figcaption></figure>' for n, c in ASM)
    parts = []
    for n, title, status, facts, guesses in PARTS:
        g = "".join(f'<span class="chip">GUESS · {E(x)}</span>' for x in guesses)
        li = "".join(f"<li>{x}</li>" for x in facts)
        parts.append(f'<article class="part"><figure>{img(n, 800, title)}</figure>'
                     f'<div class="pbody"><h3>{E(title)}</h3><p class="status">{E(status)}</p>'
                     f'<ul>{li}</ul>{f"<div class=chips>{g}</div>" if g else ""}</div></article>')
    decisions = bullets("## Needs a decision (Phase 2")
    measure = bullets("## Needs John (checks for Phase 2")

    page = f"""<title>Gantry Phase 2 Mockups</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
/* Layout: one reading column of shop-drawing panels; summary (decisions) first, detail after. */
:root{{--bg:#f3f5f6;--panel:#ffffff;--ink:#1d262c;--muted:#566570;--line:#d3dade;--steel:#5a6b78;--accent:#b8502a;--accent-ink:#ffffff;--good:#2d7a4f;--warn:#a06800;--belt:#c0392b;--wall:#62a3cc;--tray:#c9b458;--render:#f8f8f8;
--display:"Barlow Condensed","Arial Narrow",sans-serif;--body:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#14191d;--panel:#1d242a;--ink:#e6ebee;--muted:#9aa8b2;--line:#323d45;--steel:#7b8d9a;--accent:#e57f55;--accent-ink:#1b1009;--good:#62c08b;--warn:#dcae4b;--belt:#e8665a;--wall:#4a8ab3;--tray:#bfa94e;--render:#f8f8f8;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#14191d;--panel:#1d242a;--ink:#e6ebee;--muted:#9aa8b2;--line:#323d45;--steel:#7b8d9a;--accent:#e57f55;--accent-ink:#1b1009;--good:#62c08b;--warn:#dcae4b;--belt:#e8665a;--wall:#4a8ab3;--tray:#bfa94e;--render:#f8f8f8;color-scheme:dark}}
body{{background:var(--bg);color:var(--ink);font:15px/1.5 var(--body)}}
.wrap{{max-width:980px;margin:0 auto;padding-block:20px 48px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:grid;gap:28px}}
h1{{font:600 2.2rem/1.05 var(--display);margin:0;text-wrap:balance}}
h2{{font:600 1.55rem/1.15 var(--display);margin:0 0 10px;text-wrap:balance}}
h3{{font:600 1.25rem/1.2 var(--display);margin:0}}
p{{margin:0 0 8px;max-width:68ch}}
code,.num,.pin{{font-family:var(--mono);font-size:.86em}}
.num{{font-variant-numeric:tabular-nums}}
.eyebrow{{font:600 .78rem var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin:0 0 4px}}
.sum{{color:var(--muted);font-size:.88rem}}
section{{display:grid;gap:10px;min-width:0}}
.panel{{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:14px 16px;min-width:0}}
.decide{{display:grid;gap:10px;margin:0;padding:0;list-style:none}}
.decide li{{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:4px;padding:10px 12px}}
.plain{{margin:0;padding-left:18px;display:grid;gap:6px}}
.measure{{margin:0;padding-left:20px;display:grid;gap:6px}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px}}
figure{{margin:0;background:var(--render);border:1px solid var(--line);border-radius:6px;overflow:hidden}}
figure img{{display:block;width:100%;height:auto}}
figcaption{{font:.78rem var(--mono);color:#40505b;padding:4px 10px 8px}}
.part{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:14px;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:12px;align-items:start}}
@media (max-width:680px){{.part{{grid-template-columns:minmax(0,1fr)}}}}
.pbody ul{{margin:6px 0 0;padding-left:18px;display:grid;gap:4px;font-size:.92rem}}
.status{{font:600 .8rem var(--mono);color:var(--muted);margin:2px 0 0}}
.chips{{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}}
.chip{{font:600 .74rem var(--mono);color:var(--warn);border:1px solid currentColor;border-radius:3px;padding:1px 6px}}
.scroll{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
table{{border-collapse:collapse;font-size:.88rem;width:100%}}
th{{font-weight:600;text-align:left;color:var(--muted);border-bottom:1px solid var(--line);padding:6px 10px 6px 0;white-space:nowrap}}
td{{border-bottom:1px solid var(--line);padding:6px 10px 6px 0;vertical-align:top}}
td.r,th.r{{text-align:right;font-family:var(--mono);font-variant-numeric:tabular-nums;white-space:nowrap}}
.wide{{min-width:600px}}
.pass{{color:var(--good);font:600 .8rem var(--mono)}}
.rec{{color:var(--good);font-weight:600}}
.kind{{font:600 .72rem var(--mono);border:1px solid currentColor;border-radius:3px;padding:0 5px}}
.k-power{{color:var(--accent)}}.k-signal{{color:var(--steel)}}.k-motor{{color:var(--good)}}.k-network{{color:var(--warn)}}
.pin{{color:var(--muted)}}
.wiring{{background:#fff;border:1px solid var(--line);border-radius:6px}}
.wiring svg{{width:2600px;height:auto;display:block}}
.diagram{{width:100%;min-width:640px;height:auto;display:block}}
.diagram .beam{{stroke:var(--steel);stroke-width:8}}
.diagram .belt{{stroke:var(--belt);stroke-width:2}}
.diagram .anchor{{fill:var(--accent)}}
.diagram .carriage{{fill:var(--wall)}}
.diagram .tray{{fill:var(--tray)}}
.diagram .outlet{{fill:none;stroke:var(--ink);stroke-width:1.5}}
.diagram .dim{{stroke:var(--muted);stroke-width:1}}
.diagram .dim2{{stroke:var(--muted);stroke-width:1;stroke-dasharray:3 3}}
.diagram .floor{{stroke:var(--ink);stroke-width:2}}
.diagram .pole{{stroke:var(--steel);stroke-width:6}}
.diagram .chainl{{stroke:var(--good);stroke-width:3}}
.diagram text.chaint{{fill:var(--good)}}
.diagram .basebox{{fill:var(--panel);stroke:var(--ink);stroke-width:1.5}}
.diagram text{{fill:var(--ink);font:13px var(--body)}}
.diagram text.num{{fill:var(--muted);font:12px var(--mono)}}
.diagram text.opt{{fill:var(--warn)}}
.mermaid{{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px;margin:0;overflow-x:auto}}
a{{color:var(--accent)}}
a:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}
</style>
<div class="wrap">
<header>
<p class="eyebrow">Gantry · Phase 2 design · proposal</p>
<h1>Gantry Phase 2 Mockups</h1>
<p class="sum">Omega drive on the 6 mm belt, wall power, electronics in a base station on the pole, a cable chain to the carriage, an Arduino Uno on USB + TMC2209, built to the hardware on hand. Nothing is ordered, sliced or printed. The measuring trip is still open.
Source: commit <code>{commit}</code>, <code>docs/SYSTEM_DESIGN.md</code>. GUESS marks values from photos, not measured.</p>
</header>

<section aria-labelledby="dec">
<h2 id="dec">Still to decide</h2>
<p class="sum">Decided: TMC2209; on 2026-11-16 the Uno on USB to the Mini (no ESP32), wall power with a base station on the pole, a cable chain anchored at the pole end in a raised trough on the web, Ethernet cable with GX16 plugs. The M18 battery design is replaced.</p>
<ul class="decide">{"".join(f"<li>{x}</li>" for x in decisions)}</ul>
</section>

<section aria-labelledby="asm">
<h2 id="asm">Carriage on the beam</h2>
<p class="sum">The built carriage (blue walls, coral deck, wheels) is unchanged. New: motor mount and motor in the pocket, anchors at the beam ends, and on the other side of the web the cable chain in its channel on magnet brackets. Belt in red, chain in green.</p>
<div class="gallery">{asm}</div>
</section>

<section aria-labelledby="parts">
<h2 id="parts">Printable parts</h2>
{"".join(parts)}
</section>

<section aria-labelledby="lay">
<h2 id="lay">Layout</h2>
<p class="sum">Side view. Horizontal is to scale; vertical is not.</p>
<div class="panel scroll">{LAYOUT_SVG}</div>
</section>

<section aria-labelledby="sys">
<h2 id="sys">System</h2>
<pre class="mermaid">{E(BLOCK_MERMAID)}</pre>
<div class="panel scroll"><table class="wide">
<tr><th>Part</th><th>Choice</th><th>Why</th></tr>
<tr><td>Controller</td><td class="rec">Arduino Uno (on hand) · chosen</td><td>USB to the Mini, 3 ft away: commands and power over one cable, no Wi-Fi to set up. Safety rules are our own tested firmware.</td></tr>
<tr><td>Driver</td><td class="rec">TMC2209 (buy) · approved</td><td>Run current set over UART (0.8 A), quiet, 4.75-29 V. In the base station.</td></tr>
<tr><td>Motor</td><td>42HD4027-02 (on hand)</td><td>0.4 N·m, 1.5 A (seller listings). The 42HD2037-04 has no data; not used.</td></tr>
<tr><td>Power</td><td>Printer PSU, 24 V 17 A, closed case with IEC inlet (on hand)</td><td>Nothing to charge. The Uno runs on the Mini's USB power.</td></tr>
<tr><td>E-stop</td><td>22 mm, 1NC + 1NO, on the base station</td><td>NC breaks motor power; NO tells the firmware. Logic stays up to report.</td></tr>
</table></div>
</section>

<section aria-labelledby="pow">
<h2 id="pow">Power: 24 V from the wall</h2>
<div class="panel"><ul class="plain">
<li><b>Supply</b>: the printer PSU (Chenglian P400W24V, 24 V, 17 A) on the pole beside a small electronics box. Its case is closed and mains comes in through its own IEC inlet with a fuse and switch, so it needs only a power cord. Its XT60 plugs into the box, where a 3 A fuse protects the wiring.</li>
<li><b>Motor</b>: 24 V into the TMC2209; the motor current runs through the chain cable. <b>Logic</b>: the Uno runs on USB from the Mini; nothing on the logic side uses the 24 V.</li>
<li><b>Motor cable</b>: about 5.5 m of Ethernet wire is <span class="num">{power['cable_loop_ohm']} Ω</span> per coil loop, losing about <span class="num">{power['cable_loss_moving_W']} W</span> while moving and dropping <span class="num">{power['motor_cable_drop_V']} V</span> at peak current. Fine at 24 V.</li>
</ul></div>
<div class="panel scroll"><table>
<tr><th>Load</th><th class="r">Power</th><th class="r">at 24 V</th></tr>
{"".join(f'<tr><td>{E(k)}</td><td class="r">{v:.1f} W</td><td class="r">{power["supply_A"][k]:.2f} A</td></tr>' for k, v in st.items())}
</table>
<p class="sum">Coils at {power['run_A']} A rms moving, {power['hold_A']} A holding; the Uno is powered from USB. No slope (B3), so the motor can be off at rest.</p></div>
</section>

<section aria-labelledby="drv">
<h2 id="drv">Drive check: is the 6 mm belt enough?</h2>
<p>Yes, with a firmware cap on stall force. Normal driving uses <b>{b6['normal_tight_N'] / b6['working_N'] * 100:.0f}%</b> of the 6 mm belt's working tension. A stall into a stop at 0.8 A passes working tension but stays under a tenth of break strength. 9 mm adds headroom only for stalls.</p>
<div class="panel scroll"><table>
<tr><th>Quantity</th><th class="r">Value</th></tr>
<tr><td>Carriage mass (printed parts from volume, others estimated)</td><td class="r">{drive['mass_kg']} kg</td></tr>
<tr><td>Force needed (rolling + 0.5 m/s²)</td><td class="r">{f['needed']} N</td></tr>
<tr><td>Motor force while moving, 0.8 A</td><td class="r">{f['available_moving']} N ({drive['margin_x']:.0f}x)</td></tr>
<tr><td>Belt tight side, normal</td><td class="r">{b6['normal_tight_N']} N</td></tr>
<tr><td>Belt tight side, stall at 0.8 A</td><td class="r">{b6['stall_tight_N']} N</td></tr>
<tr><td>6 mm working / break</td><td class="r">{b6['working_N']} / {b6['break_N']} N</td></tr>
<tr><td>9 mm working / break (scaled)</td><td class="r">{b9['working_N']} / {b9['break_N']} N</td></tr>
<tr><td>Belt needed / on hand</td><td class="r">{drive['belt_length_mm']} / {drive['belt_on_hand_mm']} mm</td></tr>
<tr><td>Sag at mid-span, 15 N pretension</td><td class="r">{drive['sag_mm_full_span']} mm</td></tr>
</table></div>
</section>

<section aria-labelledby="wir">
<h2 id="wir">Wiring</h2>
<p class="sum">Generated from <code>params/connections.json</code> with WireViz. Scroll sideways; the table below has the same links.</p>
<div class="wiring scroll">{wiring_svg()}</div>
<div class="panel scroll"><table class="wide"><tr><th>Kind</th><th>From</th><th>To</th><th>Note</th></tr>{pin_table()}</table></div>
</section>

<section aria-labelledby="bom">
<h2 id="bom">To buy (not ordered)</h2>
<div class="panel scroll"><table>
<tr><th>Item</th><th class="r">Approx.</th></tr>
<tr><td>TMC2209 StepStick + carrier</td><td class="r">$15-23</td></tr>
<tr><td>22 mm e-stop, 1NC + 1NO</td><td class="r">$10-18</td></tr>
<tr><td>Fuse holder, fuses, cap, resistor, terminals, leads</td><td class="r">$8-11</td></tr>
<tr><td>GX16 9-pin plug + socket, 2 pairs</td><td class="r">about $17</td></tr>
<tr><td>Cable chain, 10 x 10 mm R28, 3 x 1 m (over $30)</td><td class="r">$30-40</td></tr>
<tr><td>U-channel 1-1/4 x 1-1/4 x 1/8 in., 8 ft + 6 ft (Zoro; over $30)</td><td class="r">about $83</td></tr>
<tr><td>Disc magnets 20 x 3 mm N52, 20-pack</td><td class="r">$10-20 est.</td></tr>
<tr><td><b>Total</b></td><td class="r"><b>$172-212</b></td></tr>
</table>
<p class="sum">Listings found 2026-11-13 to 11-16, plus estimates. The channel (about $83) and chain are over the $30 flag; a local metal supplier may be cheaper for the channel. On hand: printer PSU, Arduino Uno, stranded Ethernet cable (5 mm), 14 AWG wire, belt, pulleys, idlers, motor, kit fasteners, Nanos, the printer board, PETG. Dropped: the M18 dock, disconnect board, divider, battery tray, ESP32 and 5 V buck.</p></div>
</section>

<section aria-labelledby="meas">
<h2 id="meas">Last checks for you</h2>
<ol class="measure">{"".join(f"<li>{x}</li>" for x in measure)}</ol>
</section>

<section aria-labelledby="chk">
<h2 id="chk">Checks</h2>
<div class="panel scroll"><table>
<tr><th>Check</th><th>Result</th></tr>
<tr><td>Built carriage unchanged (golden meshes identical)</td><td class="pass">PASS</td></tr>
<tr><td>Clashes: mount, motor, pulley, idlers, chain bracket vs. carriage and beam; brackets, channel and chain swept along the whole travel</td><td class="pass">PASS</td></tr>
<tr><td>Normal driving within the 6 mm working tension</td><td class="pass">PASS</td></tr>
<tr><td>Belt on hand long enough</td><td class="pass">PASS</td></tr>
<tr><td>Fastener fits (anchor screws, pin, idler posts) in SCAD asserts</td><td class="pass">PASS</td></tr>
<tr><td>24 V supply has 2x headroom; motor cable drop under 10 %</td><td class="pass">PASS</td></tr>
</table></div>
</section>
</div>
"""
    OUT.write_text(page)
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
