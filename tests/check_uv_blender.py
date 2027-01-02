"""Run with Blender in background mode to check the packed UVs, including defaults."""
from math import cos, sin, tau
from pathlib import Path
import sys
import unittest

import bmesh
import bpy
from bpy_extras.mesh_utils import mesh_linked_uv_islands
from mathutils import Vector
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"prop-maker"/"scripts"))
import make
import rebake
import seam_uv
from geometry import Part

make.bmesh, make.bpy, make.Vector = bmesh, bpy, Vector


def prism(n):
    part = Part("Prism")
    vertices = [(.2*cos(i*tau/n), .2*sin(i*tau/n), z) for z in (0, 1) for i in range(n)]
    sides = [(i, (i+1)%n, n+(i+1)%n, n+i) for i in range(n)]
    part.mesh(vertices, sides+[tuple(range(n)), tuple(range(n, 2*n))], "paint")
    return part


class UnwrapTests(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def unfold(self, part, size=1024):
        tiles = {mat: (4,4,size-8,size-8) for mat in part.mats}
        mesh = make.create_mesh(part.name, part, None, tiles, size)
        seam_uv.unfold([mesh], size)
        report = seam_uv.inspect([mesh])[mesh]
        self.assertEqual(len(mesh.vertices), len(part.verts))
        return report, mesh

    def test_prism_has_one_open_side_strip_and_two_caps(self):
        # Low-sided profiles used to split at every facet. Rounder ones had no opening.
        for n in (8, 12):
            with self.subTest(sides=n):
                report, mesh = self.unfold(prism(n))
                seams = {e.key for e in mesh.edges if e.use_seam}
                self.assertEqual(report["uvIslands"], 3)
                self.assertEqual(sum(a < n <= b for a,b in seams), 1)
                self.assertEqual(len(seams), 2*n+1)

    def test_rotated_chamfered_panel_keeps_bevels_with_their_faces(self):
        for centre, bevel in (((0,.5,0),.012), ((2,2,2),.002)):
            with self.subTest(bevel=bevel):
                part = Part("Plate")
                part.box(centre, (1,.36,.07), "paint", b=bevel, rot=(17,44,13))
                report, _ = self.unfold(part)
                self.assertEqual(report["uvIslands"], 3)
                self.assertGreater(report["uvArea"], .5)

    def test_long_box_opens_at_the_lower_back_edge(self):
        for angle in (0,180):
            part = Part("Panel")
            part.box((0,0,0), (2,1,.25), "paint", rot=(angle,0,0))
            _, mesh = self.unfold(part)
            cuts = [e.key for e in mesh.edges if e.use_seam
                    and part.verts[e.key[0]][0] != part.verts[e.key[1]][0]]
            self.assertEqual(len(cuts), 1)
            np.testing.assert_allclose([part.verts[i][1:] for i in cuts[0]], [(-.5,.125)]*2)

    def test_cube_strips_do_not_force_the_caps_to_quarter_scale(self):
        part = Part("Cube")
        part.box((0,0,0), (1,1,1), "paint")
        report, _ = self.unfold(part)
        self.assertLess(report["uvIslands"], 6)
        self.assertGreater(report["uvArea"], .5)

    def test_user_cuts_take_precedence_over_prism_defaults(self):
        part = prism(4)
        part.seam(range(4), closed=True)
        part.seam(range(4,8), closed=True)
        part.seam([1,5])
        part.seam([3,7])
        report, mesh = self.unfold(part)
        self.assertEqual(report["uvIslands"], 4)
        self.assertEqual({e.key for e in mesh.edges if e.use_seam}, part.seams)

    def test_engine_details_have_room_for_filtered_texels(self):
        import boxer_six
        import flat_six
        for recipe, key, size in ((flat_six, "FlatSix", 1024), (boxer_six, "BoxerSix", 4096)):
            with self.subTest(engine=key):
                _, mesh = self.unfold(recipe.build().props[key], size)
                uv = seam_uv.coords(mesh, "UVMap")*size
                for island in mesh_linked_uv_islands(mesh):
                    loops = [i for f in island for i in mesh.polygons[f].loop_indices]
                    self.assertGreaterEqual(min(np.ptp(uv[loops],axis=0)), 4, island[:5])

    def bake_square(self, source, bottom=0., top=1.):
        mesh = bpy.data.meshes.new("Square")
        mesh.from_pydata([(0,0,0),(1,0,0),(1,1,0),(0,1,0)], [], [(0,1,2),(0,2,3)])
        mesh.update()
        mesh.uv_layers.new(name="Source")
        mesh.uv_layers.new(name="UVMap")
        old, new = mesh.uv_layers["Source"], mesh.uv_layers["UVMap"]
        for face in mesh.polygons:
            for i in face.loop_indices:
                x,y,_ = mesh.vertices[mesh.loops[i].vertex_index].co
                old.data[i].uv = (.125+.5*face.index+.25*x, .25+.5*y)
                new.data[i].uv = (x, bottom+(top-bottom)*y)
        mesh.calc_loop_triangles()
        baked = rebake.transfer(iter([mesh]), source)
        self.assertEqual(list(mesh.uv_layers.keys()), ["UVMap"])
        return baked

    def test_subpixel_strip_survives_even_when_no_texel_centre_lands_inside(self):
        source = np.empty((16,16,10), np.uint8)
        source[:] = [20,40,60,128,128,255,80,100,120,140]
        baked = self.bake_square(source, 7/16, 7.35/16)
        np.testing.assert_array_equal(baked[8], source[8])

    def test_diagonal_material_edge_blends_coverage_and_keeps_unit_normals(self):
        source = np.empty((96,96,10), np.uint8)
        source[:,:48] = [0,40,255,204,128,230,80,0,120,140]
        source[:,48:] = [255,40,0,51,128,230,80,240,120,100]
        baked = self.bake_square(source)
        for y in (1,32,63,64,94):
            x = 95-y
            self.assertEqual(baked[y,x-1,7], 240)
            self.assertEqual(baked[y,x+1,7], 0)
            # Half intensity in linear light encodes as 188 in sRGB.
            np.testing.assert_allclose(baked[y,x], [188,40,188,128,128,255,80,120,120,120], atol=1)


suite = unittest.defaultTestLoader.loadTestsFromTestCase(UnwrapTests)
if not unittest.TextTestRunner().run(suite).wasSuccessful():
    raise RuntimeError("UV checks failed")
