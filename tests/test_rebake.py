"""Transfer paint and tangent-space normals to UV0 without crossing island borders."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prop-maker"/"scripts"))
try:
    import numpy as np
except ImportError:
    np = None
else:
    import rebake


@unittest.skipIf(np is None, "Use Blender's NumPy for texture tests")
class TransferTests(unittest.TestCase):
    def test_two_triangles_fill_a_quad_and_rotate_tangent_space(self):
        # +U in the new mapping points up in the old mapping, +V points left.
        source = np.zeros((8,8,10),np.uint8)
        source[:] = [17,34,51,204,128,230,210,99,70,44]
        source[:,:,0] = np.arange(8)
        source[:,:,1] = np.arange(8)[:,None]
        dest = np.zeros_like(source)
        mask = np.zeros((8,8),bool)
        corners = np.array([[0,0],[1,0],[1,1],[0,1]],float)
        old = np.stack([1-corners[:,1],corners[:,0]],axis=1)
        rotation = np.tile([0.,1.,-1.,0.],(3,1))
        for indices in ([0,1,2],[2,3,0]):
            rebake.triangle(source,dest,mask,old[indices],corners[indices],rotation)
        self.assertTrue(mask.all())
        np.testing.assert_array_equal(dest[:,:,0], source[:,:,1])
        np.testing.assert_array_equal(dest[:,:,1], 7-source[:,:,0])
        np.testing.assert_array_equal(dest[:,:,6:], source[:,:,6:])
        np.testing.assert_allclose(dest[3,3,3:6], [128,51,230],atol=1)

    def test_padding_stops_at_neighbors_and_texture_edges(self):
        tex = np.zeros((9,9,10),np.uint8)
        occupied = np.zeros((9,9),bool)
        tex[0,0] = 44
        tex[0,3] = 92
        occupied[0,0] = occupied[0,3] = True
        rebake.bleed(tex,occupied,2)
        self.assertEqual(int(tex[0,0,0]),44)
        self.assertEqual(int(tex[1,1,0]),44)
        self.assertEqual(int(tex[0,2,0]),92)
        self.assertEqual(int(tex[0,3,0]),92)
        self.assertEqual(int(tex[-1,0,0]),0)
        self.assertEqual(int(tex[0,-1,0]),0)
        self.assertEqual(int(tex[3,0,0]),0)


if __name__ == "__main__":
    unittest.main()
