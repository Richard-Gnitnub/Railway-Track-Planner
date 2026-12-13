# Turnout geometry

A turnout has a common approach and two onward routes. The switch selects the route. The closure rails lead towards the V-crossing, where a rail of the turnout road crosses a rail of the main road. The main road is the reference route for describing the turnout, even where that road curves. A plan can represent these two paths as centrelines, with the detailed rail geometry carried by the track template. [Templot Companion turnout basics](https://85a.uk/templot/companion/making_a_start.php)

## Read the turnout from the toe

![Turnout anatomy showing stock, switch and closure rails, the heel, the fine point and blunt nose, and the wing and check rails](assets/turnout-anatomy.svg)

| Part or reference | What to look for |
| --- | --- |
| **Stock rails** | The fixed running rails alongside the switch blades. The selected blade closes against its stock rail. The stock rail on the turnout side may have a local set appropriate to the switch design. |
| **Switch rails** | The moving rails, also called blades or points. Their tapered tips are at the **toe**. A template may give a precise toe datum close to those tips, so confirm which mark it uses before matching a dimension. |
| **Switch heel** | The end of the switch geometry towards the closure rails. A loose-heel design can pivot at the heel. A flexible switch moves by bending the blades. Some templates dimension a **virtual heel** short of the physical rail end. When a drawing says *heel*, identify the component and datum before measuring. |
| **Closure rails** | The running rails between the switch and V-crossing assemblies. Their alignment carries the selected leg from the switch towards the crossing. |
| **V-crossing and fine point** | The **fine point** is the theoretical intersection of the two crossing gauge lines. The physical vee has a finite-width **blunt nose** farther along the vee. Record which point a lead dimension uses. Templot distinguishes virtual lead from the switch toe to the fine point and actual lead from the toe to the blunt nose. |
| **Wing rails** | Running rail sections at the crossing that flank the vee nose and form its flangeways. |
| **Check rails** | Short rails alongside the running rail opposite the vee. The checking face guides the back of the opposite wheel flange past the nose. Check gauge and flangeway dimensions belong to the selected wheel and track standard. |

The **gauge face** is the railhead face towards the inside of a running route. In plan its trace is the gauge line. Use paired gauge lines to represent the designed gauge of each route. Use the relevant gauge lines at the crossing to locate the fine point. A track centreline describes the path through a route. Detailed checks also need the working faces of switch, crossing and check rails. [Templot Companion on switches and crossings](https://85a.uk/templot/companion/real_track.php) · [Templot Companion on wing and check rails](https://85a.uk/templot/companion/check_and_wing_rails.php) · [Templot example dimensions](https://85a.uk/templot/archive/topics/attach/attach_2609_3171_Info_Panel_2.pdf#page=1) · [Gauge O Guild turnout geometry](https://www.gaugeoguild.com/manual/02_D2_2_1_1.pdf#page=1)

The **crossing flangeway** is the gap between the wing rail and vee for the passing wheel flange. **Check gauge** is taken across the track from the checking face to the opposite running gauge face at the crossing. Each dimension has its own measuring faces and limits. [Martin Wynne on crossing and check gauge](https://85a.uk/templot/archive/topics/topic_2258.php)

### Hand, movement and orientation

Look from the switch toe towards the two exits. The turnout is **left-hand** if its turnout road diverges to the left of the main road and **right-hand** if it diverges to the right. Use the relative position of the two roads on a curve. A symmetrical split may be unhanded. Rotation preserves the hand of the physical turnout. Mirroring reverses it. [Templot Companion on split switches](https://85a.uk/templot/companion/real_track.php) · [Templot guide to handing and end-for-end placement](https://85a.uk/templot/archive/topics/attach/attach_2166_2766_TEMPLOT2_version_2-11a_Keyboard_Shortcuts_A.pdf#page=1)

A **facing** movement enters the common end and meets the switch tips before choosing a route. A **trailing** movement enters from either of the two legs and leaves by the common end. The same turnout can be facing for one train and trailing for another. On a layout plan, record the toe position and its bearing, identify the main and turnout exits, and state the direction of each intended movement. [Templot guide to facing and trailing orientation](https://85a.uk/templot/archive/topics/attach/attach_2166_2766_TEMPLOT2_version_2-11a_Keyboard_Shortcuts_A.pdf#page=1)

## Switch letter and crossing number

In a designation such as **REA B-7**, **B** identifies the B-size switch in the REA semi-curved family and **7** denotes a **1 in 7** V-crossing. Specify the switch family as well as the size. Other switch families use different dimensions or naming. Within the REA family the letters mark progressively longer switches, starting at A. Within one crossing-angle convention, a larger crossing number gives a shallower angle. Record gauge, switch family and size, crossing number and convention, and crossing form when comparing templates. [Templot Companion turnout basics](https://85a.uk/templot/companion/making_a_start.php) · [Templot Companion on switch forms](https://85a.uk/templot/companion/real_track.php)

| Convention | How to measure the divergence | Included angle `θ` |
| --- | --- | --- |
| **RAM** (right-angle measure) | Measure `N` units along one gauge-line tangent and one unit perpendicular to that tangent. | `atan(1/N)` |
| **CLM** (centre-line measure) | Measure `N` units along the bisector of the angle and one unit total separation perpendicular to it. Each tangent is half a unit from the bisector. | `2 × atan(1/(2N))` |

Templot uses RAM by default. Keep the convention attached to a number taken from a prototype drawing or template. For a curved crossing use the local gauge-line tangents at the fine point. In a curviform V-crossing the angle further along the rails can differ from the angle at the fine point. [Martin Wynne on RAM and CLM](https://85a.uk/templot/archive/topics/topic_359.php) · [Martin Wynne on the angle at the fine point](https://85a.uk/templot/archive/topics/topic_2158.php)

**Measurement example.** Draw two straight gauge-line tangents from a common fine point. If one line is 10 mm away measured perpendicular to the other at a station 70 mm along the other, the crossing is 1 in 7 RAM. Its included angle is **8.130°**. A 10 mm total separation measured at 70 mm along the bisector instead gives 1 in 7 CLM and **8.171°**. The same printed number can therefore set a different angle and lead. [Martin Wynne on crossing-angle measurement](https://85a.uk/templot/archive/topics/topic_359.php)

## Curving the two routes

![Turnout curving schematic comparing a straight host, similar flexure and contraflexure](assets/turnout-curving.svg)

There can be several radii on one template. The **host radius** describes the main-road alignment through the turnout. The **switch radius** applies to the curved part of the switch rail where the switch design has one. The **turnout radius** describes the turnout curve beyond the switch heel. Its extent depends on the crossing form. A number from a template may refer to a rail gauge face or to a route centreline. Keep that reference and the applicable segment with every reported value. [Templot Companion on switch and crossing forms](https://85a.uk/templot/companion/real_track.php) · [Templot example distinguishing rail and centreline radii](https://85a.uk/templot/archive/topics/attach/attach_2609_3171_Info_Panel_2.pdf#page=1)

- **Regular V-crossing.** The turnout curve ends before the fine point. The short entry portion follows the main-road curvature. Templot calls it an entry straight in the uncurved template.
- **Generic V-crossing.** The turnout curve reaches the fine point. There is no added entry straight.
- **Curviform V-crossing.** The turnout curve continues through and beyond the fine point. This changes how the branch leaves the crossing and can help it follow a diverging alignment.
- **Parallel V-crossing.** This is a regular form with a return curve beyond the crossing that brings the turnout road parallel to the main road. [Templot Companion crossing forms](https://85a.uk/templot/companion/real_track.php)

In **similar flexure** the host bends towards the turnout side. In **contraflexure** it bends away from that side. Templot describes these as positive and negative curving relative to the turnout hand. For a curvature check on the plan, choose a travel direction and use a spatial sign convention such as positive for a left bend along that traversal. Reversing the travel direction reverses all curvature signs. An S-bend is a change of sign **within** one traversal. Check the full route through the switch, crossing and approach. A contraflexure regular turnout can have a sign change on the turnout road where its turnout curve hands over to the host-direction curve at the crossing. [Templot Companion on contraflexure](https://85a.uk/templot/companion/real_track.php) · [Martin Wynne’s curved-turnout example](https://85a.uk/templot/archive/topics/topic_1192.php) · [Templot example of positive main-road curving](https://85a.uk/templot/old/tut5_text.htm)

## Checks before fixing a turnout position

1. **Check the three ends.** Match the common approach, main exit and turnout exit to the adjoining alignments. Compare positions and tangents at the actual joins. Preserve the host alignment when the design depends on its existing curve.
2. **Check each travelled route.** Follow both ways through the switch and adjoining track. Check the tightest centreline radius, curvature reversals, and clearance with the stock expected to use that route. On a circular centreline segment, a 120 mm chord with a 3 mm sagitta gives a radius of `120²/(8 × 3) + 3/2 = 601.5 mm`. Use that calculation only for a circular segment. A varying curve needs a local curvature check.
3. **Check the whole footprint.** Allow for the switch drive, closure rails, crossing, timbering and check rails. Check nearby pointwork, structures and board seams. Test how much usable train or shunting length remains beyond each fouling limit.
4. **Keep the template with the plan.** Record the hand, facing direction for each movement, toe and exit datums, crossing form, crossing number and convention, and the tightest verified radius with its reference line. Before building, verify rail faces, gauge, flangeways and blade clearance against the intended wheel and track standard. [Templot Companion on check-rail clearance](https://85a.uk/templot/companion/check_and_wing_rails.php) · [Martin Wynne on checks for adjacent pointwork](https://85a.uk/templot/archive/topics/topic_2409.php)
