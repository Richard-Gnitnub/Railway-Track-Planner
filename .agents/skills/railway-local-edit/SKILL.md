---
name: railway-local-edit
description: Translate a railway planning request into a scoped geometric objective, run a deterministic local edit and preserve the accepted source.
---

# Propose a local edit

1. Recover the accepted layout and its exact revision. State the objective, reference IDs, adjustable IDs, fixed anchors and allowed dependencies.
2. Translate plain language into explicit constraints and objective values. Treat handedness, facing, toe position, rotation and crossing geometry as independent inputs.
3. Solve only inside the named boundary. Validate candidates and rank feasible alternatives using the same objective and hard constraints.
4. Compare every other record with the baseline. Save the candidate separately and generate a diagram pair and change report.
5. Report the binding constraint if there is no feasible solution. Ask the owner when a different requirement or wider edit region is necessary. Owner acceptance is required for promotion.
