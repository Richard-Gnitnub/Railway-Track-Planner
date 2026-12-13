# Maryport R13 junction and door-sweep review

**Seven historical junction findings map to eight explicit turnout toes. An attempted door opening clashes with both tracks and the fitted deck.** The nominal operating model checks both lift-out spans against the accepted R13 geometry. The original validation records what the generic checker reports from sampled centrelines. [Accepted state](../../../layouts/maryport/state.json) · [Operating model](../../../layouts/maryport/operations.md) · [Original findings](../../../layouts/maryport/validation-r13.json) · [Measured results](measurements.json)

## Junctions

The accepted R13 projection represents each main route and branch as a separate sampled centreline. The generic validator interprets contact or proximity within 0.01 mm as an unintended intersection. Tracing every contact back to the source maps all seven route pairs to eight intentional toes. The operating model supplies the corresponding common, normal and branch legs at the accepted source positions. [Topology record](../../../layouts/maryport/operations-r13.json)

| Validator pair | Source junction | Measured evidence and disposition |
| --- | --- | --- |
| Down / Platform line | T1 at (388.868, 560.084) and T2 at (388.868, 2779.916) | Two expected station turnouts. Each projected branch end is 0.001020 mm from Down. Four sampled contact points are within 0.15 mm of the intended toes in plan. |
| Down / XO1 | XO1 Down at (412.357, 523.676) | Expected outer toe. The branch end is 0.003790 mm from Down. The exact sampled contact lies next to the toe. |
| Down / XO2 | XO2 Down at (412.357, 2816.324) | Expected outer toe. The branch end is 0.003790 mm from Down. The exact sampled contact lies next to the toe. |
| Goods siding / XO3 | XO3 yard at (896.000, 357.739) | Expected nominal yard turnout. Zero exact sampled intersections. The closest sampled separation is 0.000205 mm. The toe is 0.001033 mm from the goods-siding centreline. |
| Up / XO1 | XO1 Up at (1092.197, 235.000) | Exact sampled contact at the expected inner toe. |
| Up / XO2 | XO2 Up at (1092.197, 3105.000) | Exact sampled contact at the expected inner toe. |
| Up / XO3 | XO3 Up at (1436.000, 235.000) | Exact sampled contact at the expected nominal main-side toe. |

The legacy T1, T2, XO1 and XO2 records carry native rail paths and timber outlines. Their sampled chord angles can disagree at the overlaps. The XO3 archive supplies a nominal alignment. Its centreline crosses SEAM-03 at (1335.000, 239.273), inside the nominal main-side turnout footprint. Native switch and crossing geometry, timbering, the rail joint and stock clearance still need separate checks. [Point coordinates and angles](measurements.json) · [XO3 replay](../../../layouts/maryport/historical-xo3/verification.json)

![Accepted R13 plan with detailed views marking eight turnout toes](junction-review.png)

![Eight north-up turnout schematics with common, normal and branch legs](turnout-topology.png)

The common leg pairs with the normal leg or branch. At XO3-YARD, the common leg leads into the goods siding. The headshunt and crossover occupy the other two legs, so a movement between them requires separate traversals via the common leg. [Modelled turnout directions](../../../layouts/maryport/operations.md)

## North-east door

Both clashes occur entirely on the insert. The sweep overlaps the fitted deck itself. With the insert fully removed, it overlaps neither fixed centreline nor the fixed board footprint. The accepted R13 archive preserves the relevant R12 main lines, lift-out detail, fixed rails and board outline exactly.

| Rail | Sweep overlap with deck fitted | Sweep overlap with deck removed | Nearest fixed centreline after removal |
| --- | ---: | ---: | ---: |
| Up | 709.843 mm | 0 mm | 60.000 mm |
| Down | 741.137 mm | 0 mm | 60.000 mm |

The plan gap to the fixed board footprint is **55.820 mm**. A fresh FreeCAD 1.1.4 readback of the archived R12 structural assembly, with the hardware included, gives **31.950 mm** to the fixed west bearing. The local CAD file was `maryport-r12-baseboards/Maryport_R12_Baseboards.FCStd`. The same bearing result appears in the original structural verification and the B11 trial report. These are clearances against the modelled door envelope. Actual hinge, trim and furniture, fitted lift-out handling, and physical interlocking remain unverified. [Native CAD readback and source hash](native-door-clearance.json) · [Original plan verification](../../../layouts/maryport/source/Maryport_R12_Verification.json)

With the deck fitted and the door closed, the operating model enables both track spans. An attempted door opening reports clashes with both insert tracks and the deck. Lift the deck vertically clear of its locating pins and stow it before opening the door. With the deck removed, the model blocks both spans and clears the nominal door swing. [State queries](../../../layouts/maryport/operations.md)

![Door closed with both rail spans fitted and the attempted sweep marked, beside the clear nominal sweep with both rail spans disconnected](door-sweep-review.png)

## Reproduce the plan measurements and images

Use the historical replay environment described in the [XO3 procedure](../../../layouts/maryport/historical-xo3/README.md). Run from the planner root.

```sh
MPLBACKEND=Agg PYTHONPATH=src build/maryport-xo3-replay/bin/python \
  scripts/review_maryport_r13.py build/maryport-r13-review
```
