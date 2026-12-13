---
name: railway-regression
description: Compare an edit against its exact accepted input and review geometry, topology, operating evidence and derived exports for unintended changes.
---

# Review a planning regression

1. Use the named baseline, canonical hash and allowed scope. Review the complete diff and compare unaffected records by stable ID.
2. Select checks for the changed behaviour and its consumers. Run a baseline, a valid candidate and relevant mutations through the normal entry points.
3. Exercise the failure path, persistence and reopen, then regenerate derived output. Check source identity, revision, extent and expected geometry.
4. Run the project suite using the intended checkout and environment. Account for test collection, failures, missing checks and skips.
5. Report the exact revision, commands and results. Leave failed tolerances and accepted baselines intact until an authorised design or rule change resolves the issue.
