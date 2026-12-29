"""Blender 4.5+ background tests of native meshes and evaluated modifiers."""
from pathlib import Path
import sys
import tempfile
import unittest
import warnings

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"prop-maker"/"scripts"))
import atlas
from check_blend import audit
import make
import portraits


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

    def test_opening_probe_is_optional_and_respects_the_leaf_transform(self):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(1.4,0,0))
        leaf = bpy.context.object
        leaf.name = "Leaf"
        leaf.scale = (1,.06,1)
        leaf.rotation_euler.z = 1.5707963267948966
        self.check(["Leaf"])  # A decorative panel may have a solid backing.
        def probe(depth):
            audit(bpy.context.scene.objects, "Block", ["Leaf"], openings=[("Leaf","Y",depth)])
        probe(.25)
        with self.assertRaisesRegex(ValueError, "Leaf.*9/9.*Block"):
            probe(.6)
        leaf.location.y = 2
        probe(.6)

    def test_opening_must_identify_a_moving_part_and_a_positive_depth(self):
        bpy.ops.mesh.primitive_cube_add(size=.5, location=(2,0,0))
        bpy.context.object.name = "Door"
        for opening in (("Panel","Y",.5),("Block","Y",.5),("Door","Q",.5),("Door","X",0)):
            with self.subTest(opening=opening), self.assertRaises(ValueError):
                audit(bpy.context.scene.objects, "Block", ["Door"], openings=[opening])

    def test_swing_uses_pivot_and_intermediate_angles_without_mutating_the_leaf(self):
        # The body sits north-east of the pivot. Both ends are clear.
        self.body.scale = (.11,.11,.11)
        self.body.location = (1,1,0)
        bpy.ops.mesh.primitive_cube_add(size=2)
        leaf = bpy.context.object
        leaf.name = "Gate"
        for v in leaf.data.vertices:
            v.co.x += 1
        leaf.scale = (1,.04,.5)
        def swing(axis,degrees):
            audit(bpy.context.scene.objects,"Block",["Gate"],swings=[("Gate",axis,degrees)])
        swing("Z",-90)
        with self.assertRaisesRegex(ValueError,"Gate.*Block.*degrees"):
            swing("Z",90)
        for axis,angle in (("Q",45),("X",0),("Z",361),("Y",float("nan"))):
            with self.assertRaises(ValueError):
                swing(axis,angle)
        self.assertEqual(tuple(leaf.rotation_euler),(0.,0.,0.))
        self.assertAlmostEqual(leaf.scale.y,.04)

    def test_all_broken_parts_and_missing_textures_are_reported_together(self):
        self.body.modifiers.new("Unjoined", "ARRAY").count = 5
        bpy.ops.mesh.primitive_cube_add(size=.5, location=(0,4,0))
        door = bpy.context.object
        door.name = "Door"
        door.modifiers.new("Boards", "ARRAY").count = 3
        material = bpy.data.materials.new("Paint")
        if bpy.app.version < (5, 0, 0):
            material.use_nodes = True
        image = bpy.data.images.new("UnpackedImage", width=8, height=8)
        image.source = "FILE"
        image.filepath = "//missing/Panel_Color.png"
        material.node_tree.nodes.new("ShaderNodeTexImage").image = image
        door.data.materials.append(material)
        with self.assertRaises(ValueError) as caught:
            self.check(["Door"])
        for text in ("Block: 5", "Door: 3", "Panel_Color.png"):
            self.assertIn(text, str(caught.exception))

    def test_material_and_backdrop_setup_emit_no_deprecation_warnings(self):
        make.bpy = bpy
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Textures").mkdir()
            atlas.write_packed("Check", np.full((8, 8, 10), 128, np.uint8), root)
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always", DeprecationWarning)
                material = make.pbr("Check", root / "Textures")
                portraits.panel((0, 0, 0), (0, 0, 1), 2, "Floor")
        deprecations = [str(w.message) for w in caught if issubclass(w.category, DeprecationWarning)]
        self.assertEqual(deprecations, [])
        self.assertIsNotNone(material.node_tree)


suite = unittest.defaultTestLoader.loadTestsFromTestCase(NativeTests)
if not unittest.TextTestRunner().run(suite).wasSuccessful():
    raise RuntimeError("Native topology checks failed")
