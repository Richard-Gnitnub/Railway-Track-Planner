# PB-001 — Minories-style station throat

Cyril Freezer published Minories in the April 1957 *Railway Modeller*. He took inspiration from the Metropolitan Railway’s Liverpool Street station. The small terminus concentrated the pointwork in the throat, leaving the platform roads available for frequent arrivals and departures. The Model Railway Club’s EM interpretation uses longer pointwork and takes a locomotive and four coaches. [Original issue](https://pocketmags.com/railway-modeller-magazine/april-1957) · [The Model Railway Club’s Minories](https://themodelrailwayclub.org/layouts/minories/)

The original passenger pattern places the arrival line on the platform-fan side. Arrivals run straight to P2, diverge at the final turnout to P3, or cross to P1. P1 departs straight to the departure line. P2 and P3 use the other crossover to leave. Freezer’s loco-hauled working used a fresh engine at the throat end of the train, freeing the arriving engine after departure. The study below uses a 720 mm self-propelled set and a 20 mm stopping allowance. [Published route comparison and original operation](https://www.rmweb.co.uk/topic/60091-theory-of-general-minories/page/18/) · [Freezer’s description of locomotive turnover](https://www.rmweb.co.uk/profile/6882-pacific231g/content/page/184/)

## Worked 00-BF plan

![Dimensioned Minories-style terminus with two directional staging roads, two opposing crossovers, three platforms, clearance checks and the six-movement schedule](../../playbook/assets/minories-worked.svg)

Use B8 pairs for the two opposing crossovers and a B7 turnout for the fan. The approach and through roads use 60 mm centres. P2 and P3 use 90 mm centres, leaving a 42 mm island with a 24 mm setback at each edge. P1 has a side platform with the same setback. Depth includes both 760 mm staging roads and their outlines. The exercise limits are 600 mm overall depth and a 500 mm running radius. The body checks use the same test stock and allowances as the Futers studies. [Common 00-BF geometry and body checks](PB-002-three-point.md#how-the-dimensioned-studies-are-checked)

| Check | Result |
| --- | ---: |
| Overall length × depth, including staging | 4,057.7 × 538.9 mm |
| Scenic datum and conservative running-radius floor | R6,500 and R611.7 mm |
| P1, P2 and P3 usable lengths | 1,053.8 / 819.6 / 788.4 mm |
| Smallest body gap on the 60 mm parallel roads | 21.7 mm |
| Smallest body gap to a platform edge | 4.8 mm |

## Six passenger moves

XA is the crossover nearer the platforms. XD is the crossover nearer staging. In the table a turnout under “Diverging moves” uses its branch. The normal legs also count as occupied resources.

| Movement | Diverging moves | Result |
| --- | --- | --- |
| A to P1 | XA | Crosses from A onto the P1 road. |
| A to P2 | Normal | Arrives direct on the platform-fan road. |
| A to P3 | T | Arrives on the fan’s diverging road. |
| P1 to D | Normal | Departs direct on D. |
| P2 to D | XD | Departs via the approach-side crossover. |
| P3 to D | T, then XD | Joins the platform-fan road and crosses to D. |

A train arriving at P2 or P3 can be paired with a departure from P1 using the disjoint through-road paths. Arrival into P1 and departure off P2 or P3 use shared throat resources. The pairing table in the drawing tests those routes and berth occupations. Through-road settings must be compatible at both crossovers and actual stock must clear through the throat before using both routes together.

**Failure cases.** Removing XA loses the arrival to P1 while the other five moves still connect. A P3 usable length of 719 mm fails the 740 mm standing requirement even though that route still connects. Reserving P2 for an arriving set blocks a departure off P2.

## What the curves change

The published Minories route comparison singles out the arrival to P1 as the original plan’s immediate reverse bend. Other movements had separation between opposing curves. This study fits conventional regular-vee pairs between parallel developed roads, then rolls the full plan around a broad arc. It retains the passenger graph. The fitted crossover hands and curve lengths belong to this exercise. [Published curved and straight route comparison](https://www.rmweb.co.uk/topic/60091-theory-of-general-minories/page/18/)

Compare the counts on the developed and rolled routes in the drawing. In the developed view a tangent separates the opposing crossover curves. In the scenic view that tangent itself carries gentle curvature. Count changes of curvature sign through the running sections, with straight intervals and switch toe deflection treated separately. The resulting numbers are specific to this worked shape. Use the length between bends and the limiting stock when choosing a throat, then check coupling sweep, fouling and pointwork fit in TrackTemplate.

Each crossover leaves 260.8 mm of developed tangent between the native closure curves, including 64.7 mm between the template exit datums. These lengths become 265.5 and 65.9 mm of gently curved track in the scenic view. The two B8 exits already consume 52.0 mm of lateral space at their 300 mm datums. A 44.67 mm body-clearance comparison therefore leaves too little space for those same crossover datums.

P3 to D uses both the turnout return and XD. It has three sign changes in the developed view and four after curving. A tighter R450 developed return gains 16.3 mm of P3 standing length. Its nominal radius floor drops to 419.0 mm and fails the conservative R500 check.

Regenerate the drawing and route checks with `.venv/bin/python playbook/minories_worked.py`. Add `--check` to verify the committed drawing.

Compare the [four dimensioned permutations](PB-001-minories-permutations.md) for a single lead, a parcels kick-back, an outside double slip and a through freight road.
