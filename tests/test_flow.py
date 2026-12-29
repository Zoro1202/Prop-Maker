"""Connected surfaces, face-specific UVs and physical relief. Run with unittest."""
from collections import Counter
from math import hypot
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "prop-maker"
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "assets")]

from geometry import Part, X, Y, Z, ZERO
import printshop


class FlowTests(unittest.TestCase):
    def test_two_solids_in_one_mesh_and_an_open_print(self):
        p = Part("Test")
        points = [ZERO, X, Y, Z]
        faces = [(0, 2, 1), (3, 1, 0), (0, 3, 2), (1, 2, 3)]
        p.mesh(points + [(x+2, y, z) for x, y, z in points],
               faces + [tuple(i+4 for i in f) for f in faces], "body")
        p.patch((1, 0, -.1), X, Y, "art")
        self.assertEqual((p.components, p.patches), (2, 1))

    def test_station_radii_share_loops_and_have_no_internal_caps(self):
        p = Part("Handle")
        path = [(x, 0, 0) for x in range(4)]
        p.pipe(path, [.1, .2, .2, .1], ["a", "a", "b", "a"], n=12, up=Y)
        self.assertEqual(p.components, 1)
        self.assertEqual(len(p.verts), 48)
        self.assertEqual(len(p.faces), 3*12+2)
        self.assertEqual(p.mats.count("b"), 12)
        self.assertEqual(sum(len(f)>4 for f in p.faces), 2)
        for r in ([.1], [.2, .3, 0, .3], [.2, float("nan"), .2, .3]):
            with self.assertRaises(ValueError):
                Part("Bad").pipe(path, r, "b")

    def test_strip_uv_follows_length_and_resets_only_on_material_change(self):
        p = Part("Reel")
        profile = [(0, 1, "base"), (1, 1, "coil"), (3, 1, "coil"), (4, 1, "end")]
        p.lathe(ZERO, Z, profile, n=8, join_uv=True, caps=(None, "art"))
        self.assertEqual(p.mats.count("art"), 1)
        self.assertEqual(p.mats[-2:], ["base", "art"])
        self.assertEqual(p.components, 1)
        for idx, expected in [(0, (0, 1/3)), (8, (1/3, 1)), (16, (0, 1))]:
            self.assertEqual(sorted(set(v for u,v in p.uv[idx])), list(expected))
        # Original recipes can still repeat a full swatch at every station.
        baseline = Part("Original")
        baseline.lathe(ZERO, Z, profile, n=8)
        self.assertEqual(sorted(set(v for u,v in baseline.uv[0])), [0,1])
        self.assertEqual(baseline.faces, p.faces)
        self.assertEqual(baseline.verts, p.verts)

    def test_local_front_tile_is_isolated_and_oriented(self):
        for rotation in (ZERO, (0, 90, 0)):
            p = Part("Panel")
            p.box(ZERO, (2, 1, .5), "paint", .1, rotation, face_mats={"-Z": "trim"})
            self.assertEqual(p.mats.count("trim"), 1)
            self.assertEqual(p.components, 1)
            j = p.mats.index("trim")
            for idx, (u, v) in zip(p.faces[j], p.uv[j]):
                x, y, z = p.verts[idx]
                self.assertAlmostEqual((x if rotation == ZERO else -z), (u-.5)*1.8)
                self.assertAlmostEqual(y, (v-.5)*.8)
        with self.assertRaises(ValueError):
            p.box(ZERO, (1, 1, 1), "x", face_mats={"back": "trim"})

    def test_printshop_preserves_envelopes_and_moving_parts(self):
        kit = printshop.build()
        rows = {m["id"]: m for m in kit.manifest(4096)["assets"]}
        for name, size in {"TypeCart": [1.088,.896,1.907], "CordReel": [.667,.65,.24],
                           "InkChest": [1.091799,.98,.6815]}.items():
            self.assertEqual(rows[name]["size"], size)
        self.assertEqual(rows["TypeCart"]["topology"]["WheelRR"]["sharedWith"], "WheelFL")
        self.assertEqual(rows["CordReel"]["topology"]["Body"]["shells"], 1)
        self.assertLessEqual(rows["CordReel"]["triangles"], 1350)
        self.assertEqual(rows["InkChest"]["topology"]["Body"]["shells"], 1)
        self.assertEqual(rows["TypeCart"]["topology"]["Body"]["shells"], 1)
        self.assertEqual(set(rows["CordReel"]["normalDetails"]), {"plate", "cover"})
        self.assertIn("trim", rows["InkChest"]["normalDetails"])
        for row in rows.values():
            self.assertEqual(row["triangles"], sum(p["triangles"] for p in row["topology"].values()))
            self.assertEqual(row["vertices"], sum(p["vertices"] for p in row["topology"].values()))

    def test_reel_is_one_wound_cord_with_a_tangential_drop(self):
        reel = printshop.build().props["CordReel"]
        # Recover the shared section of each pair of adjacent octagonal sweeps.
        quads = [f for f, mat in zip(reel.faces, reel.mats) if mat == "cord"]
        self.assertTrue(quads and all(len(f) == 4 for f in quads))
        valence = Counter(v for face in reel.faces for v in face)
        self.assertEqual({valence[v] for f in quads for v in f}, {4})
        self.assertEqual(len(quads) % 8, 0)
        bands = [set().union(*quads[i:i+8]) for i in range(0, len(quads), 8)]
        centres = []
        for a, b in zip(bands, bands[1:]):
            ring = a & b
            self.assertEqual(len(ring), 8)
            x,y,z = [sum(col)/8 for col in zip(*(reel.verts[i] for i in ring))]
            centres.append((x, y-.363, -z))

        # Three passes over the crown must advance towards the front flange.
        depths = []
        for a,b in zip(centres,centres[1:]):
            if a[0] <= 0 < b[0] and a[1] > .17:
                t = -a[0]/(b[0]-a[0])
                depths.append(a[2] + t*(b[2]-a[2]))
        self.assertEqual(len(depths), 3)
        for u,v in zip(depths,depths[1:]):
            self.assertGreater(v-u, .036)
            self.assertLess(v-u, .045)

        # The first free segment must leave the front turn along its tangent.
        k = next(i for i,(x,y,d) in enumerate(centres) if x > .2 and y < 0)
        x,y,d = centres[k-1]
        dx,dy = centres[k][0]-x, centres[k][1]-y
        self.assertGreater(d, depths[-1])
        self.assertLess(dy, 0)
        self.assertLess(abs(x*dx+y*dy)/(hypot(x,y)*hypot(dx,dy)), .05)
        slope = (centres[k][2]-d)/hypot(dx,dy)
        self.assertAlmostEqual(slope, (centres[k-1][2]-centres[k-2][2]) /
                               hypot(x-centres[k-2][0],y-centres[k-2][1]), places=3)

    def test_paint_only_strip_does_not_claim_normal_detail(self):
        kit = printshop.build()
        paint = kit.palettes["Workshop"]["label"]
        paint["details"][0]["height"] = 0
        kit.palettes["Workshop"]["trim"]["relief"] = 0
        row = next(a for a in kit.manifest(2048)["assets"] if a["id"] == "InkChest")
        self.assertEqual(row["normalDetails"], [])
        self.assertIn("label", row["surfaces"])

    def test_bad_relief_fails_without_blender(self):
        for options in [
            {"span": (0, 1), "details": [{"kind": "line", "width": .03, "height": .001}]},
            {"span": (1, 1), "details": [{"kind": "screw", "radius": .04, "center": (.5, 0), "height": .002}]},
            {"span": (1, 1), "details": [{"kind": "line", "width": .03, "height": float("nan")}]},
            {"span": (1, 1), "details": [{"kind": "unknown", "height": .001}]},
        ]:
            with self.subTest(options=options), self.assertRaises(ValueError):
                kit = printshop.build()
                kit.palettes["Workshop"]["zinc"].update(options)
                kit.manifest(2048)


if __name__ == "__main__":
    unittest.main()
