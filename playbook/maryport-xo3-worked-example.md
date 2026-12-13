# Maryport XO3 — regular and curviform comparison

Compare two yard-side V-crossing forms over the same accepted Maryport R13 plan. Keep the straight **UP** host, the curved **GOODS-SIDING** host, both switch-toe datums, the Up-side trial template, the neighbouring tracks and the board seam fixed. A shift to either host or toe would answer a different design question.

The follow-up tests both native turnouts against the entire fixed crossover. [Full Maryport XO3 fit](maryport-xo3-full-fit.md)

[Study files and reproduction](assets/maryport-xo3/README.md) · [Frozen R13 DXF](assets/maryport-xo3/frozen-r13.dxf) · [Measurements](assets/maryport-xo3/measurements.json)

## What R13 establishes

Maryport uses OO, 4 mm/ft and 16.5 mm nominal track gauge. The figures below are in model millimetres from the south-west room corner, with positive X east and positive Y north. The accepted archive member retains the historical label `R12-XO3-CLOSER-ALIGNMENT`. The owner decision binds its exact bytes to R13. [Accepted R13 source and decision](https://github.com/Richard-Gnitnub/Railway-Track-Planner/blob/bd877d20edea00c30bf7376a8cf3f73f5450845a/layouts/maryport/README.md)

| R13 datum | Accepted source measurement |
| --- | --- |
| Up-side switch toe | X 1436.000, Y 235.000, on the straight Up host. The facing movement towards XO3 heads west at 180°. |
| Yard-side switch toe | X 896.000, Y 357.739, on the curved goods-siding host. The source-derived facing heading is −24.697862° and the local host radius is about 993.534 mm. Facing from the deeper goods siding, the headshunt and crossover both lead east and south. |
| Nominal branch cut targets | Up side (1198.829, 255.002), yard side (1120.097, 270.956). Their eastbound headings are −8.130102° and −14.875931° respectively. |
| SEAM-03 | X 1335.000. The accepted XO3 centreline crosses it at Y 239.273, inside the nominal Up-side turnout footprint. |
| Nominal XO3 curvature | The accepted cubic changes no curvature sign along XO3. Its sampled analytic minimum radius is 652.239 mm. The conservative continuous radius bound is 605.007 mm for XO3 itself. |

The archived alignment used B7-derived cut targets and smoothed nominal switch paths. A trial **REA B-7** specifies a B-size semi-curved switch and a 1:7 crossing. Treat it as an illustrative starting size, with the crossing-angle convention recorded. Native switch blades, crossing and check rails, timbering, swept stock clearance and the joint at SEAM-03 remain to be verified. [Measured R13 junctions and seam](https://github.com/Richard-Gnitnub/Railway-Track-Planner/blob/bd877d20edea00c30bf7376a8cf3f73f5450845a/docs/evidence/maryport-r13/README.md#junctions) · [Accepted nominal curvature evidence](https://github.com/Richard-Gnitnub/Railway-Track-Planner/blob/bd877d20edea00c30bf7376a8cf3f73f5450845a/layouts/maryport/historical-xo3/verification.json) · [Turnout size terminology](turnout-geometry.md)

At XO3-YARD, a train arriving from XO3 can enter the deeper goods siding. Reaching the headshunt then requires a separate reversal beyond the turnout. Use that same leg assignment in both fitted trials. [R13 operating model](https://github.com/Richard-Gnitnub/Railway-Track-Planner/blob/bd877d20edea00c30bf7376a8cf3f73f5450845a/layouts/maryport/operations.md)

## Read the nominal comparison

![Frozen Maryport R13 reference with the yard-side regular and curviform nominal comparisons](assets/maryport-xo3/vee-comparison.svg)

A regular V-crossing lets the turnout curve end before the fine point. Its entry segment follows the main-road curvature. A curviform V-crossing carries the turnout curve through the fine point, which can help a branch continue away from a curved host. At XO3, the direction and distance to the fixed connector determine whether that local change improves the **whole** route. A branch that approaches its cut target at a worse angle can require a new reverse bend in the connector even if the crossing area looks smoother. [Templot Companion, types of V-crossings](https://85a.uk/templot/companion/real_track.php) · [Martin Wynne, choosing a crossing for diverging tracks](https://85a.uk/templot/archive/topics/topic_3198.php)

The approximate nominal gauge-line intersection is (1097.518, 285.990). Its tangent angle is 8.019071°, equivalent to about 1:7.098 RAM. This gives a reason to try 1:7 first. The comparison starts at the paired **branch centreline** station (1095.102, 278.102), with a heading of −17.031126° measured anticlockwise from east. Both trials follow 25.998162 mm towards the frozen yard cut at (1120.097, 270.956), where the accepted heading is −14.875931°. The regular-like curve uses the yard host's varying curvature over the same distance, aligned at the common start. The curviform-like curve continues the branch's starting curvature of +0.001427979 mm⁻¹. [Comparison data](assets/maryport-xo3/measurements.json)

| Local curve | Distance from the frozen cut | Heading minus the frozen cut heading |
| --- | ---: | ---: |
| Regular-like | 0.015553 mm | +0.054238° |
| Curviform-like | 0.005146 mm | −0.028099° |

The curviform-like curve ends closer to the yard cut in this short comparison. Both curves keep positive curvature towards increasing X and negative curvature in the actual Up-to-yard traversal. The regular-like curve therefore has no curvature reversal in this window. The distances describe nominal centreline behaviour over this interval. Template fit, rail clearances and the complete route require separate checks.

## Native Templot comparison at the yard toe

Templot5 **5.62.a**, a development build run in isolated Wine, generated both crossing forms from one detached constant-radius seed. Both variants used an unjoggled, right-hand REA semi-curved B switch, 1:7 RAM, 00-BF at 16.5 mm gauge, a 1.3 mm crossing flangeway, bullhead rail with vertical rail head and square-on timbering. The overall length before curving was 800 mm. The signed host radius was −993.53 mm in Templot's convention. The regular and curviform templates both read back at X 896.0 mm, Y 357.74 mm and K −24.7° at Templot’s displayed precision, with zero shift and angle relative to the frozen toe notch. Only the crossing form changed. [Native trial record](assets/maryport-xo3/templot-trials.json)

| Templot readback | Regular | Curviform |
| --- | ---: | ---: |
| Crossing entry straight-equivalent | 18.20 mm | Inapplicable |
| Virtual lead, equivalent straight | 211.34 mm | 219.57 mm |
| Actual lead, equivalent straight | 213.11 mm | 221.33 mm |
| Angle at crossover midpoint, TXP | 8.13° | 10.16° |
| Angle at turnout-side vee joint, TVJP | 8.13° | 10.27° |
| Turnout centreline radius, equivalent straight | 1224.18 mm | 1527.22 mm |
| Resultant turnout radius | −5026.66 mm | −2786.28 mm |

Both templates report a resultant switch radius of about −1674 mm, and the smallest radius in each is 993.53 mm on the host. The equivalent straight leads and the angles at TXP and TVJP describe different parts of the generated template. The 1:7 RAM input stayed fixed.

A separate check pinned that same constant-radius host to the accepted R13 yard toe and heading. After 213.221715 mm, the seed misses the paired host station by 4.234488 mm with a heading error of −3.389546°. The few-micrometre results above concern a 25.998162 mm local **branch** continuation. The toe-aligned Templot trials show how the crossing option changes a native template. A two-toe fit still requires both templates to follow the fixed R13 hosts and meet the frozen connector interfaces. [Frozen host comparison](assets/maryport-xo3/measurements.json)

## Templot trial workflow over the frozen R13 plan

1. **Import the common reference.** Open Templot's **background shapes** window, choose **DXF import**, select **mm**, use **100%** scale and **0 mm** X and Y shifts, then import the supplied DXF. If the importer offers **import within visible limits only**, leave it off. The isolated check line from (720, 460) to (820, 460) must read 100 mm. Check that the toes read (1436.000, 235.000) and (896.000, 357.739), with the board seam at X 1335.000. Save the resulting background separately as `frozen-r13.bgs3` and reopen the same file for both trials. The imported lines are coordinate references in the shapes layer. In the verified import, Templot reported 5,010 shapes, matching the DXF entity count. [Martin Wynne, DXF background import](https://85a.uk/templot/archive/topics/topic_1162.php) · [Martin Wynne, separate background shape files](https://85a.uk/templot/archive/topics/topic_3810.php)
2. **Make a two-turnout seed.** Set the model gauge and scale, rail and wheel/track profile assumptions, switch family and size, and crossing number and convention. Start from the illustrative B-7 values if appropriate for the exercise. Set the Up main road to straight. A constant-radius yard seed can start at the measured toe radius, with the curve set to match the source bend. The yard curvature varies farther along the host. Measure the through-line fit there and retain any discrepancy. Set each hand and facing from the source and intended routes. [Templot Companion, selecting turnout geometry](https://85a.uk/templot/companion/making_a_start.php)
3. **Pin the two toes.** Set each control template's fixing peg to TP, using the main-road alignment of the toe peg. On Templot2 the documented shortcut is `Ctrl+2`, which toggles the alignment reference if pressed again. Enter the accepted position and directed host heading via `geometry > notch > set notch position and angle`, then `geometry > notch > shift onto notch`. The headings in the source table are degrees anticlockwise from east. Verify the template faces the intended way. In this run, **shift onto notch** first chose the opposite direction. **Rotate the control 180°** about the fixing peg (`Shift+F8`) corrected the bearing while keeping the toe fixed. Record any difference between the TP reference and the physical blade-tip position. Keep both host through paths aligned to the background. [Templot2 shortcut guide, peg on TP](https://85a.uk/templot/archive/topics/attach/attach_2166_2766_TEMPLOT2_version_2-11a_Keyboard_Shortcuts_A.pdf#page=2) · [Templot2 shortcut guide, rotate about peg](https://85a.uk/templot/archive/topics/attach/attach_2166_2766_TEMPLOT2_version_2-11a_Keyboard_Shortcuts_A.pdf#page=4) · [Martin Wynne, placing a template by coordinates](https://85a.uk/templot/archive/topics/topic_3272.php)
4. **Duplicate the seed before changing the vee.** Store both templates to the background and save them as `xo3-seed.box`. Reload the seed separately for each trial. In each copy, use the stored yard turnout's **delete to the control** action, then choose **regular** or **curviform** via `real > V-crossing options > V-crossing settings`. Leave the Up turnout, yard toe position, host curve, hand, facing, gauge, switch, crossing number and convention, and the target mating stations the same. Recheck position and facing and store the edited yard turnout once. Save and reopen `xo3-yard-regular.box` and `xo3-yard-curviform.box` with the common BGS3. Confirm each has one Up template and one yard template. A change in lead or exit shape is a measured result of the crossing change. [Templot Companion, storing control templates](https://85a.uk/templot/companion/basic_working_methods.php) · [Templot Companion, V-crossing settings](https://85a.uk/templot/companion/real_track.php) · [Martin Wynne, saving all templates](https://85a.uk/templot/archive/topics/topic_2364.php)

The menu names describe the Templot family workflow. Record the exact build seen in the installed copy. This page uses the author's DXF, BOX and peg guidance and the Templot2 shortcut reference. [Templot5 release guidance](https://85a.uk/templot/companion/program_updates.php)

## What to record before choosing a form

For coordinate readback, use Templot's **DXF / STL file export** to export the stored templates as planar DXF in millimetres. Keep track centrelines, rail edges and timber outlines identifiable in the output and distinguish them from the frozen reference. Check one source ordinate and one known separation before measuring residuals. [Martin Wynne, exporting stored templates in DXF](https://85a.uk/templot/archive/topics/topic_2438.php)

| Check | Record for both BOX trials |
| --- | --- |
| Host and toe alignment | Toe coordinate and directed tangent error. Measure the largest departure of the through template from its fixed host over the same interval in both files. |
| Branch mating | At the frozen cut or agreed comparison station, record along-track and cross-track position residuals in mm and the directed tangent mismatch in degrees. Use the same station in both trials and distinguish an endpoint difference from a nearest-point distance. |
| Crossing and short reverse | Locate the fine point and rail-joint positions separately. Follow the turnout road and proposed connector from the approach to the far host. Record signed curvature, the smallest radius, and the station and length of any opposite-sign section. Include the neighbourhood where the vee changes form and any short connector added to close a mismatch. Use analytic track where available and report sampling resolution when checking an export. |
| SEAM-03 and margins | Map where the trial rail faces, switches, crossing assemblies and timbers meet the fixed seam. Record how a rail joint and clearance would be achieved, plus any changes to the gap at XO1 and the 280 mm retained headshunt subsection. |
| Repeatability and stock | Keep the common DXF and BGS3, seed BOX, each trial BOX, version, same-frame screenshots and numeric readback. Use stock and wheel/track checks with the actual intended vehicles and standards. |

Choose a candidate only after the fixed-interface checks and the complete route agree. If either form needs a different switch size, a moved toe or a reworked connector to pass, record that as a separate trial with its own change scope.
