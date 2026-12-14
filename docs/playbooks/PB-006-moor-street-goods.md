# Moor Street with a low-level goods shed

Keep two passenger platforms and their locomotive traverser at the upper level. Add one upper goods road, one wagon lift and a cutaway below it with two shed roads. The passenger and goods roads have separate staging mouths. In this version the two staging roads represent their respective connections beyond the scene. The lower shed has no second rail entrance. Each wagon reaches it through the lift.

At Moor Street, the Great Western Railway brought road carts into the lower sheds and railway wagons down from the upper yard. Shed A had a 30-ton lift for a wagon up to 25 ft over buffers, with a railhead drop of 24 ft 1½ in. Capstans drew wagons between the lift, the lower traverser and its two sidings. At 4 mm/ft the prototype wagon limit is 100 mm and the railhead drop is 96.5 mm. The model uses one shorter wagon, a 108 mm drop and a compact shelf along the cutaway. [GWR goods equipment, May 1917](https://www.warwickshirerailways.com/gwr/moorstreet-gwr-article2.htm) · [Contemporary section](https://www.warwickshirerailways.com/gwr/gwrms1204.htm) · [Plan of the two sheds](https://www.warwickshirerailways.com/gwr/gwrms1205.htm)

![Dimensioned plan of the two levels at matched scale, with a side section through the wagon lift and its lower transfer table](../../playbook/assets/moor-street-two-level.svg)

## Fit both levels into the same shelf

The passenger throat uses the worked layout’s B7 and B8 arrangement on an enlarged radial strip. Most of the visible plain track follows the R6,600 scene datum and its offsets. The wagon lift and lower table use a common straight tangent. On the upper level, fixed tangent track fills the length occupied by the table below. The cage uses the same horizontal rail line at both levels, with 1 mm trial rail gaps at its landings. At the lower level the table locks against the lift on road A's alignment. For road B it shifts 60 mm along the normal to the track. Its approach faces are parallel throughout. [Passenger station and locomotive release](PB-006-moor-street.md)

| Check | Worked result |
| --- | ---: |
| Overall length × depth with passenger and goods staging, shared shelf and moving module envelopes | 3,717.1 × **556.2 mm** |
| Conservative running-radius floor | **724.0 mm** |
| Passenger release road to upper goods road | 80 mm centres, 41.7 mm nominal body gap |
| Lower shed roads A to B | 60 mm centres, 21.7 mm nominal body gap |
| Upper goods stage and visible standing berth | 460.0 and 2,194.8 mm |
| Lower standing lengths at A and B | 1,165.5 and 935.0 mm |
| Lift travel and nominal lower railhead to upper deck underside | 108.0 and 92.0 mm |
| Usable length between 8 mm reserves on each 120 mm moving deck | 104.0 mm |

The body gaps use the playbook’s conservative 260 × 37 mm test bodies with 186 mm between pivots, even though the shed handles short wagons. The upper goods stage takes a 90 mm pilot, two 72 mm wagons and 20 mm stopping room. The passenger staging remains 760 mm. A 50 mm tall wagon envelope under the 16 mm upper deck stack leaves 42 mm nominal overhead clearance. Check beams, stops, coupling tools and lighting against that space. The front edge sits 125 mm from lower road A and 65 mm from road B in the developed frame. Leave that reach clear in the open cutaway. Put removable roof or fascia pieces over the cage and table so both rail joints and both deck locks remain accessible.

## Run a wagon down to the shed

1. Bring the cut into the upper goods road. Uncouple one wagon short of the lift. Park the pilot and remaining wagons on the fixed road. Use an accessible hand-operated wagon tool or a controlled capstan line for the single-wagon movements.
2. Lock the cage at the upper landing, open that mouth and draw the 72 mm wagon fully on. Allow 20 mm stopping room within the 104 mm usable deck. Raise both wagon restraints, close and protect both fixed mouths, then lower the cage.
3. Lock the cage at the lower landing. Lock the empty table in alignment A before opening the joint. Draw the wagon fully onto the table. For road A, keep that alignment locked and draw the wagon into the clear shed road. For road B, secure the wagon and protect every mouth before moving the table sideways. Lock at B and draw the wagon into the clear road.
4. Collect an outbound wagon by reversing the sequence. The pilot stays upstairs. Keep any second wagon behind its clearance mark while the table is occupied.

An 88 mm wagon plus the same allowance needs 108 mm, so it fails the worked capacity by 4 mm. A wagon overhanging either end reserve, two wagons, unsecured stock or an open approach prevents deck travel. A cage between floors, an unlocked table or a table at B closes the cage-to-table route. An occupied receiving road blocks the move off the table. The section shows the working positions and nominal deck space. Fit the shaft, indexing, rail joints, wiring and structural openings to the actual mechanism and stock before building. Use TrackTemplate for the detailed track drawings.

Regenerate the figure with `.venv/bin/python playbook/moor_street_goods.py`. Add `--check` to verify the SVG and the geometry, capacity and movement checks.
