"""Seams are UV cuts only. Closed surfaces have one connected fan at every vertex."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "prop-maker"
sys.path[:0] = [str(ROOT/"scripts"), str(ROOT/"assets")]

from geometry import Part, Kit
from surface import Surface


def cube(s, x):
    a, b = [s.loop([(x+i, y, z) for i,y in ((0,0),(1,0),(1,1),(0,1))]) for z in (0,1)]
    s.face(a, "base")
    s.bridge(a, b, "wall", cut=1, uv=(0,1))
    s.face(b, "cap")
    s.seam(a, closed=True)
    s.seam(b, closed=True)
    return a,b


class SurfaceTests(unittest.TestCase):
    def test_demo_uses_one_manifold_per_rigid_part(self):
        import printshop
        kit = printshop.build()
        self.assertTrue(kit.unwrap)
        kit.manifest(4096)
        for p in kit.props.values():
            for part in p.parts:
                with self.subTest(prop=p.key, part=part.name):
                    self.assertEqual((part.components, part.patches), (1,0))
                    self.assertTrue(part.seams)
                    edges = {}
                    for f in part.faces:
                        for a,b in zip(f, f[1:]+f[:1]):
                            edges[a,b] = edges.get((a,b),0)+1
                    self.assertTrue(all(n==1 and (j,i) in edges for (i,j),n in edges.items()))
                    self.assertTrue(part.seams.issubset(edges))

    def test_seams_leave_rings_welded(self):
        p, s = Part("Panel"), Surface()
        a,b = cube(s, 0)
        s.finish(p)
        self.assertEqual((len(p.verts), len(p.faces), p.components, len(p.seams)), (8,6,1,9))
        self.assertIn((a[1],b[1]), p.seams)
        self.assertEqual(sum(a[1] in f for f in p.faces), 3)

    def test_invalid_seam(self):
        s = Surface()
        a,b = cube(s, 0)
        with self.assertRaisesRegex(ValueError, "seam"):
            s.seam([a[0],b[2]])
            s.finish(Part("Test"))

    def test_open_or_disconnected_surface(self):
        for issue in ("open", "detached", "coincident"):
            with self.subTest(issue=issue), self.assertRaises(ValueError):
                s = Surface()
                a,b = cube(s,0)
                if issue == "open":
                    s.face(a, "extra")
                else:
                    cube(s,3 if issue=="detached" else 1)
                s.finish(Part("Broken"))

    def test_uv_mode_cannot_disable_topology_checks(self):
        for mode in ({}, {"unwrap": False}, {"unwrap": True}):
            with self.subTest(mode=mode):
                kit = Kit("panel", "Panel", **mode)
                kit.palette("Paint", {"base": dict(color="#AADDEE")})
                part = kit.prop("Plate", "Plate", "Paint")
                for x in (0,.5):
                    part.box((x,.5,0),(1,1,1),"base")
                with self.assertRaisesRegex(ValueError, "Plate/Body.*2 .*shell"):
                    kit.manifest(1024)

    def test_seams_are_default_and_tile_mode_still_accepts_a_connected_mesh(self):
        self.assertTrue(Kit("test", "Test").unwrap)
        kit = Kit("tiles", "Tiles", unwrap=False)
        kit.palette("Paint", {"base": dict(color="#AADDEE")})
        part = kit.prop("Plate", "Plate", "Paint")
        part.box((0,.5,0), (1,1,1), "base")
        self.assertEqual(kit.manifest(1024)["assets"][0]["topology"]["Body"]["shells"],1)
        part.part("Trim", (1,.5,0)).box((0,0,0), (.1,.1,.1), "base")
        with self.assertRaisesRegex(ValueError, "Plate/Trim.*joint"):
            kit.manifest(1024)


if __name__ == "__main__":
    unittest.main()
