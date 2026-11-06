# Decisions

Authoritative record. A decision made in a chat is not real until it is here.
Newest at the bottom. Format: date, decision, reason, and what would reopen it.

---

**2026-11-05: Goal is virtual commissioning, not mirroring.**
Prove designs and logic in software before building. Condition monitoring and
live mirroring are out of scope because nothing is working yet to mirror.
Reopen: once working hardware exists.

**2026-11-05: Project home is the Mac Mini, via Claude Code.**
Docs live in this repo, separate from the claude.ai Project. Claude does most of
the work; John reviews each step.
Reopen: if the workflow proves unsustainable.

**2026-11-05: Design parameters move to JSON.**
JSON in `params/` is the single source of truth. OpenSCAD consumes a generated
`params.scad`, because stable OpenSCAD can't read JSON reliably.

**2026-11-05: Stay with OpenSCAD for printed parts.**
Its weaknesses (no assemblies or metadata, weak export) don't block this
project. build123d or CadQuery are the alternatives if the glue gets painful.

**2026-11-05: Project is judged by a balance of four factors.**
Workflow quality, minimal physical labor, low cost, and real milestones. See
CLAUDE.md.

**2026-11-05: Re-sequenced around gantry automation; the arm comes later.**
John doesn't own the SO-101 and won't buy it until the gantry is fully automated.
Phases are MVP (motor, belt, power, remote jog), then homing, then absolute
position, then Claude control. Each phase is a stopping point.
Reason: less intensive per step, more off-ramps, and the arm purchase comes
after evidence the gantry works.

**2026-11-05: Homing (limit switch plus step counting) before the distance sensor.**
Cheap, standard, and reliable. The sensor becomes a cross-check rather than
the foundation.

**2026-11-05: Safety lives in the firmware.**
Travel limits, speed caps, heartbeat timeout, and a physical e-stop are enforced
by the controller regardless of commands.

**2026-11-06: MuJoCo is deferred until the arm arrives.**
For one axis it answers little that OpenSCAD and a tape measure can't. Instead,
the project tracks a parts library, an assembly, and connections in JSON, with
generated renders, wiring diagrams, and checks. Assembly data is kept in a shape
that converts to MJCF later.

**2026-11-06: Data model is design intent plus as-built deviations.**
Each placed part has a `design` block and an `as_built` list (date, change,
reason, disposition of `absorb` or `permanent`). Logging a deviation costs John
one photo and one sentence; Claude writes the entry.
