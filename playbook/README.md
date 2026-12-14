# Pointwork planning playbook

An illustrated reference for planning model railway turnouts, crossovers and junctions. It covers how pointwork works, which arrangement serves a movement, and when a modelling adaptation such as a curviform vee helps. Read the chapters and open the SVGs with ordinary Markdown and image viewers.

Use the geometry and construction checks here to choose a formation and set its acceptance criteria. TrackTemplate produces the detailed drawings and CAD from the agreed alignment, dimensions and constraints.

![Four schematic ways to connect two running lines](assets/crossover-configurations.svg)

| Start with | Use it to |
| --- | --- |
| [Turnout geometry](turnout-geometry.md) | Read switch form, crossing angle and lead. Check toe deflection, the travelled radius and the three joins. |
| [Configurations and crossovers](configurations.md) | Compare crossover, diamond, slip and tandem geometry. Check transitions, swept clearance and fouling limits. |
| [Modelling adaptations](modelling-adaptations.md) | Choose V-crossing geometry, fit curved or Y-shaped formations, compare slews, and check wheel and rail compatibility. |
| [Timbering straight track, turnouts and crossovers](timbering.md) | Read sleeper spacing at a panel joint, compare equalised and other turnout timber angles, and check shared chair support against the XO3 example. |
| [Worked Maryport XO3 comparison](maryport-xo3-worked-example.md) | Compare regular and curviform yard-side vees against an exact, fixed layout reference. |
| [Full Maryport XO3 fit](maryport-xo3-full-fit.md) | Compare both native two-turnout assemblies and measured joins against the frozen R13 connector. |
| [Futers track arrangements](../docs/playbooks/PB-002-three-point.md#compare-the-futers-arrangements) | Compare how pilot pockets, release roads, staging and a sector plate change the moves a compact layout can make. |
| [Track-planning playbooks](../docs/playbooks/README.md) | Compare other arrangements and vertical routes, including the Moor Street traverser, helices and a room incline. |
| [Layout planning worksheet](planning-worksheet.md) | Record fixed alignment, required movements, candidate templates and the checks that decide between them. |

## Use it on a layout

1. Start with the trains and movements you need. Draw the permitted routes and reserve track for reversals or stabling.
2. Keep the accepted host roads and board interfaces fixed while comparing candidates. Record turnout hand, facing, switch family, crossing number and crossing form for each trial.
3. Check the complete travelled route. Verify joins, curvature, usable length and stock clearance. Review the TrackTemplate drawing against the construction checks before building.

**Templot starting point.** For an ordinary crossover between adjacent roads, start with a regular V-crossing and set the road spacing. For a branch that needs to peel away, test whether a curviform V-crossing improves the actual exit. Plot both options against the same fixed interfaces. The form of the vee and the curvature of the entire host turnout are separate choices. [Templot Companion crossing forms](https://85a.uk/templot/companion/real_track.php) · [Martin Wynne’s crossover and diverging-branch guidance](https://85a.uk/templot/archive/topics/topic_3198.php)

Figure captions identify schematic diagrams, prototype dimensions and measured trial geometry. To regenerate the introductory schematics, run `python3 illustrations.py` from the playbook directory.
