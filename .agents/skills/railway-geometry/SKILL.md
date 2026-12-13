---
name: railway-geometry
description: Specify, implement or review analytic model railway geometry, including curvature, turnout routes, alignment connections and clearance calculations.
---

# Verify railway geometry

1. State model units, coordinates, parameter bounds, heading, curvature sign and traversal orientation. Keep model tolerances separate from numerical and sampling errors.
2. Prefer analytic curves and invariants. Test endpoint position, tangent, limiting cases, reversal, reflection and rigid transformations as applicable.
3. Traverse the whole operational route. Check signed curvature and independently verify representative values. Identify the separation between opposing bends and apply the layout-specific policy.
4. For standards-derived dimensions, record issuing body, source, revision, scale, gauge, applicability and tolerance. Send production turnout design through the detailed geometry boundary.
5. Keep pure Python calculations separate from rendering and external applications. Use named types, explicit failure results and independent test examples.
