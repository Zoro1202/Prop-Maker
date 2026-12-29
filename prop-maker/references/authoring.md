# Modeling and placement

## Confirm which parts move

If a prop has plausible moving parts and the user has left their use open, **ask the user and wait for an answer before modeling**. Parts that move on a real machine may be fixed on a game prop. If the user has already specified the motion, use that decision.

> Should the engine be static, have a pulley you can rotate separately, or include an animation of the pulley spinning? Which other parts, if any, need to move?

For a static engine, connect the pulley to the body. If the user only wants a pivot, separate just the requested part. For animation, confirm the motion and file format. The standard recipe records pivots and axes as joint metadata. Create and verify any animation separately.

## Match the reference and choose a pattern

Match the angle and scale of a clay view to the reference photo. Compare the width and height in front view, breaks in the outline, negative space and the order in which parts obscure one another. Mark unseen depths and rear surfaces as estimates. Without a reference photo, skip the proportional comparison.

Find a pattern in the [pattern library](patterns.md) that matches the boundary and intended motion. Import it in the recipe with a statement such as `from patterns import panel_profile`. Check the silhouette and cross-section of one feature before repeating it. When combining patterns on a single body, use the same `Surface` and pass the vertex indices returned by each pattern to the next. Once all boundaries are closed, call `s.finish(p)` once.

| Feature | When to use the pattern and what to check |
|---|---|
| [Arched passage](../assets/portal.py) | `ArchedOpening` connects the front and back of the wall through the inner faces of the opening. Set `leaf_name=None` for a passage without a door. For a moving leaf, check the hinge position and swing direction. |
| [Roof](../assets/canopy.py) | `roof_courses` creates the steps visible from the side. Stagger the shallow joints between tiles in the normal map. Model the outlines of broken corners and open gaps separately. |
| [Window frame](../assets/sash.py) and [drawer](../assets/printshop_chest.py) | `panel_profile` takes an open rectangular boundary and extends the profile inward or outward from the original plane. Put UV seams at all four corners of a large frame. The window example uses opaque panes for an exterior wall. |
| [Cable reel](../assets/printshop_reel.py) | The last section of `wound_lead` follows the tangent to the drum. Check the gaps between turns from the side. |
| [Cylinder](../assets/flat_six.py) | Use `transition_2to1` to change the vertex count on a flat face and `fin_stack` to connect the roots and tips of the fins. Extend the open ring returned by `fin_stack` into the next section before capping the end. |

By default, rectangular cooling fins have UV seams at all four corners. Other profiles have one seam along rail 0. Set the rails explicitly with an argument such as `cuts=(0,)`. On a rectangular cover with five fins, increasing the seam count from one to four raised UV coverage on a 1024 px atlas from 37.5% to 79.1%. The source mesh kept its 124 vertices, while the GLB vertex count rose from 428 to 488. For different proportions, inspect both the UV layout and distortion on the model.

## Plan motion and cross-sections

Before placing the first vertex, record **which parts move, which faces to leave open, how to connect the openings and where each loop ends** in your work notes or recipe. Group parts by how they need to move in the game. This plan comes from the [air-cooled flat-six example](../assets/flat_six.py). Its dimensions are illustrative.

| Section | Motion | Cross-sections and connections |
|---|---|---|
| Crankcase | Fixed | Join eight-sided sections along Z. Leave three faces open on each side for the cylinders. |
| Cylinders and cooling fins | Move with the body | Expand the four corners of each rectangular opening to eight vertices. Keep the triangles on the flat flange, then carry the same vertex order through the quad strips. |
| Intakes and heads | Move with the body | Leave one face open on top of the head and extend the intake walls upward. Turn over the lip and back down the inner wall. Reverse the direction of the sweep on the opposite bank. |
| Pulley | Fixed | Share the 16 vertices at the end of the bearing with the shaft. Add sections only where the belt groove changes in height or depth, then cap the centre of the hub. |

A cut along the cylinder axis shows the fin profile below. Each of the four corners of a fin corresponds to one cross-section. Use geometry for the fins because the side view reveals how far they project and how deep the gaps are.

```text
             6 mm         15 mm
           ┌──────┐               ┌──────┐
           │      │               │      │
  ─────────┘      └───────────────┘      └─────→ axis
    root      tip     root of next fin
```

After building the first fin, trace the edges on both sides of its root in wireframe. Reconnect that section if a face still spans the base or an outer edge runs over the same line twice. Repeat the verified sequence of sections and mark just one longitudinal UV seam along the underside. Use the normal map for shallow grooves and screws on the cover.

In this example, selecting linked geometry from one fin should select the cylinders on both banks, the case and the pulley. Joining objects leaves breaks in linked selection wherever the surfaces lack shared vertex indices. Arrange physically independent objects as placements. For an exploded view, separate the parts along the boundaries the user specified.

## Dimensions and pivots

The dimensions below apply only to the [print studio example](../assets/printshop.py). Model space uses metres, with +X to the right, +Y up and −Z forward. For floor-standing props, put the lowest point at Y = 0. For wall mounts, set the back to Z = 0 and the bottom to Y = 0. For ceiling mounts, put the highest point at Y = 0.

| Cart measurement | Value |
|---|---|
| Wheel axle direction | X axis |
| Wheel centres | X = ±0.466, Y = 0.183, Z = ±0.435 |
| Wheel diameter and wheelbase | 0.366 m and 0.870 m |
| Handle midpoint | X = 0, Y = 0.863, Z = −1.194 |
| Overall dimensions | 1.088 m wide, 0.896 m high, 1.907 m deep |

When changing the wheel diameter, adjust the axle height and mounts together. Depending on the number of segments around the wheel, the lowest vertex may fall short of the full radius. Orient the section so a vertex lies at the ground contact point. Add simple dimension assertions to the recipe to catch errors during revisions. Define the two handle endpoints symmetrically by changing only the sign of their offset from the centreline.

## 3D silhouettes and edge loops

Use a neutral gray material and turn off normal maps and surface patterns. Check the outline from the front, then orbit to an oblique view and a side view to inspect previously hidden features. On the [cable reel](../assets/printshop_reel.py), the front view shows a gap between the hanging cable and the cover. The side view reveals three runs of cable over the drum and the channels between them.

1. **Choose the cross-section and sweep direction.** Keep the eight vertices of each cable section in the same order from the winding to the connector. Use 20 sections per turn so adjacent turns bend at matching angles. Reuse the last ring as the cable leaves the drum along the tangent, then bring the loose end closer to vertical as it hangs down.
2. **Decide where loops begin and end.** In this example, omitting three adjacent quads on the drum leaves an eight-edge boundary. Bridge that boundary to the first cable section with quads. Redirecting edge flow on a curved surface can pinch the shading. Keep poles, where several edges converge, on flat surfaces such as the mounting plate.
3. **Limit subdivisions.** Carrying all 20 drum segments onto the straight sides of the mounting plate would add 12 redundant vertices along the straight edges of each bevelled perimeter loop. Terminate the extra edges from the circular boundary on the front face of the plate to keep just the eight corner vertices around the perimeter.
4. **Check apparent overlaps in 3D.** Remove coincident faces and duplicate edges. Share indices along adjoining boundaries. Keep separate sections for two runs of cable that appear as a single line from one angle if the side view reveals a gap. After dissolving a candidate loop, compare the outline, gaps, shading, UVs and connections at the original angle and scale.

### Transitions from curved to flat surfaces

On a car, the wheel arch lip, fender bulge and shoulder line follow different curves. Sweeping the same section from the front of the body to the rear can carry subdivisions from around the wheels all the way across the hood and trunk.

1. Run concentric loops along the inner wall and outer lip of the wheel arch. Lay out the edges along the shoulder line and below the windows in side view first.
2. Trace each edge leaving the arch. If it reaches the hood, check whether it supports curvature, a highlight, a panel gap or a connection there. Reduce the edge count on broad, gently curved surfaces once the extra detail is no longer needed. Avoid converging several edges at a single point in areas of high curvature.
3. From the side and at an angle, check where the door gap meets the window frame. Inspect the clearance between the fender and the door from both views. Align panel steps with their boundaries and put shallow surface lines in the normal map. Follow the agreed motion plan.
4. Dissolve the candidate loops on a copy. Light both versions with a long strip light at the same angle. Choose the simpler mesh if it preserves the outline, reflection lines and gaps. A run of narrow quads can still serve a purpose. Check what the edges support before removing them.

## When to use geometry or a normal map

Judge each feature from the closest gameplay camera position and from the side. For repeated props, also consider how many copies will be visible at once and how much their materials cost to render.

| What you see | How to build it | Examples |
|---|---|---|
| A change in silhouette, negative space, contact height or a major shadow | Use vertices and faces to create depth. | Lip of a cover, gap under a handle, wheel contact with the ground |
| A change in overlap or occlusion with the viewing angle that reveals how the prop works | Model the visible sections and the path connecting them. | Windings on a cable reel, a bend in a hose, coiled rope |
| A continuous outline with a change in material or radius | Share section vertices and edges and assign a tile to each region. | Rubber grip and end band, rim and tire |
| A change in height visible mainly under grazing light | Set the height and width on a [dedicated normal map tile](materials.md). | Shallow groove, engraving, stamped band, flush screw |
| A change in surface color or reflectivity alone | Adjust base color, metallic and roughness. | Printing, paint boundaries, wear from handling |
| A part that moves independently | Keep its boundary separate and place its origin on the actual axis of motion. | Wheel, rotary handle, hinged door |

For a perspective camera, estimate the projected size with `size in pixels ≈ feature span × viewport height in pixels / (2 × camera-space depth × tan(vertical field of view / 2))`. At a viewport height of 1080 pixels, a vertical field of view of 60° and a depth of 3 m, a 2 mm span parallel to the screen projects to about 0.62 pixels. At the same distance, a width of 20 mm projects to about 6.2 pixels, so a broad, shallow engraving can still read well in a normal map. Check zoom, shadows, protrusion in side view and actual texture resolution before deciding.

## Connect cross-sections

Build a static prop as **one connected, closed surface**. If a single object contains several disconnected shells, linked selection in Edit Mode stops at the edge of each shell. Reuse existing vertex indices wherever surfaces meet. To create an actual opening, continue the surface around the inside of the handle or along the inner wall of the through-hole.

1. Choose an axis of revolution or a centreline and arrange sections along the outer profile. Remove overlapping caps and hidden internal faces between sections.
2. Bridge sections with matching vertex counts and ordering. Add sections only where the radius changes. If the material changes between two sections, switch tiles at the boundary.
3. Leave out the face where a handle or cable emerges. Open that span with `bridge(..., skip=(i,))` and reuse its boundary vertices. The [drawer chest](../assets/printshop_chest.py) connects the two ends of a handle to two openings in the side panel.
4. Place seams on backs, inner surfaces and breaks in the profile. Use `s.seam(indices, closed=True)` to cut around the lid and `s.bridge(a,b,mat,cut=0)` to mark a longitudinal seam along the back of a tube. The `cut` value indexes a matching pair of vertices on the two rings. Keep the surface connected and avoid duplicating vertices at the same position.
5. Set `join_uv=True` to keep the source pattern continuous on a revolved profile or tube. The V coordinate follows the cumulative length of each run of the same material. For `loft`, also set `continuous=True` and use a single material per section. `Kit(..., unwrap=True)` handles the final UV layout.

The handle below changes in both outside diameter and material. Carry the same rails through all four sections and cap only the two ends. Here `p` is a prop created with `kit.prop(...)`.

```python
from geometry import Y

p.pipe([(-.18,.04,0), (-.15,.04,0), (.15,.04,0), (.18,.04,0)],
       [.025,.04,.04,.025], ["steel","steel","rubber","steel"],
       n=12, up=Y, join_uv=True)
```

The first material in the list applies to the start cap. Each subsequent value applies to the band leading into that section. The last value also applies to the end cap. The `up` vector sets the orientation of each section. If it could become parallel to the path tangent, omit it so each section follows the orientation of the previous one.

## Write a new recipe

The export script makes the `geometry` and `surface` modules available and calls `build()`. This example connects the base, column and wooden top of a display stand into a single surface.

```python
from geometry import Kit, place
from surface import Surface


def build():
    kit = Kit("exhibition", "Display furniture", unwrap=True)
    kit.palette("Furniture", {
        "wood": {"kind": "wood", "color": "#A5683E"},
        "steel": {"kind": "metal", "color": "#405461", "rough": 0.48},
    })
    p = kit.prop("LowStand", "Low display stand", "Furniture", "Furniture")
    s = Surface()
    def section(y, x, z):
        return s.loop([(-x,y,-z), (x,y,-z), (x,y,z), (-x,y,z)])

    rings = [section(*dims) for dims in [
        (0,.32,.22), (.04,.32,.22), (.04,.09,.08),
        (.44,.09,.08), (.44,.60,.27), (.50,.60,.27)]]
    s.face(rings[0], "steel")
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        s.bridge(a, b, "wood" if i>=3 else "steel")
    for corner in (0,2):
        s.seam([ring[corner] for ring in rings])
    s.face(rings[-1], "wood")
    for ring in rings:
        s.seam(ring, closed=True)
    s.finish(p)
    kit.cluster("Pair", "Pair of display stands", [
        place("LowStand", (-.7, 0, 0)),
        place("LowStand", (.72, 0, -.16), yaw=12),
    ])
    return kit
```

- In `Kit(slug, title, unwrap=True)`, start the slug with a lowercase ASCII letter and use only lowercase ASCII letters, digits and hyphens. Palette, prop and layout IDs must begin with an ASCII letter and may contain ASCII letters, digits and underscores. Use display names and group names for localized text. If you omit `unwrap`, the exporter unwraps UVs along the seams. Set `unwrap=False` explicitly for intentional tile reuse.
- `s.loop(points)` returns a list of vertex indices. `s.face(indices,mat)` creates one face. `s.bridge(a,b,mat)` creates quads between two sections with matching vertex counts. `s.finish(p)` adds one shell to an empty part. In the finished mesh, exactly two faces must share each edge.
- In `kit.prop(key, label, family, group="Props", mount="ground", view=(.72,.46,-1))`, `family` is the palette ID and `view` points from the subject toward the camera. For ceiling mounts, use `mount="ceiling"` and a view vector with a negative Y component. For wall mounts, use `mount="wall"`.
- Give each independently moving part a pivot and a joint, as in `wheel = p.part("WheelFL", (x,y,z), joint=("rotate", X))`. Use `("slide", axis)` for linear motion and `"ball"` for a ball joint. Specify the axis in model space and the vertices relative to the pivot. `p.part("WheelRR", (x,y,z), like=wheel)` shares the original wheel mesh and inherits its joint. Use joint metadata to inspect the motion plan. Create any animation separately.
- `kit.cluster(key, label, items, view=(.55,.55,-1), mount="ground")` combines model IDs into a layout. In `place(key, position=(0,0,0), yaw=0, scale=1)`, yaw is in degrees about Y and scale must be positive and uniform. A yaw of 90° turns local +Z toward +X.

## Geometry API

The same methods are available on `p` and on the part returned by `p.part()`. Material arguments use keys from the palette.

| Method | Usage |
|---|---|
| `box(p, size, mat, b=0, rot=(0,0,0), face_mats=None)` | Supply the centre `p`, full dimensions `size` and bevel amount `b`. Rotations are in degrees, applied in X, Y, Z order. `face_mats={"-Z":"plate"}` assigns a dedicated tile to the local front face only. |
| `beam(a, b, w, d, mat, cut=0)` | Connect two points with a rectangular beam of width `w` and depth `d`. |
| `rod(a, b, r, mat, n=12, r2=None)` | The start radius is `r`. The end radius defaults to the same value. Set `r2` to change it. |
| `lathe(base, axis, profile, n=16, join_uv=False, caps=(None,None))` | Supply the profile to revolve as an ordered sequence of `(axial position, radius, material)` entries. `caps=(None,"cover")` applies the cover tile to the end cap only. |
| `ring(p, axis, r, t, mat, n=16, k=6)` | Create a closed ring with centre `p`, centreline radius `r` and cross-section radius `t`. |
| `pipe(points, r, mat, n=8, up=None, join_uv=False)` | For each of `r` and `mat`, supply one value or one per path point. Avoid duplicate points and abrupt reversals in place. |
| `loft(rings, mat, continuous=False, smooth=False, loop=False, join_uv=False, caps=(None,None))` | Connect rings of equal vertex count. For a through-hole, define both outer and inner walls and join the last ring to the first. Omit caps when `loop=True`. |
| `mesh(verts, faces, mat)` | Create a closed custom mesh. Supply each face as a list of vertex indices. Use one material key for the mesh or one per face. |

Map printed artwork and labels onto existing faces using their UVs and materials. A floating face created with `patch` has an open boundary and fails validation before export.

## Check mesh quality

- Both the `--validate-only` output and the `topology` section of `Manifest.json` report closed shells (`shells`), open artwork faces (`patches`), triangles and source vertices for each part. A shell is a closed set of faces connected by shared edges. Matching coordinates alone leave shells separate if the vertex indices differ. `sharedWith` identifies the source part for a shared mesh.
- Sum all parts to compare the cost of displaying the assembled prop. Exclude rows with `sharedWith` when comparing storage for unique meshes. Inspect the exported file or imported mesh separately for vertices split by the game engine.
- Where a color boundary coincides with a change in profile, carry a single sequence of sections through both. Match subdivisions around holes, rims and grooves to the visible curvature. Simplify small screws and rough surfaces according to camera distance and the number of instances.
- Both UV modes check joint declarations for every part except the body, the number of closed shells, open boundaries, duplicate vertices, surfaces that meet at only one point and T-junctions. If two edges share a collinear segment after applying the pivots, the checker reports the part names and vertex indices. Edges that overlap only in projection are fine if they are separated in 3D. For older recipes that omit motion data from `p.part`, add `joint` only to independently moving parts and connect the fixed surfaces.
- The Blender build also checks for intersections between triangles in the same mesh that share no vertices. Checking the assembled pose alone cannot establish clearance throughout a rotation. Check the minimum and maximum angles and intermediate positions.
- For organic forms such as plants and rocks, start with the overall silhouette. Vary the number and orientation of sections and the degree of asymmetry. When repeating props, vary rotation and positive scale. Check ground contact and whether large objects block sightlines.
- The exporter converts vertex coordinates and face winding together. To preserve FBX tangents, it triangulates only faces with five or more sides, including large end caps. FBX files retain each model's origin. The combined Blender file preserves origins through collection instance offsets.
- Inspect island placement and padding in `UV/`. Compare the seams on the source mesh with `seamEdges` and the number of unwrapped islands in `uvIslands`. For flipped or overlapping UVs, adjust the seams or cross-sections in the affected area.

## Check files modeled directly in Blender

Keep the original file intact and run the [checker](../scripts/check_blend.py). Supply the **object names** from the motion plan to `--body` and `--moving`. These examples check an engine with a fixed pulley, a cart with four independently rotating wheels and an arched passage with an outward-swinging door.

```sh
blender --background --disable-autoexec "flat-six.blend" --python-exit-code 1 --python "prop-maker/scripts/check_blend.py" -- --collection FlatSix --body FlatSix
blender --background --disable-autoexec "printshop.blend" --python-exit-code 1 --python "prop-maker/scripts/check_blend.py" -- --collection TypeCart --body TypeCart_Body --moving TypeCart_WheelFL TypeCart_WheelFR TypeCart_WheelRL TypeCart_WheelRR
blender --background --disable-autoexec "portal.blend" --python-exit-code 1 --python "prop-maker/scripts/check_blend.py" -- --body Portal_Body --moving Portal_Leaf --opening Portal_Leaf Y .5 --swing Portal_Leaf Z -90
```

Omit `--collection` if the scene contains only one prop. Omit `--moving` for a static prop. For multiple moving parts, separate their names with spaces. The checker evaluates the current pose with modifiers applied. If the scene contains more meshes than planned, verify that each extra part moves independently before adding its name to the list.

`--opening` samples the closed leaf's local bounding box at 20%, 50% and 80% of both width and height. In the example, the nine rays extend 0.5 Blender units in each direction along local Y. Choose a distance that passes through the wall without reaching another wall. `--swing` rotates the part around its pivot on the specified local axis in steps of at most 1° and checks for surface contact with the fixed body. In Blender, the outward swing in this example is −90° about Z. Neither check saves the file. Check clearance for the player collider and other moving parts separately.

## Output files

`Models` contains FBX files that retain model origins and separate parts. The files in `Blender` and `GLB` show the props side by side. If the recipe defines layouts, the exporter also creates a combined `Layouts` file in each directory. The `.blend` file embeds the BaseColor, Normal and ORM images. `Textures` holds the original textures for use with the FBX files and in the game engine.

In `Manifest.json`, `vertices` records each part's source vertex count. After export, each part also has a `glbVertices` count read from the GLB `POSITION` data. UV seams and normal boundaries can split vertices. The source vertex total at the top of the catalog includes every part. When calculating storage, count a mesh shared by parts marked with `sharedWith` only once.
