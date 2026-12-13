# Maryport R13 junction and door-sweep review

**Seven junction findings are modelling artefacts. Two door findings are real clashes if the door is opened with the deck fitted.** The removable deck is the intended means of clearing the doorway. This review uses the accepted nominal R13 geometry and the exact owner-designated archive member. The original validation remains available as a record of what the generic checker reports. [Accepted state](../../../layouts/maryport/state.json) · [Original findings](../../../layouts/maryport/validation-r13.json) · [Measured results](measurements.json)

## Junctions

The R13 projection represents each main route and branch as a separate sampled centreline. It lacks explicit turnout topology at these toes. The generic validator interprets that contact, or proximity within 0.01 mm, as an unintended intersection. Tracing every contact back to the source maps all seven route pairs to eight intentional toes. There is no separate sampled crossing away from those toes.

| Validator pair | Source junction | Measured evidence and disposition |
| --- | --- | --- |
| Down / Platform line | T1 at (388.868, 560.084) and T2 at (388.868, 2779.916) | Two expected station turnouts. Each projected branch end is 0.001020 mm from Down. Four sampled contact points are within 0.15 mm of the intended toes in plan. |
| Down / XO1 | XO1 Down at (412.357, 523.676) | Expected outer toe. The branch end is 0.003790 mm from Down. The exact sampled contact lies next to the toe. |
| Down / XO2 | XO2 Down at (412.357, 2816.324) | Expected outer toe. The branch end is 0.003790 mm from Down. The exact sampled contact lies next to the toe. |
| Goods siding / XO3 | XO3 yard at (896.000, 357.739) | Expected nominal yard turnout. Zero exact sampled intersections. The closest sampled separation is 0.000205 mm. The toe is 0.001033 mm from the goods-siding centreline. |
| Up / XO1 | XO1 Up at (1092.197, 235.000) | Exact sampled contact at the expected inner toe. |
| Up / XO2 | XO2 Up at (1092.197, 3105.000) | Exact sampled contact at the expected inner toe. |
| Up / XO3 | XO3 Up at (1436.000, 235.000) | Exact sampled contact at the expected nominal main-side toe. |

The legacy T1, T2, XO1 and XO2 records carry native rail paths and timber outlines. Their sampled chord angles can disagree at the overlaps. Future port mapping should use the source turnout legs and verified mates. The XO3 archive supplies a nominal alignment. Its centreline crosses SEAM-03 at (1335.000, 239.273), inside the nominal main-side turnout footprint. Native switch and crossing geometry, timbering, the rail joint, stock clearance and the movement toward the headshunt still need separate checks. The near-contact distances are measurements of this source. The 0.01 mm tolerance remains unchanged. [Point coordinates and angles](measurements.json) · [XO3 replay](../../../layouts/maryport/historical-xo3/verification.json)

![Accepted R13 plan with detailed views marking eight turnout toes](junction-review.png)

## North-east door

Both clashes occur entirely on the insert. The sweep overlaps the fitted deck itself. With the insert fully removed, it overlaps neither fixed centreline nor the fixed board footprint. The accepted R13 archive preserves the relevant R12 main lines, lift-out detail, fixed rails and board outline exactly.

| Rail | Sweep overlap with deck fitted | Sweep overlap with deck removed | Nearest fixed centreline after removal |
| --- | ---: | ---: | ---: |
| Up | 709.843 mm | 0 mm | 60.000 mm |
| Down | 741.137 mm | 0 mm | 60.000 mm |

The plan gap to the fixed board footprint is **55.820 mm**. A fresh FreeCAD 1.1.4 readback of the archived R12 structural assembly, with the hardware included, gives **31.950 mm** to the fixed west bearing. The local CAD file was `maryport-r12-baseboards/Maryport_R12_Baseboards.FCStd`. The same bearing result appears in the original structural verification and the B11 trial report. These are clearances against the modelled door envelope. Actual hinge, trim and furniture, fitted lift-out handling, and physical interlocking remain unverified. [Native CAD readback and source hash](native-door-clearance.json) · [Original plan verification](../../../layouts/maryport/source/Maryport_R12_Verification.json)

The source operating sequence is to keep the door closed with the deck fitted, then lift the deck vertically clear of its locating pins and stow it before opening the door. Both routes across the insert become unavailable when it is removed. A state-aware planner should check those conditions explicitly. This review leaves the accepted geometry and validation rules fixed.

![North-east door sweep with the deck fitted and removed, using the same coordinates and scale](door-sweep-review.png)

## Reproduce the plan measurements and images

Use the historical replay environment described in the [XO3 procedure](../../../layouts/maryport/historical-xo3/README.md). Run from the planner root.

```sh
MPLBACKEND=Agg PYTHONPATH=src build/maryport-xo3-replay/bin/python \
  scripts/review_maryport_r13.py build/maryport-r13-review
```
