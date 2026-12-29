"""Regenerate the static gallery meshes from the bundled recipes with Python 3.10+."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "prop-maker"
sys.path[:0] = [str(SKILL / "scripts"), str(SKILL / "assets")]

from geometry import add
import boxer_six
import canopy
import flat_six
import portal
import printshop
import sash


RECIPES = (
    (boxer_six, ("BoxerSix",)),
    (printshop, ("CordReel", "TypeCart")),
    (portal, ("Portal",)),
    (sash, ("Sash",)),
    (canopy, ("Canopy",)),
    (flat_six, ("FlatSix",)),
)


def mesh(kit, row):
    """Keep the authored polygon winding and metre coordinates, +Y up and −Z front."""
    prop = kit.props[row["id"]]
    palette = kit.palettes[prop.family]
    positions, faces, seams = [], [], []
    colors, materials, smooth = {}, [], []
    for part in prop.parts:
        # Expand shared meshes at their individual pivots, including all four wheels.
        base = len(positions) // 3
        for vertex in part.verts:
            positions.extend(round(x, 6) or 0 for x in add(vertex, part.pivot))
        for face, key, shaded in zip(part.faces, part.mats, part.smooth, strict=True):
            faces.append([base + i for i in face])
            color = palette[key]["color"]
            materials.append(colors.setdefault(color, len(colors)))
            smooth.append(int(shaded))
        seams.extend([base + a, base + b] for a, b in sorted(part.seams or part.profile_seams))

    return dict(id=prop.key, vertices=row["vertices"], triangles=row["triangles"],
                dimensions=row["size"], positions=positions, faces=faces, seams=seams,
                colors=[list(bytes.fromhex(color[1:])) for color in colors],
                materials=materials, smooth=smooth)


def main():
    folder = ROOT / "docs" / "meshes"
    folder.mkdir(parents=True, exist_ok=True)
    for recipe, keys in RECIPES:
        kit = recipe.build()
        rows = {row["id"]: row for row in kit.manifest(2048)["assets"]}
        for key in keys:
            data = mesh(kit, rows[key])
            text = json.dumps(data, separators=(",", ":"), allow_nan=False)
            (folder / f"{key}.json").write_text(text + "\n", encoding="utf-8", newline="\n")
            print(key, data["vertices"], "vertices,", data["triangles"], "triangles")


if __name__ == "__main__":
    main()
