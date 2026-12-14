# PB-002 — Gallowgate on a gradual curve

Ian Futers described a hidden sector plate beyond Gallowgate’s platform. It let the train locomotive run round its stock while a small shunter worked the parcels vans. The published layout had three turnouts and was exhibited in ScaleSeven. The track positions, road lengths and plate dimensions below belong to this 00-BF planning study. [Futers on Gallowgate](https://www.rmweb.co.uk/topic/79664-january-2014-issue/) · [*Railway Modeller*, March 2014 plan reference](https://www.rmweb.co.uk/topic/82168-railway-modeller-march-2014-contents/) · [York Model Railway Show 2014](https://www.yorkshow.org.uk/layouts-14.htm)

![Dimensioned Gallowgate-inspired plan with three curved turnouts, track centres, platform, bypass and concealed sector plate](../../playbook/assets/futers-gallowgate.svg)

## What the three turnouts do

| Turnout | Connection | Effect on moves |
| --- | --- | --- |
| **T1, B6** | Approach C to passenger platform P or bypass R | A locomotive can return from R via C to the other end of the stock on P. |
| **T2, B7** | Bypass R to parcels road G | Parcels stock can wait on G while R stays open for the run-round. |
| **T3, B8** | Parcels road G to shunter pocket H | The shunter can reach G by reversing on the parcels lead between T2 and T3. |

1. Arrive from C on P. Stop the coupled train between the green planning limits shown on the plan.
2. Uncouple the train locomotive. Align the plate to P and draw the locomotive fully onto the deck.
3. Swing the plate to R. Reverse along R through T1 to C, where the locomotive must stand clear of T1.
4. Set T1 for P. Reverse into P and couple to the other end of the standing stock.

The plate forms the far end of the run-round. The close-up shows both aligned positions. At the throat end, the locomotive reverses on the common approach. Only the light engine needs to fit each release position.

![Close-up of the platform and bypass alignments of the same sector plate](../../playbook/assets/futers-gallowgate-release.svg)

## Geometry and capacity

| Check | Candidate | Exercise limit | Result |
| --- | ---: | ---: | --- |
| Overall depth, with staging strip and concealed module | **492.0 mm** | 600 mm maximum | Pass |
| Nominal running radius, conservative bound | **606.4 mm** | 500 mm minimum | Pass |
| Passenger standing length between green ticks | 933.8 mm | 480 mm coupled train + 20 mm stopping allowance | Pass |
| Plate standing length with 8 mm reserved at each end | **134.0 mm** | 90 mm locomotive + 20 mm allowance | Pass |
| Approach clear of T1 for the return move | 666.9 mm | 90 mm locomotive + 20 mm allowance | Pass |
| Clear parcels reversal lead between T2 and T3 | 122.3 mm | 90 mm shunter + 20 mm allowance | Pass |
| Longer engine on the same plate | 134.0 mm | 130 mm locomotive + 20 mm allowance | **Fails by 16 mm** |
| Vans and shunter reversing together between T2 and T3 | 122.3 mm | 175 mm vans + 90 mm shunter + 20 mm allowance | **Fails by 162.7 mm** |

Keep R and the required part of C clear during the run-round. A vehicle standing on R can block the release even though the locomotive fits the plate. The light shunter can reverse in the parcels lead while keeping R open. A longer coupled move can require a different shunting sequence and a route through T2.

## Fit the moving road

The throat and platform follow an R4,100 datum. The turnouts use the [B6–B8 readbacks](../../playbook/assets/futers-b-turnouts.json) and R720 return curves in developed coordinates. Rolling the whole alignment around the datum preserves matched joins and spreads the curve through the whole scene. The [curved termini chapter](PB-002-curved-terminals.md#how-the-curve-and-checks-work) explains the radius bound.

The concealed module starts with the two roads 76 mm apart. Two opposite R900 arcs and straight tangents aim them at one pivot. The 150 mm straight deck swings 16° between the two approach bearings. The depth check uses the entire 363 × 130 mm module, which encloses the sweep of the assumed 34 mm wide deck. It also includes the 520 mm tangent staging road on its 48 mm wide strip.

The 76 mm approach centres leave enough straight track for the deck between the end of each arc and the pivot. With 50 mm centres and the same R900 approaches and 16° swing, only 116.7 mm remains for the 150 mm deck. The bypass and parcels roads use 66 mm centres. Parcels and the shunter pocket use 60 mm. The 24 mm platform setback leaves 4.5 mm to the swept test body.

Fit the actual curved turnouts in TrackTemplate. Recheck the wheel and rail alignment at both plate positions, end gaps, locking, provisional fouling limits, and the swept envelope of the locomotive and its couplings. The nominal depth check uses the deck dimensions and allocated enclosure. Measure the actual deck, mechanism and stock during detailed design.

Regenerate the drawings and check the nominal dimensions with `.venv/bin/python playbook/futers_studies.py`.
