# PB-003 — Curved crossover

## Purpose and references

Connect two existing alignments using a pair of turnouts and a nominal connecting route. Compare conventional pointwork, similar flexure, and contraflexure where the host alignments can support them. Templot describes prototype switch arrangements and contraflexure, including split switch practice. Use it to inform terminology and refer detailed design to TrackTemplate or another production geometry source. [Templot Companion, *Real track*](https://85a.uk/templot/companion/real_track.php).

## Inputs and connectivity

Use both accepted through alignments, the allowed chainage interval on each, desired crossover facing and handedness, route endpoints, operational train envelope, minimum radius, continuity requirements and rules for reverse curvature. Represent a continuous normal route along each host and a separate diagonal route through both turnouts. Identify available spacing between existing pointwork and the defined keep-out areas.

## Adjustments and constraints

Vary the two turnout toe stations, flexure, crossing angles and connecting transition lengths when authorised. Treat handedness, facing direction, toe station and angle as independent attributes. Compare solutions at the same required fixed ports and apply the same clearances to all. Assess crossing angle and closure with detailed track geometry before treating a nominal solution as buildable.

A small separation can require short radii or abrupt curvature changes. A long connector can run into other pointwork, a platform or a baseboard seam. A lateral transfer with equal endpoint headings and less than one full turn has zero net signed curvature. A curved route of this kind must bend in both directions. This makes a strict no-reversal request infeasible for ordinary crossovers between parallel straight roads.

## Example and verification

Consider two concentric arcs, with the inner and outer through routes locked. Vary the branch point chainages inside their allowed intervals and compare signed curvature along the full crossing route. Verify exact preservation of both hosts and compare endpoint position, tangent, curvature signs, radius and clearance. Test the equal-heading parallel case separately and expect an infeasible result under a strict no-reversal requirement.

For the Maryport XO3 beta, use the repository's sourced Maryport records and owner-defined edit region. Confirm that XO1 is fixed and XO3 alone moves closer within the allowed profile. Test any authorised handedness change separately from the position change. Record the curvature sequence in each traversal, the usable lengths and the source and candidate hashes. Rerun from the accepted revision to reproduce the result.

The executable R01 demo exercises local geometry, baseline preservation and an operational movement using synthetic data.

```sh
.venv/bin/railway-plan demo --output build/playbook-xo3
.venv/bin/railway-plan validate build/playbook-xo3/candidate.json
.venv/bin/railway-plan route build/playbook-xo3/candidate.json ARRIVAL
```

Expect a clean validation result, `XO3` as the sole changed ID, a smaller separation from `XO1` and an arrival with 220 mm usable. Compare `full-comparison.html` and `local-comparison.html` from the generated directory. The demo covers the editing workflow. Maryport-specific pointwork requires the separate beta evidence above.
