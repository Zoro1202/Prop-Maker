"""A playable opening has a connected reveal and independent, unobstructed leaf."""
from collections import Counter
from math import cos, radians, sin
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]/"prop-maker"
sys.path[:0] = [str(ROOT/"scripts"), str(ROOT/"assets")]
import portal


class PortalTests(unittest.TestCase):
    def setUp(self):
        kit = portal.build()
        self.row, = kit.manifest(2048)["assets"]
        self.wall, self.leaf = kit.props["Portal"].parts

    def test_wall_and_leaf_have_distinct_topology(self):
        self.assertEqual(self.row["parts"], ["Body", "Leaf"])
        self.assertEqual(self.leaf.joint["axis"], [0,1,0])
        for obj, characteristic in [(self.wall,0), (self.leaf,2)]:
            # A through-opening changes the Euler characteristic of the wall.
            self.assertEqual((obj.components,obj.patches), (1,0))
            uses = Counter(tuple(sorted((a,b))) for f in obj.faces for a,b in zip(f,f[1:]+f[:1]))
            self.assertEqual(set(uses.values()), {2})
            self.assertEqual(len(obj.verts)-len(uses)+len(obj.faces), characteristic)
            self.assertTrue(obj.seams)
        self.assertLess(self.row["triangles"], 800)

    def test_opening_never_clips_the_leaf_during_an_outward_swing(self):
        arch = portal.ArchedOpening()
        x0,y0,z0 = self.leaf.pivot
        for degrees in range(91):
            a = radians(degrees)
            for x,y,z in self.leaf.verts:
                global_z = z0 + z*cos(a) - x*sin(a)
                if global_z < -arch.wall_depth/2-.065*arch.scale:
                    continue
                global_x = x0 + x*cos(a) + z*sin(a)
                self.assertGreater(y+y0,.065*arch.scale)
                above = max(0, y+y0-arch.spring_height)
                self.assertLess(global_x**2 + above**2,(arch.clear_width/2)**2)


if __name__ == "__main__":
    unittest.main()
