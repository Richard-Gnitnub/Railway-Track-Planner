# PB-006 — Birmingham Moor Street

[Compare five Moor Street arrangements](PB-006-moor-street-variants.md), including passenger variants and two plans with a wagon lift.

The Great Western used electrically driven traversers at the buffer end of its Birmingham Moor Street terminus. Each of the two traversers was 60 ft long by 32 ft 10 in wide and carried three tracks at 11 ft 2½ in centres. A locomotive drew onto the middle track from a platform. The deck then carried it sideways to the outgoing road so it could leave facing the same way. Stops, deck position and signalling were interlocked. [*Great Western Magazine*, July 1910, with original drawing](https://www.warwickshirerailways.com/gwr/moorstreet-gwr-article3.htm) · [Photograph of the traverser and release road](https://www.warwickshirerailways.com/gwr/gwrms1206.htm)

The goods depot used a separate vertical system. Two 30-ton cages took wagons up to 25 ft over buffers between the goods yard and the low-level sheds. Shed B had an additional 20-ton lift. Horizontal wagon traversers and capstans distributed stock to the shed roads. [*Great Western Magazine*, May 1917, with depot section](https://www.warwickshirerailways.com/gwr/moorstreet-gwr-article2.htm)

![Birmingham Moor Street worked plan with two curved platform roads, a locomotive release road, and two traverser alignments](../../playbook/assets/moor-street-worked.svg)

## A curved two-platform terminus

The 00-BF model uses one straight, single-track deck with three indexed alignments. A B7 serves the first platform or the inner pair. A B8 then divides the second platform from the release road. The platform roads curve around an R6,600 datum before they meet the deck. Their three centreline ends share a common transverse line and their tangents are parallel. A straight deck can slide along that transverse line and match each road without rotating.

| Route from the common lead | T1, B7 | T2, B8 |
| --- | --- | --- |
| Platform P1 | Main | Outside the route |
| Platform P2 | Branch | Main |
| Release road R | Branch | Branch |

1. Arrive on P1 or P2. Stop the entire train between the marked limits and uncouple. Leave the coaches standing behind the locomotive’s stopping mark.
2. Lock the deck at the selected platform, authorise that approach and draw the locomotive fully onto the deck. The test locomotive is 90 mm over couplings. Its centred position leaves 30 mm at each physical deck end.
3. Secure the locomotive and protect all three fixed mouths before unlocking the deck. Move sideways 150 mm from P1 or 60 mm from P2. Lock again at R before opening that mouth.
4. Reverse down R and through T2 and T1 to the common lead. Take the tail of the locomotive past the provisional clearance mark 30 mm ahead of T1’s toe. Set the original platform route, change direction and couple to the other end of the coaches.

Protect any idle platform mouth even when it has no train. When R or the common lead is occupied, hold the locomotive until the route is clear. The 134 mm length between reserves accepts a locomotive up to 114 mm over couplings with the 20 mm stopping allowance. A 130 mm engine with the same allowance fails by 16 mm. A physically overhanging locomotive or an unsecured load blocks deck travel. A road that lacks a locked deck alignment remains closed.

## Dimensions and trade-offs

| Check | Measured candidate | Exercise limit | Result |
| --- | ---: | ---: | --- |
| Overall envelope, including the 760 mm staging strip and traverser module | 3,660.3 × **421.4 mm** | 600 mm maximum depth | Pass |
| Conservative running-radius floor | **724.0 mm** | 500 mm minimum | Pass |
| P1 and P2 coupled standing lengths | 937.7 and 925.2 mm | 720 mm train + 20 mm allowance | Pass |
| Straight staging road C | 760 mm | 720 mm train + 20 mm allowance | Pass |
| Common lead clear of the throat | 933.9 mm | 90 mm locomotive + 20 mm allowance | Pass |
| 150 mm deck with an 8 mm reserve at each end | 134 mm | 90 mm locomotive + 20 mm allowance | Pass |
| P1/P2 and P2/R track centres | 90 and 60 mm | 6 mm minimum body gap for the test stock | Pass at 51.7 and 21.7 mm |
| Island edge setback from either track centre | 24 mm | 3 mm minimum body clearance for the test stock | Pass at 4.9 mm each side |

The P1–P2 spacing leaves a 42 mm wide island. The drawing uses the playbook’s generic 44.67 mm centres for the comparison row. Moor Street’s prototype traverser tracks scale to 44.83 mm at 4 mm/ft. On the 60 mm centres between P2 and R, a conventional regular B8 release crossover would span about 664 mm toe to toe in the developed geometry before adding the clear locomotive berth beyond it. The traverser module takes 165 mm beyond the fixed rail mouths and up to 222 mm across them. It puts the capacity limit on the moving deck and concentrates both platform releases in one mechanism. [Regular-vee crossover geometry](../../playbook/configurations.md) · [Gallowgate’s pivoting alternative](PB-002-gallowgate-worked.md#fit-the-moving-road)

The generator checks the 1 mm nominal end gap and exact common tangent at all three stops. The clearance figures use 260 × 37 mm test bodies with pivots 186 mm apart. At detailed design, fit the turnouts and confirm the wheel, body and coupling envelopes in TrackTemplate. Use the actual longest locomotive to check end gaps, the depth of the mechanism below the deck and the physical stop at each fixed road. Test registration, electrical continuity and the movement interlocks before running stock over the joints.

Regenerate the illustration with `.venv/bin/python playbook/moor_street_worked.py`. Add `--check` to check the geometry, release logic and stored artwork.
