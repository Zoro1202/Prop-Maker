---
name: prop-maker
license: MIT
description: Create and optimize 3D game props and modular sets. Use for Blender modeling, hard-surface edge loops, connected meshes, OBJ drafts, PBR atlases, weathering, FBX or GLB export and Unity URP prefabs. 게임 프랍 제작과 메시 최적화. ゲーム小物の3Dモデリング。游戏道具建模。Modelado de objetos 3D para videojuegos.
---

# Prop-Maker

Produce editable props for the requested setting. Respond in the user's language. Resolve the bundled files relative to the directory containing this `SKILL.md`. Keep user recipes and output in the working directory so the installed skill can remain read-only.

## Choose an execution path

- Check which tools the **current session** can run. A remote session may have a different filesystem and different software from the user's computer.
- With Blender 4.5, deliver the full package. Blender includes Python and NumPy. Use the executable's full path if needed.
- With Python 3.10+ alone, validate the design and export an editable OBJ draft with base colors. Include the recipe and the full Blender command when the user needs the final package. Explain what remains to be baked or verified.
- If the session can only produce text or files, provide the recipe, dimensions, and exact run commands. Clearly mark unexecuted steps. No specific model provider, API key or MCP server is required.

## Design

- Check existing units, axes, material pipeline, camera distance and export conventions. Follow the user's preferred tools and formats.
- For dimension-sensitive parts, start with a drawing or table. Record the envelope, contact or mounting plane, axle centers, grip height, symmetry and clearances. Mark estimated dimensions and account for perspective in reference images.
- **Check the 3D silhouette.** Inspect the untextured object from the front, an oblique angle and the side. Look at outlines, negative space, occlusion, contact shadows and the features that identify the object. Keep real geometry for visible windings, a loose lead and other features whose depth or path matters. See [modeling and placement](references/authoring.md).
- **Plan edge loops before adding detail.** Place sections where curvature changes. Follow the form with quads and terminate extra loops on flat areas. Remove duplicate positions and overlapping edges where surfaces join. Check that removing a loop preserves shape, shading and connections from multiple views.
- Default to **one connected, closed shell per rigid part**. For a handle, leg or cable, open a boundary and reuse its vertex indices. Remove hidden caps and intersecting faces. Use face assignments and UVs for material changes.
- Put moving parts on their real pivots. Share mesh data for repeated components. Preserve genuine gaps and use placements for separate objects. Avoid hidden bridges and indiscriminate distance welding.
- Use [normal detail](references/materials.md) for shallow grooves, engraving and flush screws. Specify the physical span of the mapped surface. Set relief height to zero for painted markings. Keep protrusions that affect the silhouette.
- For a set, organize large structures, functional props and small details by use. Distinguish unique models from color variants and arrangements. Check walkways, mounting planes and module endpoints in a sample layout.

## Build

1. Read [the modeling guide](references/authoring.md) and write a new recipe with `build()` returning `Kit(..., unwrap=True)`. For complex surfaces follow the [cable reel](assets/printshop_reel.py) and extend open boundaries with `Surface`. Use `lathe` or `pipe` for simple profiles. Leave the bundled examples intact.
2. Mark seams on backs, undersides, inner edges, steps and caps. Open cylindrical strips along their length. Follow the [materials guide](references/materials.md) for procedural or external PBR inputs. Unwrap without overlaps and bake to one shared UV0 atlas.
3. Substitute the actual paths below. Review external recipes before running them because they execute Python. Choose a new output folder for every export. Omit `--recipe` to use the print studio example.

```sh
python "<skill>/scripts/make.py" --recipe "<recipe>.py" --validate-only
python "<skill>/scripts/make.py" --recipe "<recipe>.py" --draft-obj --out "<new-draft>"
blender --background --factory-startup -t 4 --python-exit-code 1 --python "<skill>/scripts/make.py" -- --recipe "<recipe>.py" --out "<new-output>" --size 4096
```

Run the commands appropriate to the chosen path. Validation checks dimensions, shell connectivity and relief specifications. The OBJ draft retains faces, meter-scale positions and basic MTL colors. Keep pairs together. It omits pivot metadata, UVs, PBR textures and layouts. The full Blender build checks for intersecting surfaces and overlapping or flipped UVs. Set texture resolution for the use case. Add `--skip-render` to skip only the preview renders.

4. For Unity prefabs, follow [URP import](references/unity.md) and respect existing importer rules. Change gameplay logic, colliders and scene placements only within the requested scope.

## Verify and deliver

- Inspect the actual output. Use `index.html` for full builds. Check pivots, contact, clearance, shading and the intended orientation of wall and ceiling mounts.
- Check linked selection in Blender and inspect `UV/` for distortion, excess splits, padding and scale. Check normal direction across seams and color bleed. Keep authored seams in the editable source.
- For optimization, compare clay views and wireframes at matching angles and scale. Check cable spacing, intersections and tangential release. Report triangles, source vertices and exported vertex counts separately. Explain how instances are counted.
- When Unity verification is needed, check the FBX reference, materials, normals, scale and pivots. Retest only affected results.
- Provide actual paths to the recipe and available models, maps, layouts and catalog. State assumptions and verification gaps. Keep private project names and personal paths out of public examples.
