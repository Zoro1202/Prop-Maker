"""Pixel checks use the NumPy shipped with Blender. Geometry tests need no packages."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prop-maker" / "scripts"))
try:
    import numpy as np
except ImportError:
    np = None
else:
    import atlas
    from atlas import _Surface, _settings


@unittest.skipIf(np is None, "Run with Blender's Python or NumPy for pixel checks")
class ReliefTests(unittest.TestCase):
    def tile(self, n, details, **overrides):
        specs = dict(kind="paint", color="#284852", span=(.4,.2), details=details)
        specs.update(overrides)
        return _Surface("plate", _settings("plate", specs), n, n, 37)

    def test_groove_normals_have_correct_sign_and_constant_slope(self):
        # PNG rows go down. A groove faces down above its centre and up below.
        for n in (257, 1025):
            d = [dict(kind="line", along="u", offset=0, width=.05, height=-.004)]
            p, q = self.tile(n, d), self.tile(n, [])
            first, last = (n-1)*7//16, (n-1)*9//16
            delta = []
            for i in (first, last):
                def slope(tile):
                    normal = tile.sample(i, i+1)[0,:,3:6].astype(float) / 127.5 - 1
                    self.assertLess(np.max(np.abs(np.linalg.norm(normal, axis=1) - 1)), .008)
                    return normal[:,:2]/normal[:,2:]
                diff = slope(p) - slope(q)
                self.assertLess(abs(np.mean(diff[:,0])), .002)
                delta.append(np.mean(diff[:,1]))
            np.testing.assert_allclose(delta, [-.004*np.pi/.05, .004*np.pi/.05], atol=.003)

    def test_mask_is_local_and_stable_across_work_bands(self):
        d = [dict(kind="screw", center=(.05,0), radius=.022, height=.002,
                  angle=30, color="#D7E3EF", metal=.8)]
        n = 193
        s = self.tile(n, d)
        actual = s.sample(0, n)
        np.testing.assert_array_equal(actual, np.concatenate([s.sample(0,96),s.sample(96,192),s.sample(192,n)]))
        basic = self.tile(n, []).sample(0, n)
        np.testing.assert_array_equal(actual[:,:90], basic[:,:90])
        self.assertGreater(int(actual[86,120,8]), 185)
        self.assertTrue(np.any(actual[:,:,3:6] != basic[:,:,3:6]))
        plain = self.tile(n, d, relief=0).sample(0,n)
        self.assertTrue(np.all(plain[:,:,3:6] == [128,128,255]))
        np.testing.assert_array_equal(plain[:,:,:3], actual[:,:,:3])

    def test_recessed_circle_is_round_even_on_a_rectangular_face(self):
        d = [dict(kind="ring", radius=.06, width=.012, height=-.0015)]
        s = self.tile(201, d).sample(0,201)
        basic = self.tile(201, []).sample(0,201)
        self.assertLess(int(s[100,130,6]), 190)
        self.assertLess(int(s[40,100,6]), 190)
        np.testing.assert_array_equal(s[100,100], basic[100,100])

    def test_strip_uses_physical_aspect(self):
        d = [dict(kind="strip", size=(.22,.03), height=.001, color="#D0E0F0")]
        pixels = self.tile(201, d).sample(0,201)
        self.assertGreater(int(pixels[100,150,0]), 150)
        self.assertLess(int(pixels[100,160,0]), 100)
        self.assertLess(int(pixels[120,100,0]), 100)

    def test_external_normal_keeps_its_original_slope_and_clean_pixels(self):
        n = 257
        tile = np.empty((n,n,10), np.uint8)
        tile[:] = [82,89,96,167,128,249,255,133,199,13]
        raw = tile.copy()
        detail = dict(kind="line", along="u", width=.05, height=-.004)
        cfg = _settings("trim", dict(color="#405461", span=(.4,.2), details=[detail]))
        atlas._overlay_swatch(tile, cfg)
        np.testing.assert_array_equal(tile[:70], raw[:70])
        np.testing.assert_array_equal(tile[:,:,9], raw[:,:,9])
        pixel = tile[112,128,3:6].astype(float)-127.5
        self.assertAlmostEqual(pixel[0]/pixel[2], (167-127.5)/(249-127.5), delta=.008)
        self.assertAlmostEqual(pixel[1]/pixel[2], -.004*np.pi/.05, delta=.012)


if __name__ == "__main__":
    unittest.main()
