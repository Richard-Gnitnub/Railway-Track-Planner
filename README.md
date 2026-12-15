# Railway Track Planner

Railway Track Planner keeps a model railway’s accepted geometry in version-controlled data. A local edit pins the accepted revision, changes only the declared scope, checks the result, and generates a candidate with evidence for review.

## Project progress

| Workstream | Status | Evidence and next milestone |
| --- | --- | --- |
| Local editing and regression | Verified | The synthetic edit reproduces from the accepted hash and preserves fixed geometry. [Before/after evidence](docs/evidence/demo/README.md) |
| Maryport R13 | Accepted nominal alignment | Inspect nine track elements, eight turnout toes and the radius schedule. [Interactive plan](playbook/assets/maryport-r13-plan.html) · [Accepted state](layouts/maryport/state.json) · [Replay](layouts/maryport/historical-xo3/README.md) |
| Maryport turnout and lift-out operation | Modelled on R13 | Eight turnout toes connect explicit routes. Both main lines cross the fitted insert with the door closed. Removing the insert blocks both spans and clears the nominal door sweep. [Review](docs/evidence/maryport-r13/README.md) |
| Maryport XO3 native fit | Both vee forms tested | The regular 1:7.10 automatic-entry pair fits the frozen connector best. The raised-track build uses the board seam as a drawing reference. Switch and crossing detail remains open. [Illustrated fit](playbook/maryport-xo3-full-fit.md) |
| Barrow R17 | Native source verified | Approved FreeCAD source and independent constraints retained. Planner port mapping remains open. [Barrow source](layouts/barrow/README.md) |
| Pointwork planning playbook | Illustrated planning and build checks | Switch and crossing geometry, slews, complex formations, wheel and rail compatibility, and timbering. [Pointwork playbook](playbook/README.md) · [Timbering chapter](playbook/timbering.md) · [Worked Maryport XO3 example](playbook/maryport-xo3-worked-example.md) |
| Track arrangement playbook | Eight Futers studies and five Minories arrangements | Compare track centres, swept body clearance, standing lengths, staging depth and shared turnout routes. [Futers arrangements](docs/playbooks/PB-002-three-point.md#compare-the-futers-arrangements) · [Minories permutations](docs/playbooks/PB-001-minories-permutations.md) |
| Birmingham Moor Street | Five curved arrangements | Compare push-pull working, locomotive release, a short bay, and two ways to model the wagon lift. [Moor Street options](docs/playbooks/PB-006-moor-street-variants.md) |
| Helices and Maryport room incline | Grade and footprint compared | Four single-track helices, a two-track helix and three R13 room routes. The two-lap room route fits the grade trial. The doorway still needs a height survey. [Helix options](docs/playbooks/PB-007-helices.md) · [Maryport incline](docs/playbooks/PB-008-room-incline.md) |
| Maryport south-east oval | Clearance, support positions and staging access compared | The longer 95 mm oval keeps the 2% grade and leaves 5.9 mm nominal margin. Its support layout and two access options are ready to survey. [Support and access study](docs/playbooks/PB-007-maryport-se-helix.md#support-the-longer-oval-and-reach-the-lower-staging) · [Download clearance checker](playbook/assets/maryport-se-helix.html) |
| Maryport circular helix trials | Four south-east candidates compared | The R750 single fits the 2% grade and the 350 mm staging reach trials. The R950 and twin circle need different east-side access. [Circular support and access](docs/playbooks/PB-007-maryport-circular-access.md) |
| Maryport full-train elevator | Level transfer and staging access studied | A 1,250 mm usable tray carries the reference train 285 mm between stacked roads. The upper road is an independent cassette feed. [Elevator study](docs/playbooks/PB-009-maryport-train-elevator.md) |
| Maryport wall-side transfers | Viewing well protected | Compare under-shelf lifts with wall-side circles and ovals. The checker shows the extent of each helix projection and checks the lift berths. [Wall-side study](docs/playbooks/PB-010-maryport-wall-transfers.md) |
| Maryport east lift feed | Two level connections screened | The headshunt extension avoids new joints in the mains. The checker compares it with an in-line Up-main lift, a steep ramp and the existing door insert. [East lift connection](docs/playbooks/PB-010-maryport-wall-transfers.md#connect-the-east-lift-to-r13) |
| Maryport east coastal shelf | 500 mm shelf trial | Compare single- and double-track seafront scenes on the same widened shelf. Both keep the twin-track lift on the east straight. [Coastal shelf study](docs/playbooks/PB-010-maryport-wall-transfers.md#widen-the-east-shelf-for-the-coastal-pair) |
| Maryport Class 37 and three Mk3s | North wall-side comparison | One turnout replaces XO2, with the wall-side Up to Carlisle as its main road. Compare with the previous inner approach and the double-access trial. [North-board study](docs/playbooks/PB-010-maryport-wall-transfers.md#keep-the-wall-side-road-on-the-north-board) |
| Project skills | Available | [Maryport skills review](docs/skills-review.md) · [Git scope](.agents/skills/railway-git-scope/SKILL.md) |

## Maryport R13 track plan

[Download the interactive plan](playbook/assets/maryport-r13-plan.html) · [Two-sheet labelled plan (PDF)](playbook/assets/maryport-r13-labelled-plan.pdf)

On GitHub, choose **Download raw file** on the HTML page. Open the saved file in a browser to use it offline. Select a road, turnout or radius to zoom to it. Try **Roads → XO3 → Crossover connector** to inspect the curve between the two turnouts. Bookmark any selection to return to it.

[![Maryport R13 roads, crossovers and curve radii on the north-up room plan](playbook/assets/maryport-r13-overview.png)](playbook/assets/maryport-r13-plan.html)

**Radii** lists 33 curved sections and eight straights in model millimetres. **Min** indicates the tightest radius on a variable curve. **≈** marks an estimate. The pins locate sections and may sit away from the tightest point.

The accepted plan shows the doorway insert fitted and the original XO2 crossover. The coastal lift studies are separate investigations.

## Maryport R13 nominal operation

![Full Maryport R13 track plan and close-ups marking eight intentional turnout toes](docs/evidence/maryport-r13/junction-review.png)

The eight turnout toes define common, normal and branch legs. The permitted leg pairs are common–normal and common–branch. At XO3-YARD, the common leg leads into the goods siding. Moves between the headshunt and crossover require separate traversals via that leg. The seven historical junction flags map to these toes. [Turnout evidence](docs/evidence/maryport-r13/README.md#junctions)

![Eight turnout symbols oriented by the source, with their common, normal and branch legs labelled](docs/evidence/maryport-r13/turnout-topology.png)

![Matched-scale lift-out plans showing both fitted rail spans and their door-sweep clashes, then both disconnected spans with the deck removed](docs/evidence/maryport-r13/door-sweep-review.png)

| Lift-out state | Routes over the doorway | Door |
| --- | --- | --- |
| Deck fitted | Up and Down spans available with the door closed | An attempted opening clashes with the deck, 709.843 mm of Up track and 741.137 mm of Down track. |
| Deck removed | Up and Down spans blocked | The nominal sweep clears both fixed tracks. |

Lift the deck clear of its locating pins and stow it before opening the door. The modelled fixed-board clearance is 55.820 mm in plan. Native structural CAD gives 31.950 mm to the west bearing. [Door review and model limits](docs/evidence/maryport-r13/README.md#north-east-door)

Query the two operating states after setup.

```bash
.venv/bin/railway-plan maryport layouts/maryport/state.json --lift-out fitted --door closed
.venv/bin/railway-plan maryport layouts/maryport/state.json --lift-out removed --door open
```

Use `--lift-out fitted --door open` to report the attempted-opening clashes. To query an individual insert span, add `--from-port NE-UP.east.deck --to-port NE-UP.west.deck` or use the corresponding `NE-DOWN` ports. [Maryport operating model](layouts/maryport/operations.md)

## Fisherrow Yard on a curve

![Dimensioned Fisherrow Yard plan showing three turnouts, 50 mm goods-road centres and a locomotive pocket](playbook/assets/futers-fisherrow.svg)

Fisherrow’s 50 mm centres leave 10.4 mm between the swept test bodies. The 110 mm pocket holds a 90 mm locomotive with stopping room. [Fisherrow movement checks](docs/playbooks/PB-002-futers-originals.md#fisherrow-yard) · [All eight dimensioned studies](docs/playbooks/PB-002-three-point.md#compare-the-futers-arrangements)

## Birmingham Moor Street

![Curved passenger terminus above a low-level goods shed, with aligned plans and a section through the wagon lift](playbook/assets/moor-street-two-level.svg)

[Compare the five Moor Street plans](docs/playbooks/PB-006-moor-street-variants.md) · [Work the lower goods shed and wagon lift](docs/playbooks/PB-006-moor-street-goods.md)

## Helices and the Maryport room incline

![Four single-track helix options with their footprints, running grades and deck spacing](playbook/assets/single-track-helix.svg)

[Single- and two-track examples](docs/playbooks/PB-007-helices.md)

![Maryport south-east oval plans, railhead profiles and four cassette-feed clearance designs](playbook/assets/maryport-se-helix.svg)

[South-east oval study](docs/playbooks/PB-007-maryport-se-helix.md) · [Download the offline clearance checker](playbook/assets/maryport-se-helix.html)

![Maryport room plan and incline options showing the doorway and the consequences of taking one or two laps](playbook/assets/room-incline.svg)

[Maryport route and grade comparison](docs/playbooks/PB-008-room-incline.md)

## Maryport full-train elevator

![Maryport room plan with a full-train elevator and sections through its upper and lower docks](playbook/assets/maryport-train-elevator.svg)

[Full-train elevator study](docs/playbooks/PB-009-maryport-train-elevator.md) · [Offline elevator checker](playbook/assets/maryport-train-elevator.html)

## Maryport wall-side transfers

![Matched Maryport R13 room plans showing elevator and helix options against the fixed shelf and central viewing well](playbook/assets/maryport-wall-routes.svg)

[Wall-side study](docs/playbooks/PB-010-maryport-wall-transfers.md) · [Interactive wall-side checker](playbook/assets/maryport-wall-routes.html)

![East wall lift connections over the fixed R13 plan, comparing headshunt extension, Up-main lift and rejected ramp](playbook/assets/maryport-east-lift-r13.svg)

[East lift connection study](docs/playbooks/PB-010-maryport-wall-transfers.md#connect-the-east-lift-to-r13) · [Try the headshunt feed in the checker](playbook/assets/maryport-wall-routes.html#east-headshunt-connection)

![Wider east shelf plan and section with seafront double track in front of a cliff and the hidden lift behind](playbook/assets/maryport-coastal-shelf.svg)

[Double-track coast](playbook/assets/maryport-wall-routes.html#east-coastal-shelf-500) · [Single-track coast](playbook/assets/maryport-wall-routes.html#east-coastal-shelf-500-single)

![Two east-wall lift proposals for a Class 37 and three Mk3 coaches, with a section through the single coastal road and cliff](playbook/assets/maryport-class37-coast.svg)

[Double-access trial](playbook/assets/maryport-wall-routes.html#east-class37-double) · [Singled approaches](playbook/assets/maryport-wall-routes.html#east-class37-single)

![North-board option showing the single turnout that replaces XO2 and the revised north lift approach](playbook/assets/maryport-class37-north-wall.svg)

[Try the north wall-side option](playbook/assets/maryport-wall-routes.html#east-class37-north-wall)

## Run locally

Open this directory in PyCharm. The shared **Planner validate demo** and **Planner regression** configurations use `.venv/bin/python`. Select that interpreter for project indexing if PyCharm prompts.

```bash
./scripts/setup.sh
./scripts/check.sh
.venv/bin/railway-plan demo --output build/first-demo
```

Open `build/first-demo/full-comparison.html` or `local-comparison.html` in a browser. Both views use a common model-space frame across revisions. The output includes before and candidate SVG and PNG drawings, canonical JSON, and a change report. [Recorded example](docs/evidence/demo/report.json)

## Propose a local change

```bash
.venv/bin/railway-plan translate layouts/demo/state.json \
  'Move XO3 closer to XO1 without introducing reverse curvature.' \
  --revision R01-XO3-01 --min-radius 420 --max-radius 660 --step 10
.venv/bin/railway-plan propose layouts/demo/state.json layouts/demo/move-xo3.json \
  --output build/proposed
.venv/bin/railway-plan route build/proposed/candidate.json ARRIVAL
.venv/bin/railway-plan recover layouts/demo/state.json
```

The translator accepts the demonstrated form, stable IDs and explicit search limits. The typed request can also be authored directly. The solver currently refits a nominal line–arc–line route between fixed tangent ports. It examines a bounded radius grid and minimises longitudinal distance from its entry curve tangent point to a fixed datum. It validates affected operational paths for reverse curvature. Turnout handedness changes and detailed pointwork remain separate development items.

Use `profiles` to list nominal OO, EM and P4 profiles.
Use `path LAYOUT FROM_PORT TO_PORT` to find a shortest connected traversal for review.
For any canonical layout, use `validate LAYOUT`, `export LAYOUT DRAWING.svg`, `export LAYOUT DRAWING.png`, `verify-export LAYOUT DRAWING`, or `view LAYOUT VIEWER.html`. Add `--movement ID` to a drawing command to display one route. Use `compare BASELINE CANDIDATE --allow ELEMENT` to check edit scope independently.

## Layout records

- [Synthetic R01](layouts/demo/state.json) exercises scoped movement, clearance limits, save/reopen, and baseline recovery.
- [Maryport](layouts/maryport/README.md) recovers the owner-accepted R13 alignment. The historical R12 XO3 replay and exact source hashes are recorded.
- [Barrow R17](layouts/barrow/README.md) preserves the exact approved native source and independent constraints.

See [architecture](docs/architecture.md), [rule definitions](docs/rules.md), and [project state](docs/project-state.md) for current capability and follow-on work.
