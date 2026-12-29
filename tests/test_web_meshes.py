"""Keep the web gallery in sync with the original, untriangulated recipes."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_gallery import RECIPES, mesh


class WebMeshTests(unittest.TestCase):
    def test_published_meshes_match_the_recipes(self):
        folder = ROOT / "docs" / "meshes"
        expected = {"BoxerSix", "CordReel", "TypeCart", "Portal", "Sash", "Canopy", "FlatSix"}
        self.assertEqual({p.stem for p in folder.glob("*.json")}, expected)
        self.assertCountEqual([key for _, keys in RECIPES for key in keys], expected)
        for recipe, keys in RECIPES:
            kit = recipe.build()
            rows = {row["id"]: row for row in kit.manifest(2048)["assets"]}
            for key in keys:
                with self.subTest(prop=key):
                    path = folder / f"{key}.json"
                    raw = path.read_bytes()
                    data = json.loads(raw)
                    row = rows[key]
                    current = json.dumps(mesh(kit, row), separators=(",", ":"), allow_nan=False)
                    self.assertTrue(raw == (current + "\n").encode(),
                                    f"Regenerate {path.name} with tools/build_gallery.py")
                    self.assertEqual(data["id"], key)
                    self.assertEqual(data["dimensions"], row["size"])
                    self.assertEqual(data["vertices"], row["vertices"])
                    self.assertEqual(data["triangles"], row["triangles"])
                    self.check_geometry(data, kit.props[key], kit.palettes[row["family"]])

    def check_geometry(self, data, prop, palette):
        positions, faces = data["positions"], data["faces"]
        self.assertEqual(len(positions), 3 * data["vertices"])
        self.assertEqual(len(set(zip(positions[::3], positions[1::3], positions[2::3]))),
                         data["vertices"], "Rounding merged distinct source positions")
        self.assertEqual(sum(len(f) - 2 for f in faces), data["triangles"])
        self.assertEqual(len(data["materials"]), len(faces))
        self.assertEqual(len(data["smooth"]), len(faces))
        self.assertEqual(set(data["materials"]), set(range(len(data["colors"]))))
        self.assertTrue(all(type(x) is int and x in (0, 1) for x in data["smooth"]))

        vertex = face = 0
        seams = []
        for part in prop.parts:
            base = vertex
            for point in part.verts:
                for axis, value in enumerate(point):
                    self.assertAlmostEqual(positions[3 * vertex + axis], value + part.pivot[axis],
                                           delta=5.01e-7)
                vertex += 1
            for indices, key, smooth in zip(part.faces, part.mats, part.smooth, strict=True):
                self.assertEqual(faces[face], [base + i for i in indices])
                rgb = data["colors"][data["materials"][face]]
                self.assertEqual("#" + bytes(rgb).hex().upper(), palette[key]["color"].upper())
                self.assertEqual(data["smooth"][face], int(smooth))
                face += 1
            seams.extend([base + a, base + b] for a, b in sorted(part.seams or part.profile_seams))
        self.assertEqual(vertex, data["vertices"])
        self.assertEqual(face, len(faces))
        self.assertEqual(data["seams"], seams)


if __name__ == "__main__":
    unittest.main()
