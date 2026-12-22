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

**2026-11-06: Gantry owns its designs; `~/Projects/3d-printing` owns how to print.**
This repo holds the SCAD, params, and print history. The workshop holds the
slicing and printing scripts, profiles, printer details, and gotchas. Gantry calls
the workshop by absolute path and writes output to its own `build/`. The SCAD files
were moved here, not copied, so each exists once.
Reason: John wants other projects to reuse one working pipeline, with as little
duplication as possible. Cost: this repo needs the workshop present on the Mini.
Reopen: if the workshop's scripts change often enough to break Gantry.

**2026-11-06: Design history is git; print history is `prints/`.**
No versioned filenames. Git records how a design changed. Every job sent to the
printer gets a `prints/` folder with its `.3mf` and a line in `prints/README.md`.
Other STL and 3MF output is regenerated and not kept.
Reason: a design revision and a physical part are different things. The printed walls
already differ from the current source, and only a print record can show that.
Reopen: if the printed files make the repo too large to back up comfortably.

**2026-11-06: Existing motor mount and belt anchor are inputs, not commitments.**
`motor_mount.scad` and `belt_anchor.scad` were never printed and may be redesigned
in the Phase 2 design session.

**2026-11-06: GitHub access is account-wide on this Mini, through `gh`.**
John chose this because he keeps nothing vital or secret on his GitHub. Claude can
create new project repos without a manual step. The login can't delete repos.
Standing rules for all sessions are in `~/.claude/CLAUDE.md`.
Reopen: if anything sensitive goes on the account.

**2026-11-06: The Mini doesn't need to recover from a restart unattended, for now.**
FileVault stays on and auto-login stays off. After a restart or power loss, the Mini
is down until John is home. John considers that acceptable. This replaces the earlier
assumption that auto-login would be on.
Reopen: when something on the Mini has to keep running while John is away.

**2026-11-06: The restart check doesn't gate Phase 1.**
John is often remote, and the check needs him at home. It's a `[home]` task now.

**2026-11-06: Only the printed parts' numbers moved to JSON.**
That covers `gantry_params`, `s8_beam`, `wheel`, and `petg_carriage`. The belt, motor,
anchor, and aluminum plate numbers stay in SCAD until the Phase 2 design, because
those parts may be redesigned.
Reopen: at the Phase 2 design session, which migrates whatever survives.

**2026-11-06: Python computes derived values.**
`tools/generate_params.py` is the one place they're computed, and SCAD and the checks
both use its output. The cost is that SCAD files no longer show the formulas in place.

**2026-11-06: Vendor-tagged wheel values stay nominal until measured.**
`rim_d`, `tread_d_big`, and `stud_d` are `nominal`, with the geometry unchanged.
Reopen: when sheet items B1 to B3 come back.

**2026-11-06: Equivalence also requires vertices to match within 0.01 mm.**
The plan's bounding box and volume limits passed a 1 mm wheelbase change, because
they can't see a moved hole.

**2026-11-06: The whole existing design can be redesigned, printed parts included.**
John: only three parts are printed and the design work is minimal, so rebuilding is
fine if it makes the project cleaner. This widens the earlier note about the motor
mount and belt anchor. The golden STLs guard refactors. They don't lock the design.
When to redesign is decided at the Phase 2 design session, with the measurements in hand.

**2026-11-06: Measure only what changes a decision.**
The sheet went from 35 items to 22. Dimensions of the working carriage and the beam
section stay nominal or as they are, and `rim_d` and `tread_d_big` stay nominal until a
design depends on them. This replaces the earlier plan to confirm those two on the trip.
Designs absorb print error through clearance, slots, and test pieces. See `CLAUDE.md`.
Reopen: a design that depends on one of those numbers asks for it then.

**2026-11-06: Hardware inventory grows as needed, and Phase 2 design waits for the first of it.**
Designs have been built on specs that later changed, like M5 versus M6. So Phase 2 design
starts after the fastener list and old printer parts are in. John won't do a full
tool and equipment inventory now. It builds up from what he sends and answers.
The first list goes in a shared `~/Projects/inventory` repo, because hardware isn't
specific to Gantry.
Reopen: if the repo proves heavier than the list deserves.

**2026-11-06: The tracker page is a view of `docs/PLAN.md`.**
The plan stays authoritative. The page's data is generated from it. John's ticks are
notes for Claude to log, not the record.
Reopen: if ticking and syncing turns out to be more trouble than saying "done" in chat.

**2026-11-13: Omega drive for v1.**
Motor, pulley, and idlers ride on the carriage; the belt is static, anchored at each
beam end. Closes the motor-placement question. The 15 ft (about 4.6 m) belt on hand
covers an omega span (about 3 m) but not a fixed-motor loop (about 6 m), and omega
fits the arm later. Cost: onboard power and more parts on a moving body.
Reopen: if onboard power proves harder than a fixed motor plus a new belt.

**2026-11-13: B1 and B2 are in cm.**
Usable travel is 2850 mm. Floor to flange bottom is 1830 mm. John confirmed the units.

**2026-11-13: Design to the hardware on hand.**
Phase 2 uses the 6 mm x 15 ft GT2 belt, the 20T pulleys and bearing idlers, the
42HD stepper motors, the imperial fastener kits (#6-32, #8-32, #10-24), and the
existing carriage. The built carriage keeps its M12 wheel studs and M6 deck bolts.
New parts use kit sizes. Anything not on hand is a purchase and is listed with a
reason in `docs/SYSTEM_DESIGN.md`.

**2026-11-13: Order nothing until a full system design exists.**
Mechanical, controller, power, wiring, and BOM are designed together first, so the
order is one batch and nothing bought gets stranded by a later choice.

**2026-11-13: Mockups before any print.**
Each printable part is reviewed as a render on the mockups page before it can be
proposed for printing. Printing still needs John's approval of each part and revision.

**2026-11-13: Power is an onboard Milwaukee M18 battery.**
John already owns M18 packs and chargers, so the pack costs nothing and charging uses
gear he has. The carriage carries a dock adapter with wire leads (bought: it needs metal
contacts either way), then a 3 A fuse and the e-stop. The tray is sized for an M18 XC5.0
(117 x 79 x 76 mm); HD packs don't fit. The pack (15-20.5 V) feeds the TMC2209 directly; a
buck makes 5 V for the ESP32. Replaces Claude's trailing-cable recommendation and the
4S2P pack.
Reopen: if swapping packs proves more trouble than a trailing cable.

**2026-11-13: Firmware low-voltage cutoff.**
The ESP32 reads pack voltage through a divider (100 k / 10 k on GPIO34) and stops motion
below about 15 V (3.0 V per cell). Third-party docks don't talk to the pack, so the pack
can't be counted on to protect itself.

**2026-11-13: Controller is an ESP32 + TMC2209.**
Approved by John. The Robin board stays a fallback and the Uno and Nanos are for bench
tests.

**2026-11-13: The tray's headroom is accepted.**
John accepted about 1753 mm: too low to walk under, but people can walk around the
gantry. Leave it. The M18 tray is taller, so the bottom is now 1692 mm; flagged to John
on the mockups page.

**2026-11-13: The outlet is at the pole end of the beam.**
Nothing on the carriage needs it with battery power; it matters for charging and any
later fixed equipment.

**2026-11-13: Tray headroom at 1692 mm is fine.**
John confirmed the M18 tray's height. With the XC3.0 sizing below, the bottom is 1697 mm.

**2026-11-13: Design for John's M18 RedLithium XC3.0 packs.**
114 x 79 x 71 mm, 0.70 kg, 3 Ah (Milwaukee listing). The tray is 5 mm shorter inside
than the XC5.0 version (101 mm), so XC5.0 and HD packs no longer fit. Runtime figures are
for the XC3.0: about 62 h idle, about 2.2 days at 1 h of moving a day.

**2026-11-13: Add a hardware low-voltage disconnect.**
John doesn't want to rely on remembering to switch the dock off or swap the pack. A
disconnect board sits between the 3 A fuse and the terminal block, so a trip cuts
everything on the carriage. It opens at 14.0 V (2.8 V per cell), below the firmware's
15.0 V stop and 14.5 V sleep, and reconnects only above 16.5 V, so a tired pack that
rebounds after the trip stays off and a fresh pack turns it back on. Spec for the part: MOSFET switching
(a relay coil draws tens of mA), adjustable to 14 V, at least 3 A, and at most 0.1 mA when
tripped, which leaves weeks before the pack over-discharges.
Reopen: if no board meeting the spec can be found at order time.

**2026-11-16: Wall power, not a battery.**
Replaces the 2026-11-13 M18 battery decision and the disconnect board. John wants the
carriage safe if left unused for months and reachable remotely without a visit. A battery
that stays on Wi-Fi drains in about 2 days, and a battery that powers itself off can't be
started remotely. Wall power has neither problem. Power comes from the outlet at the
pole end. John wants no dangling cables, so the cable routing is designed to avoid loops
hanging below the beam; method open, see `OPEN_QUESTIONS.md`.
Reopen: if no tidy cable route works.

**2026-11-16: Electronics live in a base station on the pole (option B).**
The ESP32, TMC2209, 24 V supply and e-stop go in a box on the pole by the outlet. The
carriage carries only the motor. The battery tray is removed, so the lowest point is the
deck again (about 1.8 m above the floor), and nothing that needs servicing rides overhead.
The Phase 3 homing switch and any Phase 4 distance sensor mount on the beam at the pole
end and wire straight to the base station. Cost: carriage electronics added later need the
spare conductors below. Replaces the carriage-mounted electronics in the 2026-11-13 design.

**2026-11-16: Cable chain for the moving cable, anchored at the pole end.**
A plastic cable chain, about 10 x 10 mm inside, carries the cable to the carriage. Its fixed
end is at the pole end, so the upper run always rests on the lower run (no shelf) and no
fixed cable runs along the beam. Chain length about the full travel, 3 m. The 10 x 10 size
leaves room to add a heavier power pair later (for example for the arm) without replacing
the chain. Chosen over conductor rails and a spring reel.

**2026-11-16: The chain runs in a trough raised on the web, non-motor side.**
A full-length aluminum U-channel (about 1 x 1 in.) held to the web by printed brackets with
cup magnets, one about every 0.5 m, trough floor about 70 mm above the bottom flange. That
keeps the trough about 18 mm above the wheel treads instead of 4.6 mm beside them, and needs
no drilling. John confirmed the web is clear along the run on that side.

**2026-11-16: Chain cable is John's stranded Ethernet cable, with GX16 connectors.**
Eight conductors in four twisted pairs: motor coil A, motor coil B, a spare 24 V pair, a
spare signal pair. Conditions: stranded (patch cord), not solid; outside diameter fits the
GX16 cable clamp (5 mm). The spare power pair is good for about 0.5 A, enough for a small
carriage board; the arm would get its own pair in the chain's spare room. GX16 9-pin solder
connectors (John has used them) at both ends of the chain cable, panel sockets on the base
station and on the carriage's chain bracket, for quick disconnects.
Reopen: if the cable turns out to be solid core or too thick.

**2026-11-16: Controller is John's Arduino Uno, wired to the Mini over USB.**
Replaces the ESP32 (2026-11-13 approval). The base station is about 3 ft from the Mini, so a
USB cable beats Wi-Fi: nothing to configure or drop out, and the safety heartbeat runs over
the cable. The Uno is powered from the Mini's USB, so the 5 V buck is dropped too. If the
Mini is off or the cable is unplugged, the Uno is off and the driver's enable pull-up keeps
the motor disabled. Remote jogging from John's phone goes through a small service on the
Mini, which is where Phase 5 control lives anyway. The TMC2209 stays. Step pulses come
from FastAccelStepper on Timer1 (pin 9); driver current is set over a software serial link
(or the driver's trim pot as a fallback).
Cost: the gantry is unreachable whenever the Mini is down, as it would be with Wi-Fi too.
Reopen: if USB noise or resets from the stepper wiring cause trouble.

**2026-11-16: 24 V supply pending John's look at the printer PSU.** (Resolved below.)
John will check how much work it is to fit the printer's open-frame PSU in the base station
(covered mains terminals, cord with strain relief, ground). A sealed 24 V wall supply is the
fallback.

**2026-11-16: 24 V supply is the printer's PSU.**
Chenglian P400W24V (photos from John): 24 V, 17 A max, closed metal case with a
temperature-controlled fan, an IEC C14 inlet with its own fuse and on/off switch, the
115/230 V switch set to 115, and 24 V out on an XT60 plug. The mains side is fully
enclosed, so it needs only a standard power cord: no cover or mains wiring. It mounts on
the pole beside a small electronics box and plugs into it by its XT60. The box's 3 A fuse
stays: the PSU can deliver 17 A, far more than the box wiring can carry.
Replaces the sealed wall supply fallback.

**2026-11-16: The base station sits in the I-beam's pocket, on the far side of the pole.**
John's choice: not on the pole. The beam continues past the pole, outside the carriage's
travel, and the space between its flanges there is unused. The printer PSU and the
electronics box mount in that pocket with magnets (the beam is steel; no drilling), close to
the chain's fixed end at the pole end, so the fixed cable is short. Limits: each side's
pocket is only about 47 mm deep from the web to the flange tip and about 175 mm tall, so
parts may stand a little proud of the flange tips; that's fine outside the travel. The
e-stop on the box ends up about 1.9 m above the floor; reachable, to be confirmed.
Replaces "on the pole" in the 2026-11-16 option B decision.

**2026-11-16: The drive motor is the only 42HD4027-02.**
John has one 42HD4027-02 and three 42HD2037-04. The 4027 has known ratings (1.5 A,
0.4 N·m from listings) and drives the gantry. There is no identical spare; a 2037 could
stand in only after its phase resistance is measured. Its coil pairs get checked at the
bench test, not before.

**2026-11-16: Chain is 10 x 10 mm, R28; channel is 1-1/4 x 1-1/4 x 1/8 in.**
Claude's pick, for John's review. A 10 x 10 mm chain is about 18 x 15 mm outside (listing).
The 1 x 1 in. channel considered earlier is only 19 mm wide inside, half a millimeter per
side, too tight. The 1-1/4 in. 6063 U-channel is 25.4 mm wide and 28.6 mm deep inside,
so the chain has about 3.7 mm per side and both layers nearly fit inside the walls. Bend
radius 28 mm rather than 18, which is gentler on the stranded Ethernet cable; the fold
stands about 74 mm and stays well under the top flange. Two channel pieces (8 ft and 6 ft
cut to length), one joint.

**2026-11-16: Trough brackets carry their weight on a leg, not on the magnets.**
Each printed bracket has a leg down to the bottom flange, inside the strip between the web
fillet and the wheels (8.8 mm clear of the wheels), so the flange carries the channel's
weight. Two 20 x 3 mm disc magnets in the plate against the web only stop it tipping
outward. Eight brackets about 0.4 m apart, one straddling the channel joint. A lip on the
shelf keeps the channel from sliding outward; the plate keeps it off the web.

**2026-11-17: Cradles instead of a channel.**
John found the 1-1/4 in. aluminum channel about $80 per 72 in. on Amazon and rough. A cable
chain bends only one way, so its lower run can span gaps between short supports, and the
upper run rides on the lower run. So: printed cradles about 0.3 m apart (about 11), each
with a floor and two walls that guide both runs, flared ends so the fold rolls in, a leg to
the flange that carries the weight, and one 20 x 3 mm magnet against the web. An end cradle
at the pole end holds the chain's fixed end. No channel to buy. Replaces the channel and the
trough brackets from 2026-11-16. Chain: 10 x 10 mm R28 (Klanata listing, 14 x 17 mm outside).
Test first: lay the chain across two blocks 0.3 m apart and push the fold along by hand.
Reopen: if the chain sags or snags between cradles. Fallback (John): cheap plastic strips
held by printed holders.

**2026-11-17: The TMC2209 runs standalone (step/dir) on a breakout board.**
John agreed after the electronics walkthrough. Motor current is set once with a meter on
the board's trim pot (about 1.1 V for 0.8 A, to confirm against the board's manual at the
bench test); step size on the board's switches (16 microsteps). No UART link from the Uno,
so no terminal block, separate capacitor, or 1 k resistor, and no software current setting
(not needed). Power: PSU XT60 -> 3 A fuse -> e-stop NC -> breakout board.

**2026-12-22: How the Phase 2 firmware sets its travel limits and handles stops.**
Claude's picks, for John's review with the firmware pull request.
- *Position reference by hand.* Until Phase 3 adds a homing switch, the firmware can't know
  where the carriage is. It refuses to jog until John pushes the carriage against the pole-end
  stop and sends `zero`. Soft limits sit 25 mm inside each end of the 2850 mm travel.
- *The reference is dropped whenever it might be wrong:* on power-up, a USB reconnect (it
  resets the Uno), the e-stop, a fault, and `release`. Cost: after any of these, someone has to
  be at the beam before it can be jogged again. Phase 3 homing removes that.
- *The motor stays on (holding) while referenced,* so the carriage can't be pushed away from
  its known position. Cost: about 1.4 W, where `SYSTEM_DESIGN.md` allowed for motor off at idle.
- *Only `jog` keeps the motor moving.* Other commands don't count as the heartbeat, so a
  dashboard polling `status` can't keep the carriage running after the phone has dropped off.
- *Slow near the ends:* 25 mm/s within 100 mm of either soft limit, in both directions.
- *The e-stop latches.* Releasing the button does nothing until `reset`, then `zero`.
Reopen: at the bench test, or when homing replaces `zero`.
