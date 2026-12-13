# PB-001 — Minories-style station throat

## Purpose and references

Provide frequent arrivals and departures at a compact three-platform passenger terminus. Cyril Freezer drew inspiration from the Metropolitan Railway station at Liverpool Street. The Model Railway Club built its own EM interpretation with longer pointwork and room for a locomotive and four coaches. The club describes Freezer's crossover arrangement as limiting movements to one reverse curve. Measure each route in a new design before drawing a conclusion about reversals. [The Model Railway Club, *Minories*](https://themodelrailwayclub.org/layouts/minories/), [East Surrey N Gauge, *Minories #1*](https://esngblog.com/2023/11/04/minories-1-the-original-design-still-1/).

## Inputs and connectivity

Take fixed approach ports for the arrival and departure roads, platform stopping and clearance limits, throat length, permitted curve radii and track centres, and lengths for each train type. Specify whether locomotive-hauled services require a pilot, a separate departure engine or a release road.

Start with two running roads and two opposing crossovers in sequence. Use the first crossover to give arriving trains access to the second road. Use the other crossover to give trains from the first road access to the departure road. Continue the first road to platform P1. Split the second road at turnout T to serve P2 and P3. Model each turnout toe, normal leg and diverging leg separately.

## Variants and constraints

- **Straight approach.** Fit the crossovers between the fixed approach ports and the platform ladder. Adjust crossover station, separation, and the ladder position within the approved region. Test the compact and the lengthened throat against the same train and platform requirements.
- **Curved approach.** Retain the accepted through alignments as the normal routes through the crossovers. Vary crossover positions and flexure within those alignments. Check both signed-curvature sequences and the swept envelope at the inner platform and between the two roads.

Two crossovers give flexible access with modest pointwork. Lengthening the throat to reduce curvature consumes platform or approach space. A short platform can pass a connectivity test while failing the service plan. A locomotive behind a train at the stop blocks may need a departure locomotive or a separate release movement.

## Example and verification

Use an original two-road schematic with crossovers XA and XD. XA carries an arrival to the second road and XD carries a departure from the first road. List every authorised passenger movement.

| Movement | Required diverging moves |
| --- | --- |
| Arrival road to P1 | None |
| Arrival road to P2 | XA |
| Arrival road to P3 | XA, then T |
| P1 to departure road | XD |
| P2 to departure road | None |
| P3 to departure road | T |

For an illustrative 720 mm train, give P1, P2 and P3 usable lengths of 800, 750 and 745 mm. Verify that all six movements reach their intended platforms and fit. Measure usable length between clearance and stopping limits. Check that arrival to P2 conflicts with departure from P2 and that shared pointwork is reserved. Test independent routes for both resource conflict and swept-envelope overlap before allowing simultaneous movements.

For each variant, inspect every route in both traversals and compare reversal count, spacing between opposing bends and minimum radius. Remove XA in a disposable case. Arrivals to P2 and P3 must fail. Reduce P3's usable length to 719 mm. Its 720 mm train must fail the capacity check even though the graph still connects.
