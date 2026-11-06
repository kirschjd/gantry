#!/usr/bin/env python3
"""Validate params/*.json against params/schema/. Missing files are reported, not failed,
until Phase 1 has written them. Pass file paths as schema=path pairs to test other data."""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "params/schema"
NAMES = ["parts_library", "assembly", "connections"]


def validate_all(extra=None):
    """Validate each params file. Returns True if any failed."""
    registry = Registry()
    loaded = {}
    for p in SCHEMAS.glob("*.schema.json"):
        doc = json.loads(p.read_text())
        Draft202012Validator.check_schema(doc)
        registry = registry.with_resource(p.name, Resource.from_contents(doc))
        loaded[p.name] = doc

    targets = {n: ROOT / f"params/{n}.json" for n in NAMES}
    targets.update(extra or {})

    failed = False
    for name, path in targets.items():
        if not path.exists():
            print(f"SKIP  {name}: not written yet")
            continue
        validator = Draft202012Validator(loaded[f"{name}.schema.json"], registry=registry)
        errors = sorted(validator.iter_errors(json.loads(path.read_text())), key=lambda e: list(e.path))
        for e in errors:
            print(f"FAIL  {name}: /{'/'.join(map(str, e.path))}: {e.message}")
        failed = failed or bool(errors)
        if not errors:
            print(f"PASS  {name}")
    return failed


def main():
    extra = dict(arg.split("=", 1) for arg in sys.argv[1:])
    sys.exit(1 if validate_all({k: Path(v) for k, v in extra.items()}) else 0)


if __name__ == "__main__":
    main()
