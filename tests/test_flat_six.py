"""A flat-six example protects the flow across the block, six barrels and their fins."""
from collections import Counter
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "prop-maker"
sys.path[:0] = [str(ROOT/"scripts"), str(ROOT/"assets")]
import flat_six
from geometry import cross, dot, sub


class FlatSixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        kit = flat_six.build()
        cls.body = kit.props["FlatSix"]
        cls.row = kit.manifest(2048)["assets"][0]

    def test_entire_engine_is_static(self):
        self.assertEqual(self.row["parts"], ["Body"])
        self.assertNotIn("joint",self.row["topology"]["Body"])
        self.assertEqual(self.row["size"], [.766, .341, .689])
        for part in self.body.parts:
            self.assertEqual((part.components, part.patches), (1,0))
            self.assertTrue(part.seams)
            edges = Counter(tuple(sorted((a,b))) for f in part.faces for a,b in zip(f,f[1:]+f[:1]))
            self.assertEqual(set(edges.values()), {2})
            self.assertEqual(len(part.verts)-len(edges)+len(part.faces), 2)

    def test_six_continuous_fin_stacks(self):
        p = self.body
        # Recover each rim from the actual faces. Each outer band shares all 16
        # boundary edges with its two shoulders. Nothing caps the ring underneath.
        rims = [f for f,m in zip(p.faces,p.mats) if m=="finEdge"]
        self.assertEqual(len(rims), 6*6*8)
        adjacent = {}
        for f,mat in zip(p.faces,p.mats):
            for a,b in zip(f,f[1:]+f[:1]):
                adjacent.setdefault(tuple(sorted((a,b))), []).append(mat)
        stacks = Counter()
        for face in rims:
            self.assertEqual(len(face),4)
            sides = [adjacent[tuple(sorted((a,b)))] for a,b in zip(face,face[1:]+face[:1])]
            self.assertEqual(sum("alloy" in row for row in sides),2)
            x,y,z = [sum(c)/4 for c in zip(*(p.verts[i] for i in face))]
            stacks[x>0,round(z/.19)] += 1
        self.assertEqual(stacks, {(side,k):48 for side in (True,False) for k in (-1,0,1)})

    def test_flange_quads_accept_either_diagonal(self):
        for face in self.body.faces:
            if len(face)!=4:
                continue
            p = [self.body.verts[i] for i in face]
            normals = [cross(sub(p[(i+1)%4],v),sub(p[i-1],v)) for i,v in enumerate(p)]
            for a,b in zip(normals,normals[1:]+normals[:1]):
                self.assertGreater(dot(a,b),0,face)

    def test_bearing_continues_into_the_pulley_without_a_cap(self):
        p = self.body
        neck = {i for i,(x,y,z) in enumerate(p.verts)
                if z == -.327 and abs(x*x+(y-.148)**2-.026**2)<1e-12}
        self.assertEqual(len(neck),16)
        neighbours = [f for f in p.faces if set(f)&neck]
        self.assertEqual(len(neighbours),32)
        self.assertTrue(all(len(set(f)&neck)==2 for f in neighbours))
        self.assertEqual({p.verts[i][2] for f in neighbours for i in f},{-.327,-.339})


if __name__ == "__main__":
    unittest.main()
