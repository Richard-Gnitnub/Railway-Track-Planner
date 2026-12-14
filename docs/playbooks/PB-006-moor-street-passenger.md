# Moor Street — Auto-trains and a third platform

Moor Street handled auto-trains that could reverse with the locomotive still coupled. A photograph shows an auto-fitted 517 class tank and trailer on a Moor Street service. The station also had a short No. 1 bay. These adaptations use those features to make two different operating layouts. Their model road names identify the new plans. [Moor Street auto-train service](https://www.warwickshirerailways.com/gwr/gwrhg3895.htm) · [Short bay and the high-level goods shed](https://www.warwickshirerailways.com/gwr/gwrms1706.htm)

Both plans use 00-BF, a curved station datum and a tangent staging strip. Full length and depth include staging and, where fitted, the complete traverser envelope. The running-radius floor bounds the mapped turnout, its return and the scenic curves. Body-clearance checks use the playbook's 260 × 37 mm test vehicle with 186 mm between pivots.

## Two auto-train berths

![Curved two-berth Moor Street with one B7 turnout, an island platform, fixed buffers and one staging lead](../../playbook/assets/moor-street-auto-train.svg)

One B7 feeds two roads spaced at 80 mm centres around an R3,700 scenic datum. The 32 mm island has each edge 24 mm back from the nearest track centre. Both roads terminate at fixed buffers. A coupled push-pull train, steam railmotor or suitable later unit turns back when the driver changes ends.

| Check | Result |
| --- | ---: |
| Overall length × depth | **1,999.5 × 263.1 mm** |
| Conservative running-radius floor | **663.2 mm** |
| Auto-train standing length in A1 / A2 | 553.2 / 541.5 mm |
| Common staging C | 520 mm |
| Body gap at 80 mm centres | 40.8 mm |
| Minimum body gap at the island | 4.4 mm |

1. Bring a 480 mm train from C into A1 on the main leg. Stop clear of the throat with the 20 mm allowance.
2. Keep the train berthed while a following service arrives on A2 via the branch. Wait until the second train and the route have cleared the common lead.
3. Change driving ends, set the route from A1 and take the train back into C. Each movement through the throat takes its own turn.

Staging sets the maximum train length at 500 mm with the 20 mm allowance. A 530 mm unit therefore fails the complete movement by 30 mm at C. A conventional loco-hauled set needs a second engine or a release road to work an engine-first departure. The [two-platform traverser plan](PB-006-moor-street.md) gives it that release.

## Two long platforms and a short outside bay

![Moor Street with a short outside bay, two curved long platforms, a locomotive release road and the two traverser positions](../../playbook/assets/moor-street-three-platform.svg)

A B6 branches off the common lead into the separate bay B before the B7/B8 ladder. P1 and P2 follow the R9,300 scenic datum and use the same translating deck for locomotive release as the two-platform study. The outer bay ends short of the concourse. Its trains stay coupled and reverse in the bay. The model adapts the prototype's short bay and traverser working. [Photograph of the bay](https://www.warwickshirerailways.com/gwr/gwrms1706.htm) · [1910 GWR traverser description](https://www.warwickshirerailways.com/gwr/moorstreet-gwr-article3.htm)

| Destination from C | TB, B6 | T1, B7 | T2, B8 |
| --- | --- | --- | --- |
| Bay B | Branch | Outside route | Outside route |
| Platform P1 | Main | Main | Outside route |
| Platform P2 | Main | Branch | Main |
| Release road R | Main | Branch | Branch |

| Check | Result |
| --- | ---: |
| Overall length × depth | **4,167.3 × 485.0 mm** |
| Conservative running-radius floor | **749.5 mm** |
| Bay B standing length | 604.3 mm |
| P1 / P2 standing length | 835.1 / 827.1 mm |
| Common staging C / usable loco reversal clear of TB | 760 / 881.9 mm |
| Traverser throw / usable deck | 150 / 134 mm |
| Centres B–P1 / P1–P2 / P2–R | 75 / 90 / 60 mm |
| Body gaps at those centres | 37.1 / 52.1 / 22.1 mm |
| Minimum body gap at a platform edge | 5.0 mm |

A 480 mm auto-train can stand in B while a 720 mm loco-hauled set stands in P2, both with a 20 mm stopping allowance. Draw the locomotive from P2 onto the aligned and locked deck, secure it, protect all three mouths and slide the deck 60 mm to R. Lock at R, reverse through the ladder and clear the TB toe on C. Set P2 and reverse back to the coaches. The bay remains open for standing stock during release. Both services require the same common lead, so a bay departure waits until the locomotive clears C.

Bay B fails the 720 mm set plus 20 mm allowance by 135.7 mm. Its fixed end has no route to the traverser. A 90 mm engine with 20 mm allowance passes on the main deck and reversing lead. R stays blocked until the deck locks, and an overhanging load blocks deck travel.

The 604.3 mm bay can also accept a roughly 560 mm steam railmotor and trailer with 20 mm stopping room if the model couplings keep their measured length within 584.3 mm. The two-road auto-train plan would need longer berths and staging for that pair. [Moor Street steam railmotor and trailer](https://www.warwickshirerailways.com/gwr/gwrms1704a.htm)

Use TrackTemplate to fit the B6–B8 switches, transitions, actual stock swept envelopes and fouling marks. Regenerate both drawings with `.venv/bin/python playbook/moor_street_passenger.py`. Add `--check` to verify the stored SVGs, route logic, fixed-end reversals and traverser alignment.
