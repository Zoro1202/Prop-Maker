# Mesh pattern library

Use the outline and the intended motion to choose a construction. Measure the new object first. The examples supply tested connections, material slots and seam placements. Their dimensions are illustrative.

| Required feature | Import from `patterns` | Boundary and example |
|---|---|---|
| A passage through a wall with a round head | `ArchedOpening` | A pair of 15-edge loops, front and rear. [Arched passage](../assets/portal.py) |
| A stepped roof or awning | `roof_courses` | One stepped slope, optionally open at its high end. [Slate canopy](../assets/canopy.py) |
| Recessed window, drawer lip or raised panel | `panel_profile` | Four existing corners in, four corners out. [Window](../assets/sash.py) and [drawer](../assets/printshop_chest.py) |
| A wire, rope or hose wrapping around a drum | `wound_lead` | A path starting after the last connected ring. [Cable reel](../assets/printshop_reel.py) |
| A flat flange between two section densities | `transition_2to1` | Join N corners to 2N existing vertices. [Case to barrel](../assets/flat_six.py) |
| Raised cooling fins or ribs | `fin_stack` | Extend one open section and return the matching core. [Cylinder bank](../assets/flat_six.py) |

Run `python prop-maker/scripts/patterns.py --show fin_stack` to see the current signature, or read [the implementation](../scripts/patterns.py). Use Python 3.10+ or Blender 4.5+. Recipes loaded by `make.py` can directly import `patterns`, `surface`, `geometry` and the bundled examples.

## Compare variants

`python prop-maker/scripts/patterns.py --gallery ./patterns.html` writes a single offline file. Open it in a browser to orbit the original polygons, highlight UV seams or change the dimensions. Drag to rotate, scroll to zoom or hold Shift while dragging to pan. Use the view buttons or keyboard arrows for precise adjustments. The hinge control previews the approved motion of the example. The code section shows the selected recipe in its rest pose. English is the default. Add `--lang ko` for Korean.

The viewer uses the original face boundaries and base colors. The Blender build adds surface relief and checks UV packing and intersections. The winding example is part of the full print studio recipe.

## Use a pattern in a recipe

Start with one feature. Save the following as `my_entry.py` in a working folder. This example has a confirmed rotating leaf. Pass `leaf_name=None` for a permanently open passage. A solid decorative door needs a recessed panel instead.

```python
from patterns import ArchedOpening
from portal import build as make_entry


def build():
    opening = ArchedOpening(clear_width=1.32, spring_height=1.94,
                            wall_width=3.1, wall_height=3.2, wall_depth=.36)
    return make_entry(opening, leaf_name="Gate")
```

Run these commands from the folder containing `prop-maker/`. Use new output directories.

```sh
python prop-maker/scripts/make.py --recipe my_entry.py --validate-only
python prop-maker/scripts/make.py --recipe my_entry.py --draft-obj --out ./entry-draft
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe my_entry.py --out ./entry --size 2048
blender --background --disable-autoexec ./entry/Blender/portal.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --body Portal_Body --moving Portal_Gate --opening Portal_Gate Y .6 --swing Portal_Gate Z -90
```

Recipes use metres, +Y up and −Z forward. The example swings about +Y in the recipe. In the exported Blender file the same outward motion uses a negative rotation around Z. Inspect the actual origin and axes of other files.

**Reusing a feature inside a larger object.** Allocate one `Surface` per rigid group. Omit the parent faces that would cover the feature. Pass the remaining boundary indices to a pattern. Connect the returned indices to the rest of that surface before calling `s.finish(part)` once. A completed example is a standalone prop. Appending it to another closed mesh leaves two shells.

## Pattern checks

### ArchedOpening

- `clear_width` sets the semicircle diameter. `spring_height` is measured from the floor to the start of the arch. The mouldings, sill and hinge clearance scale with the width. The outer trim must fit below the wall top and between the side edges.
- Use `opening.build(prop, leaf_name=...)` for a standalone wall. To continue a larger wall, `front, back = opening.reveal(s)` builds just the mouldings and the tunnel between them. Use the returned loops on opposite sides of the wall. Leave the area inside both loops clear.
- The wall uses `plaster`, `sandstone`, `limestone` and `shade`. The leaf uses `timber`, `enamel`, `brass` and `boards`. The panel swatch uses `opening.panel_span` so the wood grain and strap positions follow changes in size.
- Check one through-opening and a separate pivot only when motion is requested. `--opening LEAF AXIS DEPTH` samples the central 20%, 50% and 80% lines of the closed leaf's local bounds against the fixed body. Depth is measured in Blender units in **each** direction. Extend it through the wall and stop before other structures. `--swing PART AXIS DEGREES` tests surface contact at intervals of one degree or less, including both endpoints. Use a nonzero signed angle up to 360°. Neither check proves player clearance, continuous collision freedom or separation from other moving parts.

### roof_courses

- The eave runs along X. The underside climbs from `(Y=0, Z=−run)` to `(Y=rise, Z=0)`. Keep `lip` below the roof thickness and below the rise of one course. The top of each row has a single face. Use one or more tile swatch names, a fascia material and a soffit material.
- Set `open_back=True` to obtain a four-index boundary. Continue it into the ridge or wall. For a standalone closed slope with R rows the cost is `6R + 2` vertices and `12R` triangles. In the example, increasing `columns` only changes the staggered relief.
- Check the step from the side, the underside from below and the staggering from above. Model individual broken edges or visible gaps where the reference shows them. A thick curved tile that changes the silhouette needs a different section.

### panel_profile

Each step is `(inset, depth, material)` relative to the original rectangle. Depth is signed along the supplied normal. Leave clearance to the opposite skin. Insets must never decrease. Keep them below half the shorter side. Long rectangular strips often pack better with cuts at all four corners.

```python
from geometry import FRONT
from patterns import panel_profile

# rim contains four existing indices in perimeter order, viewed from −Z.
pane = panel_profile(s, rim, FRONT, [
    (0, .018, "trim"), (.012, .026, "trim"),
    (.038, .026, "trim"), (.038, -.045, "seal")], cuts=(0, 1, 2, 3))
s.face(pane, "pane")
```

Each step adds four vertices and four quads. Check a section through the recess. The [fixed sash](../assets/sash.py) uses opaque panes. If the user needs a view through the window, continue the inner loop to the interior wall and plan the glazing separately.

For a shallow raised rib, use `cuts=(0,1,2,3), seam_end=False` and close the returned loop with `s.face`. Each side unfolds from the top face, so the bevels and crest share one island. See the [cast ribs](../assets/boxer_hardware.py). The default `seam_end=True` separates the end loop for a deeper recess or a separate panel.

### wound_lead

Measure the radius to the centre of the cable. Use decreasing, unwrapped angles in radians, increasing depth and a multiple of four stations per revolution. The existing ring at `start` is omitted. The final sample follows the release tangent. Sweep the same open ring through every sample, using the seam flag for cross cuts. Match the drum's subdivision angles and leave space for the cable radius on both flanges. Inspect side gaps, the inlet elbow and the loose end. Preserve the turns in geometry whenever their depth or occlusion is visible.

### transition_2to1 and fin_stack

For a detailed example, open **Loop transition → BoxerSix** in the offline gallery or append `#boxer-six` to its file URL. In the [racing engine](../assets/boxer_six.py), four case corners expand to eight flange edges, then to sixteen barrel edges. Eight fins follow those same sixteen rails into the head. The [intake](../assets/boxer_induction.py) leaves seats for each injector and the wiring clip. The [ignition leads](../assets/boxer_rockers.py) connect the boots to both sides of the clip and continue to the coil pack. Select linked geometry on any of those surfaces to check continuity through the engine.

The [flat-six recipe](../assets/flat_six.py) uses both patterns together. Place the two loops in the same plane and follow the same winding. Centre the pair `dense[2*i]` and `dense[2*i+1]` along the coarse edge that starts at `coarse[i]`. The transition adds N triangles and N quads without creating any vertices. If a corner folds, rotate the starting index of the inner ring before continuing.

For fins, pass core **indices** and corresponding outer **positions** on the same plane. The axis is perpendicular to that plane. `lead` is the gap before the first fin. `pitch` measures successive starts and must exceed `thickness`. A stack of F fins on an N-sided core adds `4NF` vertices and quads. Extend the returned ring along the axis before closing the end. Inspect a cut through the root, shoulder, rim and return. Linked selection must continue from a fin into the casting.

Four-sided cores split at all four corners by default. Other cores use a single longitudinal seam at index 0. Choose specific rails with `cuts=(...)`. Compare the UV diagram, texel density and exported vertex count when changing cuts. The [access cover](../assets/access_cover.py) combines a rectangular profile with five fins. In Blender 4.5 at 1024 px, the extra seams reduced distortion and increased the number of GLB vertices.

| Longitudinal seams | Source vertices | Triangles | UV area | GLB vertices |
|---|---|---|---|---|
| `cuts=(0,)` | 124 | 244 | 37.5% | 428 |
| `cuts=(0,1,2,3)` | 124 | 244 | 79.1% | 488 |

## Adding a pattern

Keep a one-off construction local until it works on a second set of dimensions. Promote a reusable feature with a named function, an example, explicit motion and boundary rules, one changed-size test and one rejected input. Add it to `EXAMPLES` in `scripts/patterns.py`. Compare a clay view and wireframe with the source at the same framing. Test the seams and relevant clearances in Blender before calling it verified. Keep user models, project paths and private reference images out of the library.
