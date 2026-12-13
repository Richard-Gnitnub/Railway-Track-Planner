# PB-005 — Headshunt and siding

## Purpose and references

Transfer wagons between sidings while keeping the running line clear during yard moves. Derive stopping and fouling limits from the model rolling stock and geometry. The RAIB Pickering report's glossary and the Signalling Record Society describe the prototype purpose of a headshunt. [RAIB Report 29/2007, glossary](https://assets.publishing.service.gov.uk/media/547c9033e5274a42900001b1/R292007_070808_Pickering.pdf#page=16), [Signalling Record Society, *Jargon*](https://www.s-r-s.org.uk/researchJargon.php).

## Inputs and connectivity

Take a fixed running line, permitted entry turnout window, wagon and locomotive lengths over couplings, coupling allowances, siding loading positions, and the longest scheduled cut. Use turnout T0 for the main-to-yard feeder. Yard turnout T1 has the headshunt on its toe and the feeder and siding lead on its two legs. Add a ladder beyond the siding lead when multiple sidings are required.

## Adjustments and constraints

Adjust T1 station, available headshunt length and siding limits subject to the accepted running line, access and board constraints. Account for the distance to clear the nearest fouling position and for the stopping allowance. At a reversal, the whole movement must stand clear so the turnout can change. Verify that a parked vehicle in a siding will stand clear of the ladder and adjacent tracks.

A dedicated headshunt permits independent work while the main line operates after the train clears the feeder. Longer storage tracks have little value if the headshunt limits each cut. Simultaneous operation depends on route resources and physical clearance. Watch for tail-end fouling, blocked release and a buffer stop drawn too close to the theoretical usable limit.

## Example and verification

A headshunt extends 320 mm from the turnout datum. Allow 30 mm to clear the turnout and 20 mm at the stop, leaving 270 mm usable. A 95 mm locomotive and two 55 mm wagons fit with 5 mm per coupled interface, totalling 215 mm. A third wagon brings the cut to 275 mm and fails.

Trace entry over T0 and T1 to the headshunt. Stop beyond the fouling limit, reverse through T1 toward the siding, uncouple, and release the locomotive to the headshunt. Reserve T0 and the feeder during entry and prove the through movement conflicts when those resources overlap. Test that the through route can run during the yard-only reversal with rolling stock clear of the feeder. A shortening mutation or longer cut must fail before the reversal, even when the route graph remains connected.
