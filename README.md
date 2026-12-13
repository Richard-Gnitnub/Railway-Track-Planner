# Railway Track Planner

Railway Track Planner keeps a model railway’s accepted geometry in version-controlled data. A local edit pins the accepted revision, changes only the declared scope, checks the result, and generates a candidate with evidence for review.

## Run locally

Open this directory in PyCharm. The shared **Planner validate demo** and **Planner regression** configurations use `.venv/bin/python`. Select that interpreter for project indexing if PyCharm prompts.

```bash
./scripts/setup.sh
./scripts/check.sh
.venv/bin/railway-plan demo --output build/first-demo
```

Open `build/first-demo/full-comparison.html` or `local-comparison.html` in a browser. Both views use a common model-space frame across revisions. The output includes before and candidate SVG and PNG drawings, canonical JSON, and a change report. [Recorded example](docs/evidence/demo/report.json)

## Propose a local change

```bash
.venv/bin/railway-plan translate layouts/demo/state.json \
  'Move XO3 closer to XO1 without introducing reverse curvature.' \
  --revision R01-XO3-01 --min-radius 420 --max-radius 660 --step 10
.venv/bin/railway-plan propose layouts/demo/state.json layouts/demo/move-xo3.json \
  --output build/proposed
.venv/bin/railway-plan route build/proposed/candidate.json ARRIVAL
.venv/bin/railway-plan recover layouts/demo/state.json
```

The translator accepts the demonstrated form, stable IDs and explicit search limits. The typed request can also be authored directly. The solver currently refits a nominal line–arc–line route between fixed tangent ports. It examines a bounded radius grid and minimises longitudinal distance from its entry curve tangent point to a fixed datum. It validates affected operational paths for reverse curvature. Turnout handedness changes and detailed pointwork remain separate development items.

Use `profiles` to list nominal OO, EM and P4 profiles.
Use `path LAYOUT FROM_PORT TO_PORT` to find a shortest connected traversal for review.
For any canonical layout, use `validate LAYOUT`, `export LAYOUT DRAWING.svg`, `export LAYOUT DRAWING.png`, `verify-export LAYOUT DRAWING`, or `view LAYOUT VIEWER.html`. Add `--movement ID` to a drawing command to display one route. Use `compare BASELINE CANDIDATE --allow ELEMENT` to check edit scope independently.

## Layout records

- [Synthetic R01](layouts/demo/state.json) exercises scoped movement, clearance limits, save/reopen, and baseline recovery.
- [Maryport](layouts/maryport/README.md) recovers the owner-accepted R13 alignment. The historical R12 XO3 replay and exact source hashes are recorded.
- [Barrow R17](layouts/barrow/README.md) preserves the exact approved native source and independent constraints.
- [Planning playbooks](docs/playbooks/README.md) cover Minories, Ian Futers-style layouts, curved crossovers, curved throats and headshunts.

See [architecture](docs/architecture.md), [rule definitions](docs/rules.md), and [project state](docs/project-state.md) for current capability and follow-on work.
