"""Blender-independent checks for pivots, rigid copies, topology and placement contracts."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'prop-maker'
sys.path[:0] = [str(ROOT/'scripts'), str(ROOT/'assets')]

from geometry import Kit, Part, orient, place
import printshop


def stand():
    kit = Kit('studio', 'Studio')
    kit.palette('Frame', {'a': {'color': '#102030'}})
    return kit, kit.prop('Stand', 'Stand', 'Frame')


class GeometryTests(unittest.TestCase):
    def test_example_rig(self):
        kit = printshop.build()
        doc = kit.manifest(2048)
        wheels = kit.props['TypeCart'].parts[1:]
        self.assertEqual(len(wheels), 4)
        self.assertEqual(len({id(w.verts) for w in wheels}), 1)
        self.assertEqual(len({w.pivot for w in wheels}), 4)
        for wheel in wheels:
            self.assertEqual(wheel.components, 1)
            self.assertAlmostEqual(wheel.pivot[1]+min(v[1] for v in wheel.verts), 0)
            self.assertEqual({(x,y,z) for x,y,z in wheel.verts},
                             {(-x,y,z) for x,y,z in wheel.verts})
        self.assertEqual(doc['assets'][0]['size'], [1.088,.896,1.907])

    def test_fix_inconsistent_winding(self):
        verts = [(0,0,0), (1,0,0), (0,1,0), (0,0,1)]
        faces = [(0,2,1),(3,1,0),(0,3,2),(1,2,3)]
        rev = orient(verts, faces)
        self.assertEqual([rev[i] for i in range(4)], [False,True,False,False])

    def test_open_or_nonmanifold_shell(self):
        p = Part('Shape')
        with self.assertRaises(ValueError):
            p.mesh([(0,0,0),(1,0,0),(0,1,0)], [(0,1,2)], 'surface')
        with self.assertRaises(ValueError):
            orient([(0,0,0),(1,0,0),(0,1,0)], [(0,1,2)]*4)

    def test_installation_planes(self):
        for mount, good in [('ground',(0,.5,0)), ('wall',(0,.5,-.5)), ('ceiling',(0,-.5,0))]:
            with self.subTest(mount=mount):
                kit, obj = stand()
                obj.mount = mount
                obj.box(good, (1,1,1), 'a')
                self.assertEqual(kit.manifest(4096)['assets'][0]['size'], [1,1,1])
                obj.box((0,0,0), (2,2,2), 'a')
                with self.assertRaises(ValueError):
                    kit.manifest(4096)

    def test_unknown_material_and_placement(self):
        kit, obj = stand()
        obj.box((0,.5,0),(1,1,1),'unknown')
        with self.assertRaisesRegex(ValueError, 'swatches'):
            kit.manifest(1024)
        kit, obj = stand()
        obj.box((0,.5,0),(1,1,1),'a')
        kit.cluster('Pair', 'Pair', [place('Other')])
        with self.assertRaisesRegex(ValueError, 'placement'):
            kit.manifest(1024)

    def test_names_and_scale(self):
        kit, _ = stand()
        for key in ['stand','../item','C:/a','NUL','LPT3','a b']:
            with self.assertRaises(ValueError):
                kit.prop(key,key,'Frame')
        for scale in [0,-1,float('nan'),float('inf')]:
            with self.assertRaises(ValueError):
                place('Stand', scale=scale)


if __name__ == '__main__':
    unittest.main()
