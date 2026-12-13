# Architecture

## Canonical data

Layout JSON schema 1 records stable IDs, coordinate and gauge profile, local rules, track, ports, topology, feature geometry, stopping limits, operational movements, and spacing checks. Each layout has its own state and decisions. Model coordinates use millimetres, +x right, +y up. Headings are radians measured counter-clockwise from +x. A port heading points outward from its element. Connected ports must coincide and face in opposite directions. Track routes are directed from entry to exit. A movement can use a route in either direction.

Geometry uses immutable curves parameterised by distance. Lines and arcs are analytic. Transitions define linearly varying signed curvature and numerically integrate their tangent. Imported surveyed or digitised polylines keep their vertices and expose their geometry provenance. A sampled source cannot certify continuous radius, curvature or native pointwork details. The canonical format omits generated drawing coordinates and layout/editor state.

## Modules

| Module | Responsibility |
| --- | --- |
| `geometry` | Parametric curves, poses, signed curvature, sampling and bounds |
| `model` | Immutable layout records and schema parsing |
| `operations` | Directed path search, movement continuity, stopping capacity and shared-resource conflicts |
| `validation` | Independently check model geometry, connections, spacing and movements |
| `instructions` | Translate the supported move sentence to an explicit request |
| `editing` | Fit local alternatives and compare protected records by stable ID |
| `storage` | Canonical JSON, hashes, atomic file writes and accepted revision recovery |
| `export`, `viewer` | Source-labelled SVG, PNG and an offline SVG viewer |
| `maryport` | Legacy source audit and projection, kept outside the geometry kernel |

Pillow renders PNG. The planner runs independently of FreeCAD, CAD kernels, browsers and AI services. The browser viewer runs locally and consumes generated SVG.

## Decision and integration boundaries

A proposal produces a new revision, report and drawings in a separate directory. Recovery checks the revision against its own tracked decision and canonical SHA-256. Review the diff and evidence. Only an owner-reviewed decision can advance the accepted pointer under the repository workflow. An accepted file is restored by recovering its existing pointer. Superseded files remain in the revision history.

Track Planner owns nominal centreline geometry and the operation graph. A future TrackTemplate exchange should carry origin, coordinate conventions, layout and revision IDs, scale and gauge, ports, route directions and explicit pointwork design parameters. TrackTemplate owns verified native detailed geometry. A future TrackTemplate readback must check ports, handedness, routes and source hashes before displaying an overlay. FreeCAD and baseboard adapters belong outside the core. Baseboard projects own structural design and manufacture. The operation graph can supply a separate automation system with route IDs and resource conflicts.

This cycle uses explicit user or agent-authored operational paths. Alternative route enumeration, movement scheduling, signalling, native turnout construction, swept rolling-stock envelopes, detailed seam engineering, and verified DXF or CAD exchange remain staged later.

## Operations over an accepted layout

The Maryport R13 operating record binds to the canonical geometry hash. Turnout mates and lift-out cuts divide accepted routes by chainage for route search. Each turnout allows common–normal and common–branch movements. The two diverging legs cannot connect by chaining two links. The accepted curve records and source coordinates stay fixed.

A fitted lift-out supplies both insert traversals. Removing it leaves the fixed approaches and excludes both spans from the operational graph. The door checker uses the installed or retained source footprints as appropriate. The operational validator recognises only the bounded, named turnout contacts. Raw geometry validation continues to describe the unspecialised snapshot.
