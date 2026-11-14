#!/usr/bin/env python3
"""Draw the wiring diagram from params/connections.json with WireViz.

Groups the pin-to-pin connections between each pair of items into one cable, writes
build/wiring/wiring.yml, and runs WireViz to make build/wiring/wiring.svg and .png.
Links without pins (Wi-Fi) are left out of the drawing.
"""
import json
import subprocess
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/wiring"
WIREVIZ = ROOT / ".venv/bin/wireviz"

# Display names. The parts themselves are listed in docs/SYSTEM_DESIGN.md.
LABELS = {
    "supply": "M18 pack on dock adapter (switch, 30 A fuse)",
    "vdiv": "Divider 100k / 10k, 100 nF",
    "lvd": "Low-voltage disconnect: off 14.0 V, on 16.5 V",
    "fuse": "Blade fuse 3 A",
    "terminal": "Terminal block",
    "estop": "E-stop 22 mm, 1NC + 1NO",
    "driver": "TMC2209 on carrier",
    "vm_cap": "100 uF 35 V",
    "buck": "LM2596 buck, set 5.0 V",
    "esp32": "ESP32 DevKitC",
    "motor": "42HD4027-02 stepper",
}
COLOR = {"red": "RD", "black": "BK"}
SIGNAL_COLORS = ["GN", "BU", "YE", "WH", "VT", "OG", "GY", "BN"]


def color_for(conn, i):
    w = conn.get("wire", "")
    for k, c in COLOR.items():
        if k in w:
            return c
    if conn["kind"] == "motor":
        return ["BK", "GN", "RD", "BU"][i % 4]
    return SIGNAL_COLORS[i % len(SIGNAL_COLORS)]


def main():
    conns = json.loads((ROOT / "params/connections.json").read_text())["connections"]
    pins = defaultdict(list)
    groups = defaultdict(list)
    for c in conns:
        a, b = c["from"], c["to"]
        if "pin" not in a or "pin" not in b:
            continue
        for e in (a, b):
            if e["pin"] not in pins[e["item"]]:
                pins[e["item"]].append(e["pin"])
        groups[(a["item"], b["item"])].append(c)

    doc = {"connectors": {}, "cables": {}, "connections": []}
    for item, pl in pins.items():
        doc["connectors"][item] = {"type": LABELS.get(item, item), "pinlabels": pl}
    for n, ((a, b), cs) in enumerate(groups.items(), 1):
        name = f"W{n}"
        doc["cables"][name] = {
            "wirecount": len(cs),
            "colors": [color_for(c, i) for i, c in enumerate(cs)],
            "wirelabels": [c["id"] for c in cs],
            "category": "bundle",
        }
        doc["connections"].append([
            {a: [pins[a].index(c["from"]["pin"]) + 1 for c in cs]},
            {name: list(range(1, len(cs) + 1))},
            {b: [pins[b].index(c["to"]["pin"]) + 1 for c in cs]},
        ])
    OUT.mkdir(parents=True, exist_ok=True)
    yml = OUT / "wiring.yml"
    yml.write_text(yaml.safe_dump(doc, sort_keys=False))
    env = {"PATH": "/opt/homebrew/bin:/usr/bin:/bin"}
    subprocess.run([str(WIREVIZ), "-f", "sp", str(yml)], check=True, env=env)
    print(f"{OUT.relative_to(ROOT)}/wiring.svg, wiring.png: {len(pins)} parts, {len(groups)} cables")


if __name__ == "__main__":
    main()
