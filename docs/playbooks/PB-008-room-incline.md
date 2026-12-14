# PB-008 — Maryport room incline

For a concentrated alternative to an around-room route, see the [south-east oval and approach study](PB-007-maryport-se-helix.md).

Maryport can gain **169 mm on one door-clear run** at a 2% grade. A single full lap gains 199 mm at the same grade and crosses the doorway. Reaching the example 270 mm rise at 2% or less takes two laps in the drawn corridor. The two-lap option passes the grade test at 1.33%, with two levels of track through the doorway.

![Maryport room plan showing the proposed open run, full-lap connection, door sweep and relative incline profiles](../../playbook/assets/room-incline.svg)

Download the [offline incline calculator](../../playbook/assets/room-incline-calculator.html) and open it in a browser. Change the target rise, core grade limit or length of the easing at each end.

## Survey and trial geometry

The study uses the accepted **2,750 × 3,340 mm** Maryport R13 room outline and north-east door sweep. Grey lines in the figure show the existing main lines for reference. Each option adds an independent route with its centreline 100 mm in from the walls and four available R650 corners. The open run starts on the north wall, turns round three corners and stops on the east wall before the door approach. The full laps join its two ends in plan. Their landings share the start's plan position at different levels. The study leaves the accepted alignment and existing lift-out intact. [Accepted state](../../layouts/maryport/state.json) · [R13 acceptance and geometry hash](../../layouts/maryport/decisions/r13-owner-baseline.json)

The trial profile starts and ends level. Grade changes linearly over 300 mm at each end, so the two easements together contribute the same rise as one 300 mm length at the core grade. Calculate rise as `core grade × (plan run − 300 mm)`, using the grade as a decimal. A 270 mm rise at 2% needs 13.80 m of plan run with these easements. Even the bare-wall perimeter is only 12.18 m, before offset and rounded corners take length out of the lap. [NMRA grade and vertical-easement planning guidance](https://www.nmra.com/beginners-guide-part-2-layout-planning#best-practices-for-layout-design)

| Route | Plan run | Rise at 2% | Grade for 270 mm | Test against both trial targets |
| --- | ---: | ---: | ---: | --- |
| Open around three corners | 8.75 m | 169.1 mm | 3.194% | Fails grade. Centreline clears the modelled door sweep in plan. |
| One full lap | 10.26 m | 199.3 mm | 2.710% | Fails grade. One doorway crossing. |
| Two full laps | 20.53 m | 404.6 mm | 1.335% | Passes grade. Two doorway crossings require a workable opening arrangement. |

The open-run centreline stays at least **107.5 mm** from the door sweep in plan. Centreline distances use the R13 survey polygon and an allowance for the 5 mm maximum sampling step. The section marked “Door” in the profile includes a trial 75 mm band either side of that polygon, with a conservative extension for sampling. Track, stock and supports need their own swept envelopes.

For comparison, R13's Down main is 9.30 m with the deck fitted and 8.42 m with the insert removed. The Up main is 8.94 m fitted and 8.11 m with the insert removed. At the same 2% and with the same easing, those fixed lengths would provide about 162 mm and 156 mm of rise. These figures measure existing plan length. Both mains keep their accepted alignments. [Existing lift-out and door operation](../../layouts/maryport/operations.md#door-and-lift-out)

## What the two-lap result requires

At the 270 mm target, the two-lap route has a minimum **135 mm railhead-to-railhead pitch** at identical plan positions. The actual separation varies along the route because only the initial lower and final upper stretches have eased grades. An illustrative 12 mm upper railhead-to-underside stack leaves a nominal **123 mm** at the tightest repeated plan position. Brackets, beams, wiring and actual track build-up reduce this allowance where they project down. The width needed to reach the rails also depends on where the two decks sit relative to the existing tracks and supports. [Helix and deck-clearance comparisons](PB-007-helices.md)

The two protected doorway sections put railheads about **122–135 mm** and **259–270 mm** above the lower landing. Survey the absolute railhead levels, full door leaf and head height, and removal or lift path at each crossing. The current lift-out serves the existing R13 mains only. A new graded span needs a repeatable fit across both track joints and a way to keep trains clear when the span is unavailable.

The **2%** trial tests geometry. Check traction and restart capability around R650 with the intended locomotive and consist, including the effect of coupler forces on curves and grade transitions. Locate the approach connections and check close passages over or beside the existing mains, turnout access, furniture, supports and reach to stalled stock before choosing a corridor. Use TrackTemplate for detailed alignment, horizontal transitions, landing geometry and construction drawings.

## Reproduce the study

```sh
.venv/bin/railway-plan recover layouts/maryport/state.json
.venv/bin/python playbook/room_incline_study.py --check
```

The generator verifies both checked-in assets and reports the lengths, grades, door bands and pitch in the terminal. It reads the accepted survey and obtains the existing lift-out lengths from the hash-pinned operating model. [Study generator](../../playbook/room_incline_study.py)
