"""Regression checks on the source surface of the static racing engine."""
from collections import Counter, defaultdict
from math import hypot
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "prop-maker"
sys.path[:0] = [str(ROOT/"scripts"), str(ROOT/"assets")]
from boxer_drive import CRANK, FAN, LOWER, UPPER
from boxer_six import PITCH, STAGGER, build
from geometry import cross, dot, sub


class BoxerSixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        kit = build()
        cls.body = kit.props["BoxerSix"]
        cls.row, = kit.manifest(4096)["assets"]
        cls.neighbors = defaultdict(list)
        for f, name in zip(cls.body.faces, cls.body.mats):
            for a, b in zip(f, f[1:]+f[:1]):
                cls.neighbors[tuple(sorted((a,b)))].append(name)

    def test_one_closed_body_with_no_detached_parts(self):
        self.assertEqual(self.row["parts"], ["Body"])
        self.assertEqual(self.row["normalDetails"], ["cap", "sump"])
        stats = self.row["topology"]["Body"]
        self.assertNotIn("joint", stats)
        self.assertEqual((stats["shells"],stats["patches"]), (1,0))
        self.assertEqual(set(map(len,self.neighbors.values())), {2})
        self.assertTrue(self.body.seams.issubset(self.neighbors))
        # The open passages through the belt, wiring and collectors give this
        # surface positive genus. A sphere's Euler characteristic would be wrong.
        self.assertLess(len(self.body.verts)-len(self.neighbors)+len(self.body.faces),0)

    def test_no_bow_ties_or_concave_quads(self):
        for face in self.body.faces:
            if len(face)!=4:
                continue
            p = [self.body.verts[i] for i in face]
            normals = [cross(sub(p[(i+1)%4],v),sub(p[i-1],v)) for i,v in enumerate(p)]
            for a,b in zip(normals,normals[1:]+normals[:1]):
                self.assertGreater(dot(a,b),0,face)

    def test_narrow_ribs_and_belt_faces_are_not_isolated_uv_islands(self):
        for material in ("finEdge", "belt"):
            with self.subTest(material=material):
                faces = [f for f,m in zip(self.body.faces,self.body.mats) if m==material]
                self.assertTrue(faces)
                for f in faces:
                    edges = {tuple(sorted(e)) for e in zip(f,f[1:]+f[:1])}
                    self.assertTrue(edges - self.body.seams, f)

    def test_six_cylinders_have_matching_intakes_and_fins(self):
        centers = {(side,round(i*PITCH+side*STAGGER,5))
                   for side in (-1,1) for i in (-1,0,1)}
        throats, exhausts, fins = Counter(), Counter(), Counter()
        openings = defaultdict(set)
        for face,mat in zip(self.body.faces,self.body.mats):
            if mat not in ("dark","finEdge"):
                continue
            coords = [self.body.verts[i] for i in face]
            x,y,z = (sum(axis)/len(face) for axis in zip(*coords))
            side = 1 if x>0 else -1
            if mat=="dark" and len(face)==24:
                if y>.4:
                    throats[side,round(z,5)] += 1
                else:
                    exhausts[side] += 1
            if mat=="finEdge" and .105<abs(x)<.2:
                # The side walls of each fin must share both shoulder edges.
                edges = [tuple(sorted(e)) for e in zip(face,face[1:]+face[:1])]
                self.assertEqual(sum("alloy" in self.neighbors[e] for e in edges),2)
                station = round((z-side*STAGGER)/PITCH)*PITCH+side*STAGGER
                fin = side,round(station,5),round(abs(x),6)
                fins[fin] += 1
                openings[fin].update(e for e in edges if e in self.body.seams
                                     and self.neighbors[e]==["finEdge","finEdge"])
        self.assertEqual(throats, {c:1 for c in centers})
        self.assertEqual(exhausts, {-1:1,1:1})
        self.assertEqual(set(fins.values()), {16})
        self.assertEqual({len(cuts) for cuts in openings.values()}, {1})
        self.assertEqual(Counter((s,z) for s,z,x in fins), {c:8 for c in centers})

    def test_fan_blades_clear_the_housing(self):
        # Cut the mesh just outside the hub and count connected vane sections.
        nodes = {i for i,(x,y,z) in enumerate(self.body.verts)
                 if .202<-z<.267 and .057<hypot(x,y-FAN)<.123-1e-6}
        links = defaultdict(set)
        for a,b in self.neighbors:
            if a in nodes and b in nodes:
                links[a].add(b)
                links[b].add(a)
        blades = 0
        while nodes:
            todo = [nodes.pop()]
            for i in todo:
                for j in links[i].intersection(nodes):
                    nodes.remove(j)
                    todo.append(j)
            blades += 1
        self.assertEqual(blades,11)

    def test_both_visible_belt_runs_are_tangent(self):
        sides = []
        for face,mat in zip(self.body.faces,self.body.mats):
            if mat!="belt":
                continue
            points = sorted({(self.body.verts[i][1],self.body.verts[i][0]) for i in face})
            if points[-1][0]-points[0][0]<.2:
                continue
            (y0,x0),(y1,x1) = points
            sides.append(x0>0)
            for x,y,axis,radius in ((x0,y0,CRANK,LOWER),(x1,y1,FAN,UPPER)):
                self.assertAlmostEqual(hypot(x,y-axis),radius+.008)
                self.assertAlmostEqual((x1-x0)*x+(y1-y0)*(y-axis),0)
        self.assertCountEqual(sides,[False,True])


if __name__ == "__main__":
    unittest.main()
