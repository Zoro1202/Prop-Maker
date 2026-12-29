"""Blender 4.5 background tests of native meshes and evaluated modifiers."""
from pathlib import Path
import sys
import unittest

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prop-maker"/"scripts"))
from check_blend import audit


class NativeTests(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.mesh.primitive_cube_add()
        self.body = bpy.context.object
        self.body.name = "Block"

    def check(self, moving=()):
        audit(bpy.context.scene.objects, "Block", moving)

    def test_only_named_parts_are_separate(self):
        self.check()
        bpy.ops.mesh.primitive_cube_add(size=.5, location=(2,0,0))
        bpy.context.object.name = "Lid"
        with self.assertRaisesRegex(ValueError, "Lid"):
            self.check()
        self.check(["Lid"])
        with self.assertRaisesRegex(ValueError, "Handle"):
            self.check(["Handle"])

    def test_one_object_can_still_contain_multiple_shells(self):
        modifier = self.body.modifiers.new("Stack", "ARRAY")
        modifier.count = 5
        modifier.relative_offset_displace = (0,0,1.1)
        with self.assertRaisesRegex(ValueError, "5 .*shell"):
            self.check()
        self.assertEqual(len(self.body.data.vertices), 8)
        self.assertEqual(len(self.body.modifiers), 1)

    def test_placed_instances_use_assembled_coordinates(self):
        copy = self.body.copy()
        copy.name = "Lid"
        bpy.context.scene.collection.objects.link(copy)
        copy.location.z = 2.1
        self.check(["Lid"])
        copy.location.z = 2
        with self.assertRaisesRegex(ValueError, "overlapping edges"):
            self.check(["Lid"])

    def test_loose_geometry(self):
        mesh = self.body.data
        mesh.vertices.add(1)
        mesh.vertices[-1].co = (.2,.3,.4)
        mesh.update()
        with self.assertRaisesRegex(ValueError, "isolated vertex"):
            self.check()


suite = unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)
if not unittest.TextTestRunner().run(suite).wasSuccessful():
    raise RuntimeError("Native topology checks failed")
