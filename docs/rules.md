# Initial design rules

A layout revision owns its thresholds. Nominal track centres, radius, vehicle assumptions and local exceptions do not transfer between layouts.

| ID | Level and applicability | Units and tolerance | Verification |
| --- | --- | --- | --- |
| GEO-001 | Mandatory at route ends, adjacent curves and connections | mm, `endpoint_mm` | Compare model positions |
| GEO-002 | Mandatory at the same interfaces | rad, `tangent_rad` | Compare shortest signed angle, accounting for outward ports |
| GEO-003 | Mandatory where a transition meets an analytic curve | mm⁻¹, `curvature_per_mm` | Compare analytical endpoint curvature |
| GEO-004 | Mandatory for analytic curves | mm, `min_radius_mm` | Bound maximum curvature using endpoint extrema |
| GEO-005 | Mandatory on declared no-reverse routes and movements, preference elsewhere | mm⁻¹, `curvature_per_mm`. Relief distance in mm, `reverse_min_straight_mm` | Classify signed curvature in travel direction and check intervening straight length |
| GEO-006 | Mandatory between tracks in different elements | mm, `endpoint_mm`, drawing-independent sampling at `sample_step_mm` | Test sampled segments for intersections and contact outside declared joins |
| GEO-008 | Mandatory for analytic curves | mm⁻¹, greater of `curvature_per_mm` and 0.01% of the curve's maximum curvature | Independent central-point curvature check |
| GEO-009 | Advisory on sampled source, mandatory where a no-reverse claim is required | Sample resolution inherited from source | Refuse analytical certification from sampled geometry |
| CLR-001 | Mandatory for configured track pairs | mm, pair minimum with `endpoint_mm` tolerance | Check sampled segments for minimum separation |
| CLR-002 | Mandatory for configured room and obstacle polygons | Model mm, sample step `sample_step_mm` | Check samples against polygon boundary and interior |
| OPS-001 | Mandatory for usable sections | mm, section must be inside route chainage | Compare stopping limits with route length |
| OPS-002 | Mandatory for declared movements | Explicit port relation and train length in mm | Check path continuity and capacity at the stopping position |

Rules on sampled segments are resolution-limited. The spacing check evaluates centrelines. Set pair limits from the layout’s own evidence. Swept vehicle envelopes, detailed pointwork and seam allowances require additional verification. Scenic maximum radius and transition placement remain design preferences, with the approved requirement recorded for the applicable layout.

## Scale and gauge presets

All three initial presets use 4 mm/ft (1:76.2). The nominal track gauges are OO 16.5 mm, EM 18.2 mm and P4 18.83 mm. Custom profiles can supply another scale ratio and track gauge. [Double O Gauge Association](https://doubleogauge.com/) · [EM Gauge Society](https://emgs.org/about-em/about-the-society/) · [Scalefour Society Digest 1.2](https://www.scalefour.org/downloads/p4-standards-1-2v2-4.pdf#page=2)
