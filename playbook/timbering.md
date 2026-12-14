# Timbering straight track, turnouts and crossovers

Lay out plain-track sleepers from the rail panel and its joints. Lay out pointwork timbers from the chairs that carry the switch and crossing rails. Where two turnouts form a crossover, check the timbering as one assembly.

## Straight track at a panel joint

The GWR 44 ft 6 in panel drawn here has 18 sleepers. Sleeper spacing closes up towards each rail end, placing support close to both sides of the fishplated joint. Repeat the whole panel pattern to carry that spacing through the next joint. [Stuart Hince, GWR panel diagrams and Templot dimensions](https://85a.uk/templot/martweb/pdf_files/gwr_track_panels.pdf#page=2)

![Two 18-sleeper GWR panels with a detail showing the tighter end spacing on both sides of their joint](assets/timbering-panel-joint.svg)

| Measurement | Prototype | At 4 mm/ft |
| --- | ---: | ---: |
| Rail length per panel | 44 ft 6 in | 178.00 mm |
| Ordinary sleeper centres | 30½ in | 10.17 mm |
| End sleeper to the next sleeper centre | 25⅞ in | 8.63 mm |
| Rail end to end-sleeper centre | 12⅜ in | 4.13 mm |
| Gap between rail ends | 9⁄32 in | 0.094 mm |
| Sleeper centres across the joint, including the rail gap | 25 1⁄32 in | 8.34 mm |

Hince's spacing entries cover the rail length. Add the expansion gap when calculating the distance between the two sleepers that straddle the joint. Other companies and periods used different patterns. The 1928 LMS drawing for a 60 ft, 24-sleeper panel steps through 27½, 28 and 29 in before reaching 31 in centres. Record the individual spacings for the location and period being modelled. [Hince, spacing table and expansion-gap note](https://85a.uk/templot/martweb/pdf_files/gwr_track_panels.pdf#page=3) · [LMS 1928 plain-track drawing](https://www.lmssociety.org.uk/assets/pdfs/PermanentWay1928.pdf#page=3)

## Turnout timbering

Square-on timbers lie across the main road at right angles. Equalised timbering shares the skew between the two roads. Timber angle and timber-end alignment are separate choices. Early and later practices vary by company, period and formation. Inspect chair support on both roads before choosing a style. [Martin Wynne, timbering styles](https://85a.uk/templot/archive/topics/topic_394.php) · [Station throat timbering](https://85a.uk/templot/archive/topics/topic_2460.php)

![Square-on and equalised turnout timbering with the switch, closure, wing-rail front and vee zones annotated](assets/timbering-turnout.svg)

| Zone | What sets the timber positions |
| --- | --- |
| Switch | Mark the slide chairs and block chairs where the switch design places them. Their positions determine the timbers that carry them. |
| Closure | Fill from the switch heel towards the crossing. Templot fits a whole number of timbers into the available length under the chosen maximum spacing. |
| Wing-rail front | Place the crossing chairs first. This timber spacing also locates the wing-rail joints in Templot. |
| Vee | Locate the **A timber** under the blunt nose. Support the remaining crossing chairs and verify the vee-rail joints against the resulting pattern. |

Changing the timbering style in Templot can move the check rails. Manually moving the A timber leaves the check rails in their original positions. Inspect the check and wing rails together with the chairs and timber footprints after adjustments. [Templot turnout spacing](https://85a.uk/templot/companion/timber_spacings_overview.php) · [Check and wing rails](https://85a.uk/templot/companion/check_and_wing_rails.php)

## Crossover timbering at Maryport XO3

Keep both host alignments, both switch toes and the connector fixed at accepted **Maryport R13**. The diagram places the regular 1:7.10 automatic-entry Templot trial timber outlines over the frozen layout. Use the outlines to see where two turnout patterns compete for space and where support needs coordinating. The raised-track build uses SEAM‑03 as a drawing reference. Place timber and rail joints independently of the baseboard breaks. [Accepted R13](https://github.com/Richard-Gnitnub/Railway-Track-Planner/blob/029ddf45807e1c115ac0acaa5fc52da80ef227f4/layouts/maryport/README.md) · [XO3 fit study](maryport-xo3-full-fit.md)

![Native XO3 turnout timber outlines over the fixed Maryport R13 track and connector, with three timber overlaps highlighted](assets/maryport-xo3/timbering-overlay.svg)

The native export contains two uncoordinated turnout timber sets. The figure highlights three overlaps between their timber bodies. The largest is **4.15 mm²**, where the Yard E2 sleeper meets Up X9. The outlines establish a clash in the trial. The 2D export carries the timber and rail geometry, while chair and fixing footprints require their own check. [XO3 measurement record](assets/maryport-xo3/timbering-overlay.json)

Plot each special chair footprint on the two templates. Extend a timber through both roads where it can carry the required chairs and fixings. A slight skew can bring one timber under the chair positions on both roads. Where shorter members fit, stagger or interlace them and check their end and side clearances. Prototype drawings show different solutions. Wynne cites a few long timbers in 1926 LNER crossover drawings and more extensive long timbering in GWR blocked crossing work. [Crossover examples](https://85a.uk/templot/archive/topics/topic_1370.php) · [Principles of timber shoving](https://85a.uk/templot/archive/topics/topic_2726.php)

1. Load the [frozen XO3 DXF](assets/maryport-xo3/frozen-r13.dxf) at its original coordinates. Reuse the turnout settings and pegs from the [fit study](maryport-xo3-full-fit.md).
2. In a copy of the Templot assembly, use **Real > Shove timbers** to move, rotate, extend or omit a timber as needed. Resolve one overlap at a time and inspect support on both roads. [Templot crossover timbering example](https://85a.uk/templot/archive/topics/topic_3592.php)
3. Export the rail, chair and timber layers together. Overlay the result on the frozen reference. Check the switch toes, connector and rail alignment before assessing the timber layout. Verify that each special chair and its fasteners fit inside the supporting timber with room at the edges. Check for overlapping timbers and verify check-rail clearance with the chosen wheelsets.

Record measured chair margins and any unresolved clashes before using a timber layout for construction. The accepted R13 alignment pins the geometry for this review. The native outlines come from Templot by Martin Wynne and OpenTemplot contributors. [Templot Companion](https://85a.uk/templot/companion/)
