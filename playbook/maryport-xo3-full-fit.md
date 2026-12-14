# Maryport XO3 — fitting the full crossover

The **regular vee fits the frozen XO3 connector better**. With Templot's automatic entry and a 1:7.10 RAM crossing, the regular yard branch meets the fixed cut within **0.010 mm and 0.053°**. The position-tuned curviform reaches the cut within DXF precision and has a 1.304° heading error. The vees share the same fitted yard road, with a worst measured departure of 0.056 mm. Construction checks remain open at the switch paths and crossing assembly.

[Templot overlay DXF](assets/maryport-xo3/full-fit-overlay.dxf) · [Numerical evidence](assets/maryport-xo3/full-fit.json) · [Earlier local vee comparison](maryport-xo3-worked-example.md)

![Full XO3 Templot fits over the accepted R13 crossover, with magnified connector residuals](assets/maryport-xo3/full-fit.svg)

## Fixed reference and native setup

Accepted R13 supplies both switch toes, the curved goods-siding host, the straight Up host, the branch alignment, the connector and SEAM-03. Track in this build sits above the baseboards. Use SEAM-03 as a reference on the drawing. Fit the XO3 track independently of the baseboard breaks. All positions below are room coordinates in model millimetres. The exported templates sit in the same frame as the accepted geometry. The [frozen R13 DXF](assets/maryport-xo3/frozen-r13.dxf) is available as a background reference. [Accepted Maryport R13](https://github.com/Richard-Gnitnub/Railway-Track-Planner/blob/01ba998a8e6f6e79555acb5d632c367e33a0690e/layouts/maryport/README.md)

| Datum | X (mm) | Y (mm) | Direction |
| --- | ---: | ---: | ---: |
| Yard switch toe | 896.000 | 357.739 | −24.698° facing east |
| Yard connector cut | 1120.097 | 270.956 | −14.876° eastbound |
| Up connector cut | 1198.829 | 255.002 | −8.130° eastbound |
| XO3 at SEAM-03 reference | 1335.000 | 239.273 | −3.788° eastbound |
| Up switch toe | 1436.000 | 235.000 | 180° facing west |

Templot5 5.62.a generated right-hand REA semi-curved B switch templates in 00-BF, with 16.5 mm gauge and 1.3 mm crossing flangeway. Both full assemblies used the same straight Up turnout with a regular vee. The shared yard transition used a first radius of −993.53 mm and a second radius of −680.69 mm, in Templot's convention. Its 163.79 mm transition starts 258.60 mm from CTRL-0, about 4 mm beyond the switch toe. The constant-radius seed in the earlier exercise follows the tangent at the toe. This transition also follows the rise in curvature down the accepted yard road. [Templot Companion, transition curves](https://85a.uk/templot/companion/transition_curves.php)

## Yard host and connector

The native yard host departs by **0.010 mm RMS and 0.056 mm worst** across X 876.414–1175.657 mm. From the toe to the yard cut, the departure is 0.007 mm RMS and 0.019 mm worst. The same settings gave the same measured host fit for both vee types. The Up host followed Y 235.000 throughout the measured turnout footprint.

Offsets below are measured perpendicular to the accepted centreline. Positive is left when looking east. Heading residual is trial minus accepted eastbound heading. The overlap column measures the first 20 mm in X of the **frozen** connector beyond the yard cut. The yard branch RMS runs from the fixed toe to that cut.

| Yard trial | RAM crossing | Cut offset (mm) | Cut heading error | Yard branch RMS (mm) | Connector overlap RMS (mm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Regular, automatic entry | 1:7.00 | −0.254 | −0.039° | 0.278 | 0.268 |
| Curviform | 1:7.00 | +0.790 | −0.737° | 0.508 | 0.620 |
| **Regular, automatic entry** | **1:7.10** | **−0.010** | **+0.053°** | **0.250** | **0.007** |
| Regular, manually shortened entry | 1:7.03943 | +0.006 | −0.008° | 0.248 | 0.004 |
| Curviform, crossing number tuned to cut position | 1:6.70909 | +0.002 | −1.304° | 0.300 | 0.338 |

At 1:7.00 the automatic-entry regular has the smaller branch, cut and overlap errors. With the same B switch and host, setting its crossing to 1:7.10 improves the cut and overlap fit while retaining the automatic entry. The worst branch residual stays 0.571 mm near X 929 in the switch area. The regular crossing follows the host's curvature along the entry segment as it reaches the vee. The curviform crossing carries the diverging curvature through it. The short centreline comparison in the earlier example started at a shared pose near the crossing. This comparison starts at both full switch toes and tests the resulting native turnout paths. [Templot Companion, V-crossing forms](https://85a.uk/templot/companion/real_track.php)

The tuned curviform reaches the cut point, but its tangent steers away from the frozen connector. The tuned regular brings position and heading together by setting a **15.709 mm** equivalent-straight entry. Templot's automatic entry at that crossing number is about 18.30 mm. The shortened-entry result is a geometry diagnostic. The knuckle, wing rail and flangeway geometry still need verification. [OpenTemplot automatic entry calculation](https://github.com/openTemplot/openTemplot/blob/d249715060e6871b28ddcc93ee2e08cfc1383ddb/math_unit.pas#L3315-L3403)

## Up turnout and connecting track

The shared **1:7.10 automatic regular** Up turnout cut measures **+0.007 mm** and **+0.110°**. Both native two-turnout assemblies exported the same Up geometry vertex for vertex. The stock Up B‑7 measures +0.250 mm and +0.008°. Manually shortening its automatic 18.20 mm entry to 14.285 mm brings the readback to +0.002 mm and +0.008°. That is a separate diagnostic. The largest Up branch deviation remains about 0.43 mm near the switch. The common Up branch's untrimmed 20 mm overlap into the connector has about 0.14 mm RMS departure.

A separate native plain-track transition represents the connector over the same gap. It uses the frozen yard cut and heading as its datum, with radii −654.491 mm to −713.455 mm over 80.379 mm. It has no initial constant-radius section. The accepted connector stays fixed as the reference curve. Measured against the frozen connector, the native transition departs by 0.011 mm RMS and 0.019 mm worst, with both end positions within 0.006 mm. Its −713.46 mm end radius produces nonzero curvature at the Up cut, where the frozen cubic reaches zero curvature. [Templot Companion, making a transition link](https://85a.uk/templot/companion/make_transition_link.php)

The original comparison recorded the 1:7.10 Up branch at Y 239.265 mm at SEAM-03, about 0.008 mm from the nominal centreline. That ordinate is a coordinate check for the raised-track trial. [Maryport R13 junction and seam evidence](https://github.com/Richard-Gnitnub/Railway-Track-Planner/blob/01ba998a8e6f6e79555acb5d632c367e33a0690e/docs/evidence/maryport-r13/README.md#junctions)

## Reproduce the fit

1. Import the frozen DXF into Templot's background shapes in millimetres with 100% scale and zero shifts. Use both fixed coordinate and bearing pairs for the switch-toe pegs. Keep other track and board geometry as background shapes. [Templot DXF background import](https://85a.uk/templot/archive/topics/topic_1162.php)
2. Recreate the common Up turnout and yard transition. Save two yard copies. Compare regular and curviform once at the same 1:7 RAM crossing. Keep the same Up template in both assemblies. Test crossing-number or entry adjustments in separate copies and record each setting.
3. Export the stored templates in 2D DXF with track centre-lines enabled. Read the roads from the `CENTLINE` layer. The native trials used roughly 6 mm between vertices and 0.01 mm coordinate precision. Measure against the analytic R13 curves at normal sections. Estimate cut headings with a local quadratic fit to the exported vertices. Use the fine diagnostic offsets as readbacks at that resolution. [Templot DXF export](https://85a.uk/templot/archive/topics/topic_2438.php)
4. Keep the frozen connector visible between the turnout branches and check both ends. The supplied overlay imported as 3,919 background shapes at 100% scale with zero shifts. It includes the frozen connector, both yard trials, the common Up trial and the separate connector approximation. Inspect the switch paths and crossing on the same coordinate reference.

The automatic-entry regular pair is the best fit measured here. The switch paths, crossing details and stock clearance remain open. See the exported timber outlines and measured overlaps in the [timbering chapter](timbering.md). Native centreline evidence comes from Templot by Martin Wynne and OpenTemplot contributors. [Templot](https://85a.uk/templot/companion/)
