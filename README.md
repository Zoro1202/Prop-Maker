# Prop-Maker · 3D Asset Creation for AI Agents

[English](README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

[![20-second demo of the boxer engine, cable reel and cart, from studio renders to editable meshes](docs/demo.gif)](https://zoro1202.github.io/Prop-Maker/)

**[Open the 3D gallery](https://zoro1202.github.io/Prop-Maker/)** · **[Download the skill ZIP](https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip)** · [Full source](https://github.com/Zoro1202/Prop-Maker/archive/refs/heads/main.zip) · [Skill instructions](prop-maker/SKILL.md)

Prop-Maker is a portable [Agent Skill](https://agentskills.io/specification) for building editable game props in Blender. It works with Claude Code, Codex and other compatible agents. You can also run the included Python recipes from a terminal.

## Example prompts and results

**Model quality varies.** Smaller or less capable AI models may miss proportions, break edge loops or separate the wrong parts. The images show reviewed, refined recipes. A single prompt may produce a different result. For a complex prop, check the blockout and wireframe before adding detail.

| Example prompt | Blender render |
|---|---|
| Build a static air-cooled flat-six. Connect the fan, belt and pulleys to the body. Give each cylinder eight cooling fins and merge the three exhaust pipes on each side into a collector. | ![Air-cooled boxer six with six intake trumpets, a belt-driven fan and two exhaust collectors](docs/BoxerSix.jpg) |
| Build a print shop cart with one connected body and four wheels. Give each wheel its own pivot, match the handle lengths and keep all four tires on the ground. | ![Cart with four independent wheels](docs/TypeCart.png) |

[**BoxerSix**](prop-maker/assets/boxer_six.py) · One connected mesh · 23,260 source vertices · 46,668 triangles · One 4K PBR atlas

## Install

Choose the row for your agent. Extract the **skill ZIP** into the listed folder so it contains `prop-maker/SKILL.md`. If you downloaded the full source, run the command from the repository root with Python 3.10 or later.

| Agent | Personal skills folder | Install from source |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `python install.py claude` |
| [Codex](https://learn.chatgpt.com/docs/build-skills), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills), [OpenCode](https://opencode.ai/docs/skills/) | `~/.agents/skills/` | `python install.py shared` |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) | `~/.copilot/skills/` | `python install.py copilot` |
| [Cursor](https://cursor.com/docs/context/skills) | `~/.cursor/skills/` | `python install.py cursor` |

You can combine targets with `python install.py claude shared`. To install for one project, append `--project .` from its root and use the full path to `install.py`. The project folders are `.claude/skills/`, `.agents/skills/`, `.github/skills/` and `.cursor/skills/` respectively. The installer preserves existing copies that differ. If your agent already finds `prop-maker` in another location, update that copy to avoid duplicates.

**Claude on the web and Cowork.** Upload the [skill ZIP](https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip) in [Claude’s skills settings](https://claude.ai/customize/skills/yours). The [upload format](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) requires a single skill folder. A remote session needs its own access to Blender to run a full export.

## Ask your agent

Start a new session. Use `/prop-maker` in Claude Code, `$prop-maker` in Codex, or name Prop-Maker in your request. In Gemini CLI, `/skills list` shows the available skills. If your agent supports file access only, point it to [SKILL.md](prop-maker/SKILL.md) and keep the accompanying folders together.

```text
Use Prop-Maker to build a type cart and an ink cabinet for a print studio.
Give the cart one body and four independently rotating wheels.
Match the handle lengths and wheel contact heights.
Share a 4K texture atlas and show the props in a sample layout.
```

Include dimensions, mounting surface, moving parts and typical camera distance. The agent replies in your language. The sample catalog defaults to English. Add `--lang ko` to the Blender export command for Korean.

## Run the example

![Print studio with a type cart, ink cabinet, cable reel and two work lights](docs/PrintCorner.png)

Run these commands from the repository root. In an extracted skill, start from the folder containing `prop-maker/`. Choose a new output directory for each run.

| Environment | Result |
|---|---|
| Python 3.10+ | Validate dimensions and connectivity, or export editable OBJ geometry with basic MTL colors. The draft preserves authored faces and assembled part positions. |
| Blender 4.5 LTS / 5.2 LTS / 5.3 | Unwrap UVs, check intersections, bake PBR maps and export the complete set. Blender includes Python and NumPy. |
| Unity 6 with URP | Optionally turn exported FBX files and materials into linked prefabs. |

```sh
python prop-maker/scripts/make.py --validate-only
python prop-maker/scripts/make.py --draft-obj --out ./shape-draft
```

Keep each OBJ beside its MTL. Drafts omit UVs, baked textures, pivot metadata and layouts. Use the same recipe in Blender for the full package.

```sh
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --out ./example-output --size 4096
```

If Blender is outside `PATH`, use its full executable path. In PowerShell, prefix a quoted executable path with `&`. Open `example-output/index.html` to inspect the results.

| Output | Contents |
|---|---|
| `Blender/` | Editable model set and scene layout |
| `Models/` | Individual FBX files with separate pivots for moving parts |
| `GLB/` | Set and layout with embedded PBR textures |
| `Textures/` | BaseColor, Normal, ORM and Mask |
| `UV/` | Color-coded UV0 diagrams for the shared atlases |
| `Previews/` | Renders of individual models and layouts |
| `Manifest.json` | Dimensions, pivots, shell counts, source and GLB vertices, seams, UV islands and placements |

Each wheel has its own pivot. All four share a single mesh with a continuous profile from the hub through the rim to the tire.

## Air-cooled boxer six

Each bank has three cylinders. Follow the edges from the crankcase flange through eight cooling fins on each barrel and into the head. The ignition leads pass through a guide on the fuel rail. Under each bank, three exhaust pipes meet in a single collector.

| Source edges | Flywheel side |
|---|---|
| ![Original polygon edges around the fan, fixed belt and cylinders](docs/BoxerWire.jpg) | ![Rear view with the fuel lines and flywheel flange](docs/BoxerRear.jpg) |

<details>
<summary>Cylinder detail and matching wireframe</summary>

| Shaded model | Edge flow |
|---|---|
| ![Oil line crossing the fins and timing cover](docs/BoxerDetail.jpg) | ![Matching edges on the oil line and cylinder casting](docs/BoxerLoops.jpg) |

</details>

This exterior prop is static, including the fan and pulleys. In the offline gallery, choose **Loop transition → BoxerSix** to inspect the seams. The commands below build the model and a neutral preview. The images here use studio lighting.

```sh
python prop-maker/scripts/make.py --recipe prop-maker/assets/boxer_six.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/boxer_six.py --out ./boxer-six --size 4096
blender --background --disable-autoexec ./boxer-six/Blender/boxer-six.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --collection BoxerSix --body BoxerSix
```

## Cable reel silhouette and edge flow

![Untextured reel from the front, at an angle and from the side](docs/ReelShape.png)

The three views show the [cable reel](prop-maker/assets/printshop_reel.py) at the same scale. The front view shows where the cable leaves the reel. From the side you can see three passes over the drum and the gaps between them. The cable uses real geometry. Recessed screws and shallow rings use a normal map.

| Previous outlet | Continuous winding | Finished 4K material |
|---|---|---|
| ![Lead protruding from the drum](docs/ReelBefore.png) | ![Quad loops along the cable with UV seams in red](docs/ReelAfter.png) | ![Finished wall-mounted reel](docs/CordReel.png) |
| 662 triangles · 333 source vertices | 1,332 triangles · 668 source vertices | 1 closed shell · 14 UV islands |

The winding advances from the back of the spindle to the front. The hanging lead follows the tangent of the final turn and shares its eight-vertex cross section. The drum and cable use matching angular divisions. Extra edges end on the flat mounting plate, leaving just eight corners around each beveled perimeter.

The catalog compares source and GLB vertex counts per part. UV and normal splits bring the reel from 668 source vertices to 973 exported vertices. Repeated wheels appear in each part row and share one mesh in the GLB.

## Motion and edge flow

If a prop could move and the brief leaves that open, the agent asks which parts should move before modeling. Specify a static prop, separate pivots or animation. The bundled exporter preserves pivots and stores the joint plan in the manifest. Animation requires a separate step.

| Static flat-six engine | Section through one cylinder |
|---|---|
| ![Static flat-six engine](docs/FlatSix.png) | ![Section through one cylinder](docs/FinSection.png) |
| The pulley and 36 cooling fins share one closed shell with the housing. | The orange line follows the cut through six fins. The turquoise edge marks the joint with the case. |

The [flat-six recipe](prop-maker/assets/flat_six.py) expands four edges into eight on a flat flange. The same eight vertex paths continue through each fin. The bearing shares its last 16 vertices with the pulley. The model has 2,600 source vertices and 5,196 triangles.

```sh
python prop-maker/scripts/make.py --recipe prop-maker/assets/flat_six.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/flat_six.py --out ./flat-six --size 4096
```

For a Blender file made outside the recipe system, run the [mesh checker](prop-maker/scripts/check_blend.py) on one prop. List independently moving objects after `--moving` only when the design calls for them. The check covers the current pose.

```sh
blender --background --disable-autoexec ./flat-six/Blender/flat-six.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --collection FlatSix --body FlatSix
```

## Reusable mesh patterns

Use the [pattern library](prop-maker/references/patterns.md) to fit an existing edge flow to new dimensions. It includes arched passages, stepped roofs, rectangular profiles, cable windings, cooling fins and transitions between loop counts. The same rectangular profile forms a recessed window and a projecting drawer pull.

| [ArchedOpening](prop-maker/assets/portal.py) | [panel_profile](prop-maker/assets/sash.py) | [roof_courses](prop-maker/assets/canopy.py) |
| --- | --- | --- |
| ![Passage and hinged leaf](docs/PortalOpen.png) | ![Recessed window](docs/Sash.png) | ![Six slate courses](docs/Canopy.png) |
| 284 vertices · 564 triangles | 92 vertices · 180 triangles | 38 vertices · 72 triangles |

Compare the untextured shape to the reference from the same angle before adding repeated detail. This example checks nine lines through the wall and rotates the leaf outward in one-degree steps. Change the normal, depth, pivot axis and angle to match your own asset.

Open `patterns.html` locally to rotate the source meshes, switch between colors, edges and UV seams, and compare different dimensions. The gallery includes a Python recipe for each variant. Add `--lang ko` to start in Korean.

```sh
python prop-maker/scripts/patterns.py --list
python prop-maker/scripts/patterns.py --show panel_profile
python prop-maker/scripts/patterns.py --gallery ./patterns.html
python prop-maker/scripts/make.py --recipe prop-maker/assets/canopy.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/portal.py --out ./portal --size 2048
blender --background --disable-autoexec ./portal/Blender/portal.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --body Portal_Body --moving Portal_Leaf --opening Portal_Leaf Y .5 --swing Portal_Leaf Z -90
```

## UVs for static props

Every rigid part must form one closed shell in both UV modes. Blender unwraps along seams by default, checks for flipped and overlapping islands and transfers colors and normals to UV0. Set `unwrap=False` for legacy tile reuse. The editable Blender files include BaseColor, Normal and ORM textures.

![UV islands for the shared print studio atlas](docs/Workshop.svg)

The five props share one 4K atlas. The wheel appears once. Open the UV diagram from the catalog to inspect seam counts and island spacing.

```text
Use Prop-Maker to model a wall-mounted reel as one closed shell.
Continue the cable loops into the free end and bake shallow grooves and screws into the normal map.
Show untextured front, oblique and side views, then compare wireframes and vertex counts at the same angle.
```

## Create another prop

Save the display stand example from the [modeling guide](prop-maker/references/authoring.md) as `my_props.py`. Define the palette, mesh, parts and placements in `build()`. The [print studio recipe](prop-maker/assets/printshop.py) shows more complex shapes. Review recipes before running them because `--recipe` executes Python code.

```sh
python prop-maker/scripts/make.py --recipe ./my_props.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe ./my_props.py --out ./my-output --size 2048
```

Supported atlas sizes are 1024, 2048 and 4096. Add `--skip-render` to skip preview renders. See the [materials guide](prop-maker/references/materials.md) for external PBR maps, weathering and relief.

For [Unity URP](prop-maker/references/unity.md), copy the [importer](prop-maker/assets/Editor/PropMakerImporter.cs) into `Assets/Editor`. Choose **Tools → Prop Maker → Import Folder...** and select the folder containing `Manifest.json`. The layout prefabs appear in `Assets/PropMaker/<slug>/Layouts`. Configure gameplay behavior, colliders and placement in your own scene.

## License

[MIT License](LICENSE) · Copyright (c) 2026 Zoro1202
