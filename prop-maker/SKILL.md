---
name: prop-maker
license: MIT
description: Create and optimize 3D game props and modular sets. Use for Blender modeling, hard-surface topology, connected meshes, joints, overlap checks, OBJ drafts, PBR atlases, weathering, FBX or GLB export and Unity URP prefabs. 게임 프랍 제작, 엣지 흐름 설계와 메시 최적화. ゲーム小物の3Dモデリング。游戏道具建模。Modelado de objetos 3D para videojuegos.
---

# Prop-Maker

Produce editable props for the requested setting. Respond in the user's language. Resolve the bundled files relative to the directory containing this `SKILL.md`. Keep user recipes and output in the working directory so the installed skill can remain read-only.

## Confirm motion with the user first

If a prop has plausible moving parts and the request leaves their use open, **ask one short question in the user's language and wait for their answer before modeling or deciding mesh boundaries**. Name the relevant parts. Offer a static version, separate pivots for specified motion, and animation if relevant. A real machine's behavior or a bundled example does not establish what the user wants.

For “Make a flat-six engine,” ask “Should the engine be static, have a pulley you can rotate separately, or include animated motion? Which other parts, if any, need to move?” Stop there until the user answers. If the session cannot ask, leave the motion decision open and report it.

Use an existing answer in the brief or conversation. Skip the question for an explicitly static prop, a clear motion request or an object with no plausible moving parts. If only part of the motion is specified, ask only about unresolved choices that change the build. A request for a usable pivot alone does not call for animation.

## Plan the mesh before creating geometry

Record the agreed motion and a short plan in the recipe or work notes **before the first primitive**, including when working directly in Blender.

1. **Motion.** Start with one connected, closed body. List each confirmed motion, its pivot, axis and clearance. Allow one additional connected mesh per moving group. Everything that travels together belongs to that group. A static prop has one mesh unless the user needs separate pieces. Keep genuinely independent props as placements.
2. **Edge flow.** Trace the main section through every branch. Mark the opening, vertex count, turning points, loop termination and UV cuts. Resolve count changes on flat faces. Use the same vertex indices along shared boundaries. A UV seam, material boundary or repeated detail does not require another object.
3. **Repetition.** Build and inspect one attachment in wireframe before repeating it. For fins, ribs and treads, extend the parent surface through the root, outer edge and return. Repeat that profile with an open end. Remove buried caps. Joining boxes, parenting or instancing leaves their surfaces disconnected. Never hide a split with an internal bridge or indiscriminate welding.

**Keep detail local.** Trace one edge from each dense feature into the adjacent surface. For a wheel opening, run the supporting loops around the arch. Reduce their count on the flatter part of the fender before reaching the hood or trunk. Preserve the shoulder line and panel gaps. A full-body sweep can carry dozens of unnecessary cuts across a gently curved panel. Inspect a wireframe alongside a smooth, untextured view under grazing light. A manifold check alone cannot judge the flow.

For example, [the static flat-six](assets/flat_six.py) turns each four-edge case opening into eight vertices on a flat flange. The same eight rails run through six cooling fins and into the head. All six cylinders share the casting. Sixteen edges connect the bearing to the fixed pulley. The [cart](assets/printshop.py) has four independently rotating wheels.

## Choose an execution path

- Check which tools the **current session** can run. A remote session may have a different filesystem and different software from the user's computer.
- With Blender 4.5, deliver the full package. Blender includes Python and NumPy. Use the executable's full path if needed.
- With Python 3.10+ alone, validate the design and export an editable OBJ draft with base colors. Include the recipe and the full Blender command when the user needs the final package. Explain what remains to be baked or verified.
- If the session can only produce text or files, provide the recipe, dimensions, and exact run commands. Clearly mark unexecuted steps. No specific model provider, API key or MCP server is required.

## Design

- Check existing units, axes, material pipeline, camera distance and export conventions. Follow the user's preferred tools and formats.
- For dimension-sensitive parts, start with a drawing or table. Record the envelope, contact or mounting plane, axle centers, grip height, symmetry and clearances. Mark estimated dimensions and account for perspective in reference images.
- **Check the 3D silhouette.** Inspect the untextured object from the front, an oblique angle and the side. Look at outlines, negative space, occlusion, contact shadows and the features that identify the object. Keep real geometry for visible windings, a loose lead and other features whose depth or path matters. See [modeling and placement](references/authoring.md).
- Place quad loops where curvature or connectivity changes. Dissolve redundant loops when multiple views confirm the silhouette, openings, shading and UVs survive.
- Use [normal detail](references/materials.md) for shallow grooves, engraving and flush screws. Specify the physical span of the mapped surface. Set relief height to zero for painted markings. Keep protrusions that affect the silhouette.
- For a set, organize large structures, functional props and small details by use. Distinguish unique models from color variants and arrangements. Check walkways, mounting planes and module endpoints in a sample layout.

## Build

1. Read [the modeling guide](references/authoring.md) and write a new recipe with `build()` returning `Kit(..., unwrap=True)`. Reserve `p.part("Pulley", pivot, joint=("rotate", Z))` for planned motion. Use `("slide", axis)` for translation or `"ball"` for a ball joint. Repeated moving parts can share data with `like=source`. Extend open boundaries with `Surface` as in the [cable reel](assets/printshop_reel.py). Use `lathe` or `pipe` for a complete simple profile. Leave the bundled examples intact.
2. Mark seams on backs, undersides, inner edges, steps and caps. Open cylindrical strips along their length. Follow the [materials guide](references/materials.md) for procedural or external PBR inputs. Unwrap without overlaps and bake to one shared UV0 atlas.
3. Substitute the actual paths below. Review external recipes before running them because they execute Python. Choose a new output folder for every export. Omit `--recipe` to use the print studio example.

```sh
python "<skill>/scripts/make.py" --recipe "<recipe>.py" --validate-only
python "<skill>/scripts/make.py" --recipe "<recipe>.py" --draft-obj --out "<new-draft>"
blender --background --factory-startup -t 4 --python-exit-code 1 --python "<skill>/scripts/make.py" -- --recipe "<recipe>.py" --out "<new-output>" --size 4096
```

Run validation before export. Fix the source if a check fails. Legacy tile mode skips the topology checks. The OBJ draft retains faces, meter-scale positions and basic MTL colors. Keep pairs together. It omits pivot metadata, UVs, PBR textures and layouts. The full Blender build checks each mesh for self-intersections and the atlas for overlapping or flipped UVs. Add `--skip-render` to skip only the preview renders.

4. For Unity prefabs, follow [URP import](references/unity.md) and respect existing importer rules. Change gameplay logic, colliders and scene placements only within the requested scope.

## Verify and deliver

- Compare actual object names and linked shells with the motion plan. Pick one fin in Blender Edit Mode and select linked geometry with no delimiters. The entire casting should select. Inspect the section for buried faces, duplicate edges and T-junctions. Check joint clearance through the intended travel.
- For native Blender work, use [the read-only checker](scripts/check_blend.py) on one prop. Supply only the planned moving names. Omit `--moving` for a static prop and `--collection` for a single-prop scene.

```sh
blender --background --disable-autoexec "<model>.blend" --python-exit-code 1 --python "<skill>/scripts/check_blend.py" -- --collection "FlatSix" --body "FlatSix"
```

- Report planned and actual meshes, shells per mesh and any unverified motion. Both paths test 3D edge overlap in the assembled pose. Joint metadata describes pivots and axes. If the user asks for animation, create and verify it separately in the requested format. The bundled exporter produces static geometry.
- Inspect the actual output. Use `index.html` for full builds. Check pivots, contact, clearance, shading and the intended orientation of wall and ceiling mounts.
- Check linked selection in Blender and inspect `UV/` for distortion, excess splits, padding and scale. Check normal direction across seams and color bleed. Keep authored seams in the editable source.
- For optimization, compare clay views and wireframes at matching angles and scale. Check cable spacing, intersections and tangential release. Report triangles, source vertices and exported vertex counts separately. Explain how instances are counted.
- When Unity verification is needed, check the FBX reference, materials, normals, scale and pivots. Retest only affected results.
- Provide actual paths to the recipe and available models, maps, layouts and catalog. State assumptions and verification gaps. Keep private project names and personal paths out of public examples.
