# PB-002 — Futers-style three-turnout arrangements

Start with the train moves the layout needs. Add or reposition a turnout when it buys a required berth, a working route or room for a reversal.

## Start with the one-turnout fork

Chris Mears reads Ian Futers’s Victoria Park and Newcastle Haymarket as variations on a tuning fork. A self-propelled unit comes from staging C into berth A. To use B after unloading, it draws back into C until it clears the turnout, then reverses into B. A and B each connect to C through the shared turnout. Mears uses a three-coach train as a unit of length and explores multiple-unit arrivals, departures and joining sets. In a follow-up sketch he adds a second turnout and a siding for a station pilot to move stock. [Prince Street, *Track planning from Gladstone to Victoria Park*](https://princestreet.wordpress.com/2011/12/07/track-planning-from-gladstone-to-victoria-park/) · [Prince Street, *Prince Street by two turnouts*](https://princestreet.wordpress.com/2011/12/19/prince-street-by-two-turnouts/)

## What each arrangement buys

These six schematics are original planning examples. Dots mark turnout positions. Letters name roads and leads to use in the movement checks.

![Six arrangement schematics showing a tuning fork, a pilot spur, a service ladder, paired forks, a run-round, and a reverse-entry yard](../../playbook/assets/three-turnout-arrangements.svg)

| Arrangement | Place the turnouts | Choose it when | Check the limiting move |
| --- | --- | --- | --- |
| **One-turnout fork** | T1 splits staging C into berths A and B. | Self-propelled trains use either berth. | A to B needs a reverse beyond T1 on C. Check the full train clears T1. Both roads share the same arrival and departure path. |
| **Two turnouts with a pilot spur** | T1 forms the fork. T2 splits the B arm into B and pilot spur S. | A station pilot needs a place to wait and a route to the stock. | Prove the pilot can reach the intended coupling end while other trains stand clear. Access to S gives a parking road. Engine release still needs a worked stock exchange or other route. |
| **Three-turnout service ladder** | Put T2 and T3 on the same fork arm. T2 separates B from the service lead. T3 divides that lead into S1 and S2. | The second passenger road needs two separate service destinations, such as parcels and empty stock. | Check usable length in A and B. Moves from S1 or S2 share the service lead through T2, and all staging moves share T1. |
| **Three-turnout paired forks** | Put T2 and T3 on separate arms. They form A1 and A2 on one arm and B1 and B2 on the other. | Each arm needs a pair of roads, such as a passenger berth and a stabling road. | Transfers between the A and B groups reverse via C. A move confined within one arm can use its own lead if the full move clears that arm’s turnout. |
| **Three-turnout run-round** | T1 divides C into standing road P and bypass R. T2 rejoins P and R at far release lead H. T3 adds spur S from R. | The same locomotive must change ends around its stock. | Park vehicles between the fouling limits on P. Both C and H must hold the uncoupled locomotive clear of their turnouts. Keep R clear past T3. |
| **Three-turnout reverse-entry yard** | Put H on T1’s common leg. Staging C and the yard lead meet it on the other legs. T2 and T3 lead to Y1, Y2 and Y3. | The intended shunt can enter H and reverse into the yard. | C to the yard requires two traversals via H. Size H for the actual reversing move. A light engine needs its own length plus an allowance. A coupled move needs the measured length of the whole cut plus an allowance. |

With one approach, no loop and all turnouts facing arriving trains, three turnouts give four directly reachable terminal roads. T1 divides them **one plus three** in the ladder or **two plus two** in the paired forks. For a reversing yard, put staging and the yard lead on T1's two legs. For a run-round, use two turnouts to split and rejoin the two roads. Mirroring the arrangement or curving the approach preserves its route choices. Recheck capacity and minimum radius on the new alignment.

Work the engine change into the timetable. Mears used a station pilot to take the outgoing train, leaving the arriving engine to become the next pilot. That operating choice can make a compact fork work for locomotive-hauled stock. Check access to the coupling end and to the pilot's berth in the order each road becomes free. [Prince Street, *First operating sessions and reflections*](https://princestreet.wordpress.com/2013/02/18/first-operating-sessions-and-reflections/)

## Worked movement and capacity checks

Use the applicable stock and clear limits for the model. These figures illustrate the test in model millimetres. Measure usable length between the relevant fouling point and stopping limit, or between both fouling limits on a standing road.

| Test | Pass | Failure worth checking |
| --- | --- | --- |
| **Passenger fork transfer** | A 480 mm unit plus 20 mm stopping allowance fits 520 mm berths at both A and B and a 520 mm clear lead on C. It clears T1 before reversing and reaches B. | B at 495 mm fails the 500 mm berth requirement by 5 mm even though it is reachable. Occupied C prevents the transfer. |
| **Run-round of standing stock** | Stop with 420 mm of stock within the 440 mm standing length on P, allowing 10 mm. The 90 mm locomotive plus 10 mm allowance fits the 105 mm lead H and the 120 mm clear length on C. Uncouple, draw into H, reverse through R into C, then reverse into P to couple at the other end. | H at 95 mm fails the 100 mm release requirement by 5 mm. Stock standing in R can also block the run-round even with both leads clear. |
| **Yard entry with a cut** | A measured 280 mm coupled move plus 10 mm stopping allowance fits H at 300 mm. Bring the entire move clear of T1, then reverse through T1 to the required yard road. | H at 285 mm fails the 290 mm requirement by 5 mm. A direct C-to-yard move fails because both roads meet T1 on its two legs. |

Record the approach and staging arrangement, longest scheduled train, stock lengths after uncoupling, stopping allowances and the timetable or shunting sequence. Rerun the chosen moves with the expected roads occupied. Mark every point where a movement must reverse or stand clear. Use TrackTemplate for the detailed drawing and CAD. Review the candidate’s sweep, clearances and usable lengths against those requirements.

The [dimensioned ladder example](PB-002-worked-ladder.md) fits measured B6–B8 templates to a shelf and compares radius and standing length on the same drawing scale.

## Compare the Futers arrangements

Use the move the layout needs to choose a starting plan. All eight studies show measured centres, calculated body clearances and standing lengths. Depth includes staging and the complete sweep of any movable deck.

| Dimensioned study | Move the plan illustrates | Depth | Running-radius floor |
| --- | --- | ---: | ---: |
| [Victoria Park](PB-002-curved-terminals.md#victoria-park) | A station pilot works from a pocket beside unequal berths on a single approach. | 443.5 mm | 542.0 mm |
| [Newcastle Haymarket](PB-002-curved-terminals.md#newcastle-haymarket) | Two approaches serve an island platform. One approach provides the reversal between platform faces. | 493.5 mm | 539.9 mm |
| [Gallowgate](PB-002-gallowgate-worked.md) | A hidden sector plate lets the train engine reach the bypass beyond the platform. | 492.0 mm | 606.4 mm |
| [Fisherrow Yard](PB-002-futers-originals.md#fisherrow-yard) | Two locomotives use the Victoria Park arrangement to hand over wagons in a harbour goods yard. | 336.4 mm | 554.3 mm |
| [Ashleigh](PB-002-futers-originals.md#ashleigh) | A compact branch terminus shares passenger and goods workings with a cattle dock. | 366.9 mm | 631.8 mm |
| [Glen Bogle](PB-002-futers-originals.md#glen-bogle) | Dedicated goods roads and a three-road traverser support mixed traffic. | 547.0 mm | 648.8 mm |
| [East Surrey’s double-track Victoria Park](PB-002-futers-adaptations.md#victoria-park-with-a-double-track-approach) | A fourth turnout enables a second approach. | 423.5 mm | 667.5 mm |
| [Chris Mears’s Haymarket tram terminal](PB-002-futers-adaptations.md#newcastle-haymarket-as-an-n-scale-tram-terminal) | Self-propelled trams use a symmetrical turnout to reach both faces. | 327.2 mm | 549.7 mm |

## How the dimensioned studies are checked

- **Running geometry.** The studies use 00-BF at 16.5 mm gauge, with a 500 mm minimum running radius and a 600 mm maximum depth. Ordinary turnouts use B6–B8 readbacks. The tram terminal uses a bespoke symmetrical fork with a developed 1:6 crossing angle. Fit the finished gauge faces, switch details and construction dimensions in TrackTemplate. [Turnout readbacks](../../playbook/assets/futers-b-turnouts.json) · [00-BF dimensions](https://85a.uk/00-sf/dimensions.php)
- **Centres.** Use 50 mm as the starting point for adjacent 00-BF roads. Measure normal to the tracks. On concentric curves this is the radial difference. Provide wider spaces where a platform, the turnout alignment, or a moving deck needs them. The drawings also compare a 44.67 mm pair at the tightest measured parallel radius in each study. That is the 4 mm-scale six-foot-way reference. [Templot spacing](https://85a.uk/templot/archive/topics/topic_2945.php) · [Templot spacing by road use](https://85a.uk/templot/archive/topics/topic_2894.php)
- **Passing and platform gaps.** Roll a rigid 260 × 37 mm body with pivots 186 mm apart. Use the inner road’s outer corner and the outer road’s inner mid-body as the facing extremes. The difference gives the smallest radial gap for independent positions along the curves. Allow 6 mm between test bodies and 3 mm between a body and a platform edge in this exercise. Where a platform sits between the tracks, the body-to-body figure includes the space occupied by that platform. Read the separate clearances to each face. [Templot dummy vehicle tool](https://85a.uk/templot/companion/dummy_vehicle_tool.php) · [NMRA clearance derivation](https://www.nmra.org/sites/default/files/standards/sandrp/General/TN/tn-7_track_center_and_obstacle_clearance_methodology_jul_2017.pdf#page=14)
- **Standing room.** Measure between the drawn limits along the running centre-line. A light engine needs its length plus stopping room. A coupled reversal needs the full cut clear of the turnout. Confirm fitted fouling limits, stock sway, couplings and any nearby structures with the real stock in TrackTemplate.

Regenerate the drawings with `.venv/bin/python playbook/futers_studies.py`. Add `--check` to verify the committed drawings and calculations.

## Compare the published layouts

East Surrey N Gauge discusses three layouts by Ian Futers and illustrates a later curved Haymarket iteration. Mears’s Victoria Park studies show how a broad S-curve consumed room for pointwork. He tried placing the three turnouts first, then fitted the platforms to that arrangement. Use the same train and staging constraints when comparing the straight and curved footprints. [East Surrey N Gauge, *The three-point trick*](https://esngblog.com/2020/10/27/the-three-point-trick/) · [Prince Street, *Variations on Victoria Park*](https://princestreet.wordpress.com/2013/08/20/variations-on-victoria-park/)

- **Newcastle Haymarket.** Two roads flank an island platform. One staging road continues directly into a platform road. A second staging road forks and can serve either platform road. A short stub extends the other platform road towards staging. The later O-gauge iteration shows how curves can change the scene and turnout siting. [Haymarket plan](https://esngblog.com/wp-content/uploads/2020/10/20201027_135549.jpg) · [Curved Haymarket photo](https://esngblog.com/wp-content/uploads/2020/10/20201027_135749.jpg)
- **Victoria Park.** A single road enters under a bridge. The plan shows two passenger faces with different capacities, a parcels road and a short throat siding. A forum discussion describes extending that siding into staging to gain a run-round. Count any extra connections in the staging arrangement when evaluating the move. [Victoria Park plan](https://esngblog.com/wp-content/uploads/2016/12/victoria-park-actual.png) · [Victoria Park operating variants](https://www.rmweb.co.uk/topic/183632-ian-futers-victoria-park-plan/)
- **Fisherrow Yard.** Three yard roads, an approach from staging and a short opposing stub give a compact freight arrangement. The annotated reproduction describes a two-locomotive wagon exchange. [Fisherrow plan](https://esngblog.com/wp-content/uploads/2016/12/fishellow.jpg) · [Nottingham exhibition listing](https://www.rmweb.co.uk/topic/49458-nottingham-east-midlands-model-railway-exhibition-2012/) · [Rail & Model, *Model Rail Scotland 2013*](https://www.youtube.com/watch?v=RpT7PhOPc6o)

Readers index the original *Railway Modeller* articles to June 1994 for Haymarket, December 2008 for Victoria Park and September 2012 for Fisherrow. [Haymarket article discussion](https://www.rmweb.co.uk/topic/96294-newcastle-haymarket-in-railway-modeller/) · [Victoria Park article discussion](https://www.rmweb.co.uk/topic/65548-victoria-park-terminus-0-gauge-on-railway-modeller/) · [Fisherrow article discussion](https://www.rmweb.co.uk/topic/60141-railway-modeller-september-issue/)
