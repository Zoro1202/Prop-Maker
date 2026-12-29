# Import into Unity URP

Use this workflow in a Unity 6 project with URP. The importer uses the project's existing `Universal Render Pipeline/Lit` shader and leaves packages and render pipeline settings unchanged.

## Import a folder

1. Copy the skill's [PropMakerImporter.cs](../assets/Editor/PropMakerImporter.cs) to `Assets/Editor/` in the target project. If a file with that name already exists, preserve it and check for duplicate importers.
2. Wait for Unity to finish compiling. In Edit Mode, choose **Tools → Prop Maker → Import Folder...**.
3. Select the export folder containing `Manifest.json`, `Models/` and `Textures/`. When the import finishes, Unity selects the output folder in the Project window.
4. Drag `Models/<id>.fbx` into the scene for an individual model or `Layouts/<id>.prefab` for a layout. The importer builds layouts in a preview scene. It leaves open scenes untouched and adds no colliders.

The importer saves the result in `Assets/PropMaker/<slug>/`. If that path is taken, it tries `<slug>-2`, `<slug>-3` and so on until it finds an available path. Existing scenes and prefabs keep their references to the previous models. Replace only the instances that need the new version. When moving the result to another project, copy the output folder along with its `.meta` files.

## Data requirements

- Save `Manifest.json` as UTF-8 and set `format` to `1`. A `slug` starts with a lowercase ASCII letter and may contain lowercase ASCII letters, digits and hyphens. IDs start with an ASCII letter and may contain ASCII letters, digits and underscores. Avoid reserved Windows device names. Within each list, names that differ only in case count as duplicates.
- Each `Models/<id>.fbx` contains one or more rigid meshes. Every renderer must use the source material `M_<family>`. The importer remaps it to `Materials/M_<family>.mat` and checks UV0, normals, tangents and the model's dimensions in metres.
- Use `+Y` up and `-Z` forward. Place the lowest point of a ground prop at Y=0, the highest point of a ceiling prop at Y=0 and the back of a wall prop at Z=0. The importer combines the errors in width, height and depth using their Euclidean norm. Import stops if this size error or the mounting plane offset is 3 mm or more.
- For each placement, `p` gives the position in metres relative to the parent, `yaw` gives the rotation about Y in degrees and `scale` sets a positive uniform scale. Repeated placements receive names such as `<id>_001` and `<id>_002` and share the source FBX meshes and materials.

## Textures and materials

Each atlas requires four square PNGs in `Textures/`, with 8 bits per channel. The width and height must both equal the atlas `size`, a positive power of two. Base color, normal and ORM maps use RGB. The mask uses RGBA.

| File | Unity assignment | Color space and desktop compression |
| --- | --- | --- |
| `<family>_BaseColor.png` | Base Map | sRGB, BC7 |
| `<family>_Normal.png` | Normal Map, OpenGL tangent space, green channel unchanged | Linear, BC5 |
| `<family>_Mask.png` | Shared by Metallic Map and Occlusion Map | Linear, BC7 |
| `<family>_ORM.png` | The importer checks the file format and leaves the file in the export folder | Ambient occlusion, roughness and metallic for other tools |

The mask stores metallic in R, ambient occlusion in G, wear in B and smoothness in A. Smoothness is `1 − roughness`. URP Lit reads R, G and A. A custom shader can use B for wear.

## Automation and troubleshooting

From an Editor script, pass the absolute path of the export folder to `PropMaker.Editor.PropMakerImporter.Import(folder)`. On success, it returns the Unity asset path of the new output folder.

If an import fails, check the Console for the file name and cause. For model errors, start with the FBX material name, units, origin and UV0. A failed import can leave partial files under `Assets/PropMaker/import-…`. Find the exact path in the error message, inspect the folder and remove it only if you no longer need it.
