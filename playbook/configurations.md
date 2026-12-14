# Choosing a pointwork configuration

Start with the movements the model railway needs. Mark which tracks a train must reach, whether the whole movement can run through, and which trains must pass at the same time. Then fit the least complex formation that meets those requirements and preserves the fixed approaches.

![Schematic comparison of an ordinary paired crossover, curved crossover, spaced opposing crossovers and a scissors crossover](assets/crossover-configurations.svg)

## Turnout hand, setting and travel direction

A two-way turnout has a **common leg** at the switch toe and two exit legs. A facing movement enters from the common leg and follows the selected exit. A trailing movement enters from one of the two exits and runs to the common leg with the switches set for that route. Both paths run through the common leg. A movement between the exits needs a reversal clear of the turnout if the operating plan permits it. [Rail Accident Investigation Branch, facing direction and points glossary](https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/411315/091112_R292009_Kennington_v2.pdf#page=51)

Read hand while looking from the toe towards the exits. In a left-hand turnout, the diverging leg lies to the left of the main leg. In a right-hand turnout, it lies to the right. A perfectly symmetrical **Y** has one leg on each side of the approach, with equal deflection. An asymmetric fork can have different deflections and curvature on its two legs. [Templot Companion, split-deflection switches](https://85a.uk/templot/companion/real_track.php)

**Normal** names the chosen default setting and **reverse** the alternate. For the examples here, assign the through leg as normal on the left- and right-hand turnouts. On a Y, choose whichever exit serves the default movement and record it explicitly. Prototype normal settings can lead through a curve, as the Seaton example shows. Record facing and trailing separately for each planned direction of travel. [Rail Accident Investigation Branch, normal and reverse at Seaton](https://assets.publishing.service.gov.uk/media/547c903540f0b60244000195/R212007_070703_Seaton.pdf#page=16)

## Formations and what they let you do

| Formation | When to use it | Route check |
| --- | --- | --- |
| **Ordinary paired crossover** | Transfer between two adjoining roads in one diagonal orientation while retaining both through routes. | Join the diverging legs of two same-hand turnouts, each read from its own toe. A train uses one turnout facing and the other trailing when crossing. The same link can be used in reverse travel if authorised. |
| **Curved crossover** | Make the same transfer on an existing curve while preserving the main-road alignments. | Check each turnout against its own host alignment. The inner and outer roads usually have different radii. Verify the through routes and the whole transfer, including joins to both roads. |
| **Spaced opposing crossovers** | Provide both diagonal orientations where longitudinal room is available. This is useful when station or staging access depends on which direction a train approaches. | Place the transfers at separate positions along the roads. Trace any main-road section shared between them and the turnout settings each movement requires. |
| **Scissors crossover** | Provide both diagonal orientations in one shorter throat when the added crossing work is justified. | Four turnouts form two diagonals through a central diamond. Each diagonal continues across the diamond along its own route. Treat their common diamond as a conflict resource. |
| **Flat double junction** | Take a double-track branch from a continuing double-track main line. | In the usual two-turnout arrangement, one branch road crosses a continuing main road at a diamond. Trace both main and branch routes and reserve the diamond where the two movements conflict. |

The ordinary crossover keeps the same turnout hand on both roads even when built on a curve. The scissors and the flat double junction use diamonds for different reasons. In the scissors, the two transfers cross. In the double junction, a branch route crosses a continuing road. [Martin Wynne, ordinary and curved crossover guidance](https://85a.uk/templot/archive/topics/topic_3030.php) · [Martin Wynne, scissors layouts](https://85a.uk/templot/archive/topics/topic_3680.php) · [Martin Wynne, example of a double junction with a diamond](https://85a.uk/templot/archive/topics/topic_288.php)

A **tandem** puts two staggered switches into one compact formation to provide three exits. Consider it when the second independent turnout would consume useful berth length. Record the first and second switch settings for each permitted path. A **slip** adds one or two connecting routes to a diamond. Use single or double slip according to the exact connection pairs needed. List the diamond traversals and slip routes explicitly and check their competing settings and crossing clearances. [Templot Companion, tandem turnouts](https://85a.uk/templot/companion/3_way_tandem_turnouts.php) · [Martin Wynne, slips and switch-diamonds](https://85a.uk/templot/archive/topics/topic_288.php)

## Reverse curves and clearance

Follow the centreline in one travel direction. Assign positive signed curvature to a left bend, negative to a right bend and zero to a straight. A route has a reverse curve when the nonzero sign changes, with or without a straight between the bends. Traversing the same route backwards reverses the order and signs, so the reversal remains. An ordinary transfer between fixed straight, parallel roads has equal end headings. In a local transfer with no full turn, the net heading change is zero, so a curved link must contain both signs.

Where space permits, separate opposing bends with a straight or ease the curvature towards zero before it changes sign. A straight lets adjacent vehicles align if it is long enough for the stock and coupling geometry. An easement controls how quickly the curvature changes. Either arrangement still needs testing over the full route between its fixed approaches. Use the limiting stock for centre throw, end overhang and coupler swing. Check it against structures and against moving or standing stock on the adjacent road. Check both directions and coupled vehicles straddling the reversal. [NMRA, layout planning and easements](https://www.nmra.com/beginners-guide-part-2-layout-planning) · [NMRA RP-7, track centres and obstacle clearances](https://www.nmra.org/sites/default/files/standards/sandrp/General/RP/rp-7_track_centers_and_obstacle_clearances_july_2017.pdf#page=1)

For a sideways shift on plain track between parallel approaches, compare slew length and minimum radius. [Slew geometry and worked example](modelling-adaptations.md)

## Planning workflow

1. List origin, destination, travel direction and whether each movement may reverse. Mark simultaneous moves and the longest or most restrictive stock.
2. Pin the fixed track ends, headings, centres and site constraints. Mark platform and siding stopping limits, fouling points, baseboard joints and obstacles.
3. Sketch the smallest suitable formation as connected legs. Record each turnout's normal and reverse settings and each crossing's independent paths. Agree the route and conflict checks before refining the geometry.
4. Fit the paths to the host lines. Check usable length, endpoint position and tangent, minimum radius, signed curvature and swept clearance through the formation and approaches. Compare candidates in one drawing frame with the fixed records locked.
5. Develop the selected option into detailed templates. Confirm the applicable wheel and track standard, switch geometry, flangeways, check rails, timbering and seam interfaces before construction.

In Templot, begin with the first turnout in the control template, straight or curved. Set the turnout-side adjacent track centres for the job. Choose `tools > make ordinary crossover`. Templot stores the first turnout as a background template and sets the control template to the matching turnout. Check that the matching road actually fits the required approach, especially on a transition. [Templot Companion, basic working methods](https://85a.uk/templot/companion/basic_working_methods.php) · [Martin Wynne, crossovers on transition curves](https://85a.uk/templot/archive/topics/topic_3137.php)

For an ordinary running-line crossover, start with a **regular V-crossing**. Its turnout curve ends short of the fine point, where the gauge lines meet. The intervening entry section follows the main-road curvature. A **generic V-crossing** takes the turnout curve up to the fine point. Consider it when matching a specific prototype size in an exact-gauge model and the switch and crossing combination fits. A **curviform V-crossing** carries the turnout curve beyond the fine point. Consider it where a branch needs to keep curving away, as on some double junctions, especially where the two routes curve in opposite senses. In an ordinary crossover, a curviform pair can make the link reverse curvature abruptly at the middle. Check the resulting route as a whole. [Templot Companion, types of V-crossings](https://85a.uk/templot/companion/real_track.php) · [Martin Wynne, choosing a V-crossing](https://85a.uk/templot/archive/topics/topic_3198.php)

## Worked example — two west approaches

Assume two roads, A and B, with an entrance and exit at each end. The station needs both west-to-east through movements and both west-to-east transfers without reversal. Assume there is room for two separate crossovers. Place X1 first, connecting A west to B east, and X2 farther east, connecting B west to A east.

| Required movement | Check |
| --- | --- |
| A west to A east | Stay on road A, with its turnout legs set for the through route. |
| B west to B east | Stay on road B, with its turnout legs set for the through route. |
| A west to B east | Take X1 and then continue on B through the B-side turnout of X2. |
| B west to A east | Continue on B through the B-side turnout of X1, then take X2. |

X1 alone leaves the last movement unavailable. The spaced pair gives all four routes individually. The two transfers still conflict because both use the piece of B between X1 and X2 and require different settings at its end turnouts. The route table establishes connectivity and that conflict. The next check is whether the approaches and stock fit within the actual space.
