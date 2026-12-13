# R01 development state

The initial cycle proves the development environment, deterministic core, one controlled nominal edit, and its recovery and regression workflow. The first five playbooks and a read-only SVG viewer support review.

| Layout | State | Authoritative records |
| --- | --- | --- |
| Synthetic R01 | Reproducible planning and regression example | [State](../layouts/demo/state.json) and [acceptance record](../layouts/demo/decisions/synthetic-reference.json) |
| Maryport | R13 recovers from the exact owner-designated XO3 alignment. R12 history and closer replay verified. All nine mandatory findings reviewed. | [Accepted state](../layouts/maryport/state.json) · [Maryport source record](../layouts/maryport/README.md) · [Findings review](evidence/maryport-r13/README.md) |
| Barrow | Approved R17 native source verified. The planner port mapping remains open. | [Barrow R17 source record](../layouts/barrow/README.md) |

## Development cycle evidence

The synthetic request checks 25 options and selects a 660 mm radius. Nominal longitudinal separation falls from 59.423 to 3.154 mm. The declared passenger train is 180 mm and the usable platform length is 220 mm. The report lists XO3 as the only changed record. CI regenerates the candidate twice from separate entry points and compares the canonical files and reports. The accepted R01 remains recoverable as tracked. [Example report](evidence/demo/report.json)

## Next work

1. Map explicit turnout ports and represent the two mutually exclusive lift-out states. Verify platform access, rolling-stock clearance and the retained seam with detailed TrackTemplate geometry.
2. Extend the directed path search with operational alternative selection and vehicle-envelope checks. Convert playbook examples into regression fixtures where the required dimensions and topology are verified.
3. Finish planning interactions, verified TrackTemplate exchange and FreeCAD readback after the real-layout editing workflow is reproducible.

See the [source review](source-review.md) for exact reference repository revisions.

The repository stays private. This GitHub account currently returns HTTP 403 for private-repository branch protection. Use the owner-review pull-request workflow with the `regression` check. GitHub-enforced protection requires a plan supporting private-repository protections.
