# PB-002 — Victoria Park and Newcastle Haymarket on curves

These two 00-BF worked plans adapt Ian Futers’s published arrangements. Each shares its operating layout with the named example and uses original positions, dimensions and a gradual curve through the throat and the platforms. The later O-gauge Haymarket used curved turnouts. Chris Mears also explored how to place Victoria Park’s points and platforms on a curve. [East Surrey N Gauge, *The three-point trick*](https://esngblog.com/2020/10/27/the-three-point-trick/) · [Prince Street, *Variations on Victoria Park*](https://princestreet.wordpress.com/2013/08/20/variations-on-victoria-park/)

| Plan | Turnout references | Reference curve | Scene envelope | Overall depth with staging | Verified nominal running-radius floor |
| --- | --- | ---: | ---: | ---: | ---: |
| Victoria Park | B6, B8, B6 | 2,850 mm | 1,935 × 419 mm | **419 mm** | **541 mm** |
| Newcastle Haymarket | B6, B7, B8 | 3,400 mm | 1,845 × 429 mm | **469 mm** | **539 mm** |

Both overall depths are below **600 mm** and both running-radius floors exceed **500 mm**. Dimensions use a chord-horizontal frame. Each dashed staging road represents 520 mm of usable lead outside the scene. The sizes are exercise settings for these two examples.

## Victoria Park

![Curved Victoria Park plan with single staging road, two unequal platform faces, parcels road and pilot pocket](../../playbook/assets/futers-victoria-park.svg)

Keep the **single staging road**, the unequal passenger berths, the parcels road and the pilot pocket. T1 and T3 form a B6 crossover to the three-car face. On the other arm, T2 divides the parcels road from the two-car face. The pilot pocket extends from T3's normal leg. [Published Victoria Park plan](https://esngblog.com/wp-content/uploads/2016/12/victoria-park-actual.png) · [Victoria Park operating variants](https://www.rmweb.co.uk/topic/183632-ian-futers-victoria-park-plan/)

- **Direct arrivals.** C reaches the three-car face via T1 and T3. C reaches the two-car face and parcels via T1 and T2.
- **Pilot move.** H leads directly to the three-car face. To reach C from H, the locomotive must stand clear of T3 on the three-car road, then reverse. Check this move with the expected stock standing at P3. A train occupying the clearance point can block it.

| Road | Standing length | Exercise requirement |
| --- | ---: | ---: |
| P2, two cars | 454.2 mm | 320 mm set + 20 mm stopping allowance |
| P3, three cars | 700.8 mm | 480 mm set + 20 mm stopping allowance |
| Parcels | 552.6 mm | 200 mm cut + 20 mm stopping allowance |
| Pilot pocket H | 120.0 mm | 90 mm loco over couplings + 20 mm stopping allowance |

## Newcastle Haymarket

![Curved Newcastle Haymarket plan with two staging leads, three-turnout fan, island platform and a locomotive stub](../../playbook/assets/futers-newcastle-haymarket.svg)

Keep the **two staging roads**, the island platform and the short locomotive stub. W1 is the central B6 fork. Its two exits use 650 mm flat-reference connector arcs to meet the trailing B7 and B8 turnouts on the outer platform roads. The two different staging functions survive the curve. [Published Haymarket plan](https://esngblog.com/wp-content/uploads/2020/10/20201027_135549.jpg) · [Futers’s later curved iteration](https://esngblog.com/2020/10/27/the-three-point-trick/)

- **Direct arrivals.** C1 reaches P1 only. C2 reaches P1 and P2. The stub H reaches P2.
- **Platform transfer.** P1 to P2 requires both traversals via C2, with the whole train clear of W1 before reversing. C1 to P2 has no direct route. Treat the shared turnout and each occupied platform as limits on simultaneous movements.

| Road | Standing length | Exercise requirement |
| --- | ---: | ---: |
| P1 | 611.0 mm | 480 mm set + 20 mm stopping allowance |
| P2 | 722.0 mm | 480 mm set + 20 mm stopping allowance |
| H, locomotive stub | 135.0 mm | 90 mm loco over couplings + 20 mm stopping allowance |

## How the curve and checks work

Lay out the connected centre-lines in developed coordinates. Use the [B6–B8 turnout readbacks](../../playbook/assets/futers-b-turnouts.json) from the 00-BF ladder exercise. Match the connector endpoints and bearings, then roll the whole arrangement around one reference arc. The common transformation preserves coincidence and tangency at the track joins and preserves spacing between concentric roads. The through roads at the toes are curved along with the platforms. The staging extensions stay straight and tangent at the scene boundary. [OpenTemplot circular curving construction](https://github.com/openTemplot/openTemplot/blob/d249715060e6871b28ddcc93ee2e08cfc1383ddb/math_unit.pas#L9986-L10022)

The conservative curvature budget adds the greatest source curvature to the contribution from the scenic bend. All running paths lie on or outside the centre-line datum and within 15° of the developed approach. With scenic radius `R`, the added curvature is bounded by `(1 + sin² 15°) / R`. The tightest developed link is R680 at Victoria Park and R650 at Haymarket. Taking the reciprocal of the total curvature budget gives the floors above. The switch toe deflection is a pointwork angle and is checked separately from smooth running radius.

The bends are planning centre-lines. A global roll changes lead lengths on offset roads, so use the specified B6–B8 families when fitting the detailed curved templates in TrackTemplate. Green ticks mark **provisional** standing limits. Check the actual fouling points, stock sweep, platform offsets and coupling reach against the finished template. Regenerate both drawings with `.venv/bin/python playbook/futers_curved.py`.
