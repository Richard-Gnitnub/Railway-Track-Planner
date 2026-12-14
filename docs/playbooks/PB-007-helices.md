# PB-007 — Single- and two-track helices

Start with the railhead rise, the space at both mouths and the longest train that will use the connector. Measure the height of the tallest vehicle in running condition. Locate the approach roads, level holding sections and recovery access before fitting the core. The worked 00-BF examples use a **270 mm railhead rise** and an illustrative **2.00% grade target**. Treat the target as a planning comparison. Traction and train length depend on the stock, radius and grade together. [NMRA layout planning guidance](https://www.nmra.org/beginners-guide-part-2-layout-planning)

## Choose pitch, radius and number of turns

| Quantity | Calculation |
| --- | --- |
| Pitch between adjacent laps | Total core rise ÷ number of turns |
| Horizontal run per turn | `2π × centreline radius` for a circle. Add the lengths of both straights for an oval. |
| Horizontal core run | Run per turn × number of turns |
| Core grade | `100 × rise ÷ horizontal core run`. Equivalently, `100 × pitch ÷ run per turn`. |
| Nominal clear height | Pitch minus railhead-to-underside stack. Measure any lower bracket, wiring or joint separately. |
| Outside deck diameter | `2 × (centreline radius + outer deck margin)`. For an oval, add the length of one straight to the diameter to get the length. |

The stack includes the upper rail, track base, underlay and subroadbed down to the underside of the deck. The examples allow 12 mm for that assembly. With a 90 mm pitch, the nominal space below it is 78 mm. A 70 mm stock envelope leaves 8 mm before any further protrusion or allowance. A 9 mm bracket in that swept space reduces the clearance to 69 mm and fails the 70 mm case.

## Four single-track choices

![Four single-track helix options showing their relative footprints, grades, mouth positions and deck clearances](../../playbook/assets/single-track-helix.svg)

| Core | Turns | Pitch | Horizontal run | Grade | Clear height | Deck footprint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R600 circle | 3 | 90 mm | 11.31 m | 2.39% | 78 mm | Ø 1,300 mm |
| R750 circle | 3 | 90 mm | 14.14 m | 1.91% | 78 mm | Ø 1,600 mm |
| R950 circle | 2½ | 108 mm | 14.92 m | 1.81% | 96 mm | Ø 2,000 mm |
| R600 oval | 3 | 90 mm | 13.50 m | 2.00% | 78 mm | 1,665 × 1,300 mm |

The deck extends 50 mm to either side of the track centreline in these sketches. The R600 circle trades a small footprint for a grade above the target. At that radius, four turns would reduce the grade to 1.79% but leave only 55.5 mm nominal clear height. At 90 mm pitch, a circle needs a centreline radius of about 716 mm to meet 2.00%. The oval uses two 365.0 mm straights on each lap to meet the target at R600. The extra length goes along one axis and leaves the deck width at 1,300 mm.

Three full turns put both mouths at the same plan station, at different heights. Two and a half turns put the upper mouth on the opposite side with the opposite tangent direction. Place the entrances and exits before choosing the turn count. A single turn gaining all 270 mm at 2.00% needs 13.50 m of horizontal route. In a circle that is about 4.30 m centreline diameter. An around-room incline can accumulate the same run along walls and around corners if the developed route and the room access fit.

Reserve the single track for one train until its tail clears the far end and any approach points. Keep waiting trains on level holding roads. Use the longest intended train over couplings plus a stopping allowance to size each holding road. A 720 mm set with 20 mm allowance needs 740 mm of usable length at each end.

## Two concentric tracks

![Two-track helix with R750 and R810 roads, a vertical section and the grade and passing clearance on each road](../../playbook/assets/two-track-helix.svg)

| Road | Turns | Pitch | Horizontal run | Grade |
| --- | ---: | ---: | ---: | ---: |
| Inner R750 | 3 | 90 mm | 14.14 m | 1.91% |
| Outer R810 | 3 | 90 mm | 15.27 m | 1.77% |

Both tracks rise by the same amount each turn. The shorter inner road has the greater grade. The roads use 60 mm track centres and a 40 mm margin at each edge of the deck. The resulting ring is 140 mm wide and 1,700 mm across. The level difference between laps gives the same 78 mm nominal under-deck clearance on either road.

At R750 and R810, rigid 260 × 37 mm bodies with 186 mm between pivots have a conservative nominal plan-view passing gap of 12.4 mm at 60 mm centres. The calculation compares the inner vehicle’s outward envelope with the outer vehicle’s inward envelope. Use the actual stock outlines, overhangs and couplings at the mouths and on any transition. [Body-envelope method](../../playbook/configurations.md#check-the-swept-stock-then-mark-the-fouling-point)

Assign the outer road to uphill trains when the approach routes permit it. Two opposing trains can use the separate roads if their swept envelopes and approach moves are clear. If either end has a shared lead or crossover, include it in the conflict check. Keep each occupied road reserved until the train is clear of the approach points and the route can be released.

## Fit approaches and verify the candidate

1. **Account for the approaches.** Tabulated grades and lengths cover the constant-grade core. Measure the horizontal run and rise of every vertical ease separately. If the layout fixes the total rise between level tracks, include the ease rises in that total. For example, two 300 mm linear transitions from and to level at a 2.00% core grade contribute 6 mm of rise between them. That uses 600 mm of route for the same climb as 300 mm at full grade. [NMRA layout planning guidance](https://www.nmra.org/beginners-guide-part-2-layout-planning)
2. **Check the closest approach of the decks.** Compare railhead height with the underside above at the same plan location, especially where the approach crosses a turn or the pitch varies. Check brackets and joints along that swept route. Leave space for access, stock retrieval and the approaches outside the plotted deck footprint.
3. **Test the limiting train.** Run the longest intended set uphill from rest and downhill through both transitions. Check the shortest and tallest vehicles, coupler swing, body throw and the clear holding road at both ends. For bidirectional running, repeat the tests in each direction and reserve the connector until the tail is clear.
4. **Fit the detailed geometry.** Record the mouth positions, bearings, railhead heights, grade limits and obstruction envelopes. Use these datums for the detailed TrackTemplate drawings and CAD.

Regenerate the drawings with `.venv/bin/python playbook/helix_comparison.py`. Add `--check` to verify both committed SVGs.

The [worked Maryport south-east oval](PB-007-maryport-se-helix.md) tests three approaches against the accepted R13 board outline. The [circular access study](PB-007-maryport-circular-access.md) checks the three single-track circles and the twin-track circle against the same room. The interactive checker shows stock clearance, support positions and staging access.

The [Maryport train elevator study](PB-009-maryport-train-elevator.md) compares the longer oval with a level full-train transfer to the same lower staging height.

The [wall-side comparison](PB-010-maryport-wall-transfers.md) measures how far each circle and oval projects into the Maryport viewing well.
