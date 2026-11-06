#!/usr/bin/env python3
"""Generate build/params.scad from params/*.json. This is the only place derived values
are computed, so the SCAD and the Python checks can't disagree.

  tools/generate_params.py                  validate the JSON and write build/params.scad
  tools/generate_params.py --as-built-flags print OpenSCAD -D flags for field changes

build/params.scad holds the design values. Renders apply the as-built flags on top.
Golden comparisons don't, because golden files record the design.
"""
import contextlib
import json
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_params import validate_all  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/params.scad"

# SCAD name -> (file, entry, key). The SCAD names stay as they were, to keep the geometry
# code unchanged.
PART, ITEM = "part", "item"
INPUTS = {
    "beam_depth": (PART, "s8_beam", "depth"),
    "flange_width": (PART, "s8_beam", "flange_width"),
    "tip_thick": (PART, "s8_beam", "tip_thick"),
    "web_thick": (PART, "s8_beam", "web_thick"),
    "flange_slope": (PART, "s8_beam", "flange_slope"),
    "root_fillet": (PART, "s8_beam", "root_fillet"),
    "toe_radius": (PART, "s8_beam", "toe_radius"),
    "rim_d": (PART, "wheel", "rim_d"),
    "rim_w": (PART, "wheel", "rim_w"),
    "tread_d_big": (PART, "wheel", "tread_d_big"),
    "tread_d_sml": (PART, "wheel", "tread_d_sml"),
    "tread_len": (PART, "wheel", "tread_len"),
    "hub_boss_w": (PART, "wheel", "hub_boss_w"),
    "hub_boss_r": (PART, "wheel", "hub_boss_r"),
    "stud_d": (PART, "wheel", "stud_d"),
    "stud_len": (PART, "wheel", "stud_len"),
    "m12_washer_t": (PART, "m12_hardware", "washer_t"),
    "m12_nut_h": (PART, "m12_hardware", "nut_h"),
    "rim_clr": (ITEM, "carriage", "rim_clr"),
    "plate_clr": (ITEM, "carriage", "plate_clr"),
    "wheelbase": (ITEM, "carriage", "wheelbase"),
    "petg_plate_t": (ITEM, "walls", "t"),
    "bar_w": (ITEM, "walls", "height"),
    "plate_top": (ITEM, "walls", "top"),
    "plate_len_p": (ITEM, "walls", "length"),
    "corner_r_p": (ITEM, "walls", "corner_r"),
    "low_row_y": (ITEM, "walls", "low_row_y"),
    "up_row_y": (ITEM, "walls", "up_row_y"),
    "low_row_z": (ITEM, "walls", "low_row_z"),
    "up_row_z": (ITEM, "walls", "up_row_z"),
    "hole_comp": (ITEM, "walls", "hole_comp"),
    "hex_af": (ITEM, "walls", "hex_af"),
    "hex_depth": (ITEM, "walls", "hex_depth"),
    "deck_t": (ITEM, "deck", "t"),
    "deck_hz": (ITEM, "deck", "half_length"),
    "wall_t": (ITEM, "deck", "wall_t"),
    "beam_clear": (ITEM, "deck", "beam_clear"),
    "nut_slot_clear": (ITEM, "deck", "nut_slot_clear"),
    "hang_x": (ITEM, "deck", "hang_x"),
    "hang_z": (ITEM, "deck", "hang_z"),
}


def load():
    parts = json.loads((ROOT / "params/parts_library.json").read_text())["parts"]
    items = json.loads((ROOT / "params/assembly.json").read_text())["items"]
    return parts, items


def read_inputs(parts, items):
    values = {}
    for name, (kind, entry, key) in INPUTS.items():
        block = parts[entry]["dimensions"] if kind == PART else items[entry]["design"]["params"]
        values[name] = block[key]["value"]
    return values


def derive(v, parts, items):
    """Every derived value, in dependency order. Formulas came from the SCAD files."""
    deck = items["deck"]["design"]["params"]
    m6 = parts["m6_hardware"]["dimensions"]
    m12 = parts["m12_hardware"]["dimensions"]
    d = {}
    d["half_bf"] = v["flange_width"] / 2
    d["half_tw"] = v["web_thick"] / 2

    def fsurf(x):
        return v["tip_thick"] + (d["half_bf"] - x) * v["flange_slope"]

    d["thick_at_web"] = fsurf(d["half_tw"])
    d["pocket_depth"] = d["half_bf"] - d["half_tw"]
    d["pocket_height"] = v["beam_depth"] - 2 * d["thick_at_web"]
    d["tread_d_big_limit"] = v["tread_d_sml"] + 2 * v["tread_len"] * v["flange_slope"]
    d["x_rim"] = d["half_bf"] + v["rim_clr"]
    d["x_inner"] = d["x_rim"] - v["tread_len"]
    d["axle_y"] = fsurf(d["x_inner"]) + v["tread_d_sml"] / 2
    d["plate_x"] = d["x_rim"] + v["rim_w"] + v["hub_boss_w"] + v["plate_clr"]
    d["plate_bot"] = v["plate_top"] - v["bar_w"]
    d["mid_y"] = (v["plate_top"] + d["plate_bot"]) / 2
    d["axle_hole_p"] = m12["hole_clearance"]["value"] + v["hole_comp"]
    d["wall_hole_d"] = m6["hole_clearance"]["value"] + v["hole_comp"]
    d["deck_hole_d"] = m6["hole_clearance"]["value"] + v["hole_comp"]
    d["m6_nut_af"] = m6["nut_af"]["value"] + deck["nut_af_fit"]["value"]
    d["m6_nut_h"] = m6["nut_h"]["value"] + deck["nut_h_fit"]["value"]
    d["wall_top"] = -v["beam_clear"]
    d["deck_x1"] = d["plate_x"] - deck["face_bias"]["value"]
    return d


def as_built_overrides(items):
    """Open field changes, by generated name. A closed absorb is already in the design."""
    out = {}
    for item in items.values():
        for dev in item["as_built"]:
            if not dev.get("closed_by"):
                out.update({k: x["value"] for k, x in dev.get("overrides", {}).items()})
    return out


def scad_literal(x):
    if isinstance(x, list):
        return "[" + ", ".join(scad_literal(i) for i in x) + "]"
    return repr(x)


def main():
    with contextlib.redirect_stdout(sys.stderr):
        failed = validate_all()
    if failed:
        sys.exit("params/ failed schema validation. Nothing generated.")
    parts, items = load()
    values = read_inputs(parts, items)
    derived = derive(values, parts, items)
    overrides = as_built_overrides(items)
    unknown = set(overrides) - set(values) - set(derived)
    if unknown:
        sys.exit(f"as_built overrides name unknown values: {sorted(unknown)}")
    if "--as-built-flags" in sys.argv:
        print(" ".join(shlex.quote(f"-D{k}={scad_literal(x)}") for k, x in sorted(overrides.items())))
        return
    lines = ["// GENERATED by tools/generate_params.py from params/*.json. Do not edit.", "", "// Inputs"]
    lines += [f"{k} = {scad_literal(x)};" for k, x in values.items()]
    lines += ["", "// Derived"]
    lines += [f"{k} = {scad_literal(x)};" for k, x in derived.items()]
    lines += ["", "// Inner flange surface height at |x| from the web centerline",
              "function fsurf(x) = tip_thick + (half_bf - x) * flange_slope;", ""]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(lines))
    print(f"{OUT.relative_to(ROOT)}: {len(values)} inputs, {len(derived)} derived, {len(overrides)} as-built")


if __name__ == "__main__":
    main()
