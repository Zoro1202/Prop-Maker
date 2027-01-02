# Material palettes and PBR atlases

Group props that share materials into a family. Give each surface a short, unique name and use the same name on the mesh and as the palette key. Palette tiles supply the source color and relief. With `Kit(..., unwrap=True)`, the build unwraps each mesh along its seams and transfers the tile data to UV0.

## Bake a palette

Use the Python and NumPy bundled with Blender 4.5 or newer. The examples assume that `scripts` is on the Python module search path. Procedural materials require no source images.

```python
from pathlib import Path
import atlas

palette = {
    "enamel": {"color": "#BB653D", "kind": "paint", "rough": 0.43, "wear": 0.11},
    "hub":    {"color": "#949DAD", "kind": "metal", "rough": 0.31},
    "grip":   {"color": "#333239", "kind": "rubber", "relief": 0.65},
    "ash":    {"color": "#AB835F", "kind": "wood"},
}
size = 2048
rects = atlas.bake("Workshop", palette, Path("out"), size=size, seed=37)
```

This writes `Workshop_BaseColor.png`, `Workshop_Normal.png`, `Workshop_ORM.png` and `Workshop_Mask.png` to `out/Textures`. Running the bake again with the same family name and output folder replaces all four files. Change the family name or output folder to keep multiple versions.

## Surfaces and defaults

Every entry needs a `color`, a six-digit sRGB string in `#RRGGBB` format. The default `kind` is `paint`. The following values apply to any fields you omit.

| kind | Surface pattern | metal | rough | wear |
| --- | --- | ---: | ---: | ---: |
| `paint` | Fine paint texture with patches of exposed primer | 0.04 | 0.45 | 0.13 |
| `metal` | Brushed grain along U with spots of oxidation | 0.92 | 0.34 | 0.11 |
| `wood` | Wood grain along U with knots | 0 | 0.61 | 0.10 |
| `rubber` | Small pores in a matte surface | 0 | 0.76 | 0.06 |
| `stone` | Grains, mineral flecks and hairline cracks | 0 | 0.82 | 0.10 |
| `glass` | Faint smudges and fine scratches | 0 | 0.13 | 0.02 |
| `fabric` | Interwoven warp and weft threads | 0 | 0.81 | 0.07 |
| `leaf` | A central vein along V with branches on both sides | 0 | 0.49 | 0.05 |
| `plastic` | Fine texture on an injection-moulded surface | 0 | 0.39 | 0.07 |

- `metal` and `rough` set the base metallic and roughness values from 0 to 1. Increasing `metal` makes the surface more metallic. Increasing `rough` blurs reflections.
- `wear` sets the strength of wear from 0 to 1. At 0, the wear channel is black and underlying patterns such as wood grain and fabric weave remain visible. Wear follows the tile pattern independently of the mesh's edges and contact areas.
- `relief` scales normal slopes from 0 to 2 and defaults to 1. At 0, a procedural tile has a flat normal of `(128, 128, 255)`. Relief leaves the mesh silhouette unchanged.
- `seed` is an integer. The seed and each surface name determine the procedural pattern. Reordering palette entries preserves the result at the same resolution with the same inputs.

## Dedicated tiles and relief

Use a dedicated tile for details such as flush screws and concentric rings on the flat front of a metal plate. Keep the base paint on the sides and bevels. This recipe makes a plate 600 mm wide and 400 mm high with a 10 mm chamfer. The flat front measures 580 mm by 380 mm.

```python
from geometry import Kit


def build():
    kit = Kit("panel", "Painted panel", unwrap=True)
    paint = dict(kind="paint", color="#235269", rough=.44)
    face = dict(paint, span=(.58,.38), details=[
        dict(kind="screw", center=(-.25,.15), radius=.018, height=.002,
             angle=30, color="#BDC8C4", metal=.82, rough=.37),
        dict(kind="ring", radius=.125, width=.012, height=-.002),
        dict(kind="strip", center=(.15,-.15), size=(.18,.026),
             bevel=.003, height=.0007, color="#EAE6C9"),
    ])
    kit.palette("Panel", {"paint": paint, "face": face})
    p = kit.prop("Plaque", "Metal plate", "Panel", mount="wall")
    p.box((0,.20,-.02), (.60,.40,.04), "paint", b=.01, face_mats={"-Z":"face"})
    return kit
```

`span` gives the physical width and height of one UV tile in metres. The tile centre is `center=(0,0)`, with +U to the right and +V up. Sharing the tile across faces of different sizes or positions can stretch or repeat the relief. For a cylinder, use `span=(2 * pi * radius, axial_length)` on the side and `span=(diameter, diameter)` on a circular end cap.

| `kind` | Fields | Effect |
|---|---|---|
| `line` | `along="u"` or `"v"`, `width`, `offset=0` | A band across the tile. With `along="u"`, `offset` sets its position along V. |
| `ring` | `radius`, `width`, `center` | A circular groove or ridge. Measure the radius to the centreline and specify the full width. |
| `screw` | `radius`, `angle=0`, `center` | A flush screw head with a straight slot. Measure the angle in degrees anticlockwise from the U axis. |
| `strip` | `size=(width,height)`, `bevel`, `center` | A rounded rectangle. The default `bevel` is 15% of the shorter side. |

Every detail requires a `height`. Positive values raise the surface and negative values cut into it. Screw heads require a positive value. Set `height=0` for a band that changes only color or material properties. The optional `color`, `metal` and `rough` fields change the color, metallic value and roughness in that region. Where details overlap, their heights add together and their color and material changes apply in list order.

The baker calculates slopes from the physical distance between pixels and combines them with the existing normals. For example, if the usable width of a 580 mm tile is 992 pixels, a 3 mm groove covers about 5 pixels. If a line disappears at lower resolutions or in distant mip levels, adjust the tile size and groove width. For features that change the silhouette or create a hole, [model the cross-section](authoring.md).

## Seams and UV0

Unwrapping splits the UVs along seams while keeping the mesh vertices intact. Blender uses a conformal unwrap to preserve angles. The build then straightens regular strips of quads using their physical edge lengths. If too few cuts leave faces overlapping or flipped, revise the seams on the affected geometry.

Explicit seam paths take precedence. For an unmarked prism or chamfered box, the exporter looks for a closed band of rectangular sides. It opens the band on the underside or back and separates the two ends. A long band can split once more to preserve texel density. Other unmarked shapes use the angle between faces as a fallback.

The build packs the unique meshes of each family into one atlas. It matches the average scale of the UV islands and rotates them to reduce wasted space. Four instances of the same mesh occupy a single set of islands. In `UV/<family>.svg`, colors identify individual meshes. `Manifest.json` records `uvArea` and `uvIslands` for the non-overlapping layout, counting each unique mesh once.

The baker samples four positions per output texel. Only samples covered by the mesh contribute to the result. It blends base color in linear light, rotates normals into the final tangent frame and normalizes their average. It then extends edge pixels into the empty padding and removes the temporary UV layer. The exported material uses UV0. After rebaking, replace the model and textures together.

If edges look jagged, check the island widths at the intended texture size. A strip only one or two texels wide loses detail quickly in mipmaps. Keep a small bevel with a wide face, or continue a lengthwise cut through several rings as in the [pulley](../assets/flat_six.py). Recheck the packed layout for stretch and overlap. For a pattern that restarts at each ring, check the source UVs as well. `join_uv=True` on a pipe or lathe carries the pattern along a run of the same material.

## Source tiles and legacy recipes

Use the following coordinates when calling `atlas.bake()` directly or working with a legacy recipe that sets `unwrap=False`.

Each returned `rects[name]` is a pixel rectangle `[x, y, w, h]` measured from the top left. The width `w` and height `h` exclude padding. The baker sorts surface names and fills a square grid from left to right, starting with the top row. Adding or renaming a surface can change the grid layout, so recalculate the UVs after either change.

| Atlas resolution | Padding on each side of a tile |
| ---: | ---: |
| 1024 | 4 px |
| 2048 | 8 px |
| 4096 | 16 px |

The padding repeats the edge pixels and all four corner pixels. In the first example, `ash` occupies the first cell and its usable rectangle is `[8, 8, 1008, 1008]`. Use the following formula to map Blender's bottom-left UV coordinates to pixel centres inside the tile. The input coordinates `u, v` each range from 0 to 1.

```python
x, y, w, h = rects["ash"]
U = (x + 0.5 + u * (w - 1)) / size
V = 1 - (y + 0.5 + (1 - v) * (h - 1)) / size
```

For long handles and boards, align the UVs so the grain runs lengthwise. To repeat a tile in a shader, take the fractional part of each local UV coordinate before applying the formula. Repeating the whole atlas exposes neighbouring tiles.

## Output channels

All PNGs use 8 bits per channel. In Blender, read the base color as sRGB and load the other maps as `Non-Color`.

| File suffix | R | G | B | A |
| --- | --- | --- | --- | --- |
| `BaseColor` | Red | Green | Blue | None |
| `Normal` | Tangent X | Bitangent Y | Surface normal Z | None |
| `ORM` | Ambient occlusion | Roughness | Metallic | None |
| `Mask` | Metallic | Ambient occlusion | Wear | Smoothness |

`Normal` uses the OpenGL tangent-space convention. In Blender, set the Normal Map node's space to Tangent. When transferring the map to a tool that requires DirectX normals, invert the green channel once.

The alpha channel of `Mask` is `255 - ORM.G`. Set Blender's alpha mode to `Channel Packed`. Use a separate shader or mask as needed for glass transmission, leaf cutouts or surface opacity.

## External PNGs

For surfaces from TextureCraft or another tool, export base color, OpenGL normal and ORM maps with matching orientation and coverage. Supply all three image paths in `swatch`. If you have a wear map, add `mask` with wear in the B channel.

```python
root = Path("surfaces") / "porcelain"
palette["insulator"] = {
    "color": "#ECE6D7",
    "swatch": {
        "basecolor": root / "color.png",
        "normal": root / "tangent.png",
        "orm": root / "packed.png",
        "mask": root / "control.png",
    },
}
rects = atlas.bake("Workshop", palette, Path("out"), size=2048, seed=37)
```

If the folder contains `basecolor.png`, `normal.png`, `orm.png` and optionally `mask.png`, you can use the shorthand `"swatch": root`. `make.py` resolves relative paths from the recipe's directory. A direct call to `atlas.bake()` resolves them from the process's working directory.

External tiles still require `color`. The baker uses the original image colors and material properties. If you omit `mask`, the baker fills B uniformly with the `wear` value. It always derives the remaining `Mask` channels from ORM. Each input scales to the usable area of the tile. After resizing and filtering a normal map, the baker scales each normal back to a length of 1. For exact pixel alignment, prepare the source images at the returned `w × h` dimensions.

To add relief to an external surface, include `span` and `details` in the same palette entry. The baker adds the relief slopes to the input normals and normalizes the result. Setting `relief=0` disables only the added normal detail and preserves the source normals. The wear channel remains unchanged.
