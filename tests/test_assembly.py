"""An arbitrary object split must not turn intersecting blocks into a valid rigid prop."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "prop-maker"
sys.path[:0] = [str(ROOT/"scripts"), str(ROOT/"assets")]

from geometry import Kit, X, Z, ZERO
from catalog import _prepare
from surface import check_edges


def example():
    kit = Kit("study", "Study", unwrap=True)
    kit.palette("Metal", {"steel": dict(color="#AABBCC")})
    p = kit.prop("Housing", "Housing", "Metal")
    p.box((0, .5, 0), (2, 1, 1), "steel")
    return kit, p


class AssemblyTests(unittest.TestCase):
    def test_individually_closed_fins_do_not_make_a_valid_body(self):
        kit, p = example()
        for i in range(4):
            p.part(f"Rib{i}", (i*.2, 1, 0)).box(ZERO, (.06, .3, .9), "steel")
        with self.assertRaisesRegex(ValueError, "Housing/Rib0.*joint"):
            kit.manifest(1024)

    def test_joint_axis_pivot_and_mesh_instances(self):
        kit, p = example()
        first = p.part("Rotor", (1.2, .5, 0), joint=("rotate", (3,0,0)))
        first.rod((-.1,0,0), (.1,0,0), .25, "steel")
        p.part("Other", (-1.2, .5, 0), like=first)
        p.part("Piston", (0, 1.5, 0), joint=("slide", Z)).box(ZERO, (.4,.4,.4), "steel")
        row = kit.manifest(1024)["assets"][0]
        self.assertNotIn("joint", row["topology"]["Body"])
        self.assertEqual(row["pivots"]["Other"], [-1.2,.5,0])
        self.assertEqual(row["topology"]["Other"]["sharedWith"], "Rotor")
        for name in ("Rotor", "Other"):
            self.assertEqual(row["topology"][name]["joint"], {"type":"rotate", "axis":list(X)})
        self.assertEqual(row["topology"]["Piston"]["joint"]["type"], "slide")

    def test_bad_joints(self):
        for joint in (("fixed", X), ("rotate", ZERO), ("slide", (0,1)), "fin", ("rotate", (0,1,float("nan")))):
            with self.subTest(joint=joint), self.assertRaises(ValueError):
                kit, p = example()
                p.part("Trim", (2,2,2), joint=joint).box(ZERO, (1,1,1), "steel")
                kit.manifest(1024)

    def test_catalog_identifies_the_only_moving_group(self):
        kit,p = example()
        p.part("Head", (0,2,0), joint="ball").box(ZERO,(.1,.2,.3),"steel")
        topo = _prepare(ROOT,kit.manifest(2048))["models"][0]["topology"]
        self.assertEqual(topo["Head"]["joint"], {"type": "ball"})
        self.assertNotIn("joint", topo["Body"])

    def test_overlap_even_if_parts_have_valid_joints_and_different_pivots(self):
        for x in (0, .75, 1.499):
            kit, p = example()
            part = p.part("Lid", (x, 1.25, 0), joint=("slide", X))
            part.box(ZERO, (1, .5, 1), "steel")
            with self.subTest(x=x), self.assertRaisesRegex(ValueError, "overlapping edges.*Body.*Lid"):
                kit.manifest(1024)

    def test_sharing_a_mesh_does_not_skip_checks_at_another_pivot(self):
        kit, p = example()
        rotor = p.part("A", (2,.5,0), joint=("rotate", X))
        rotor.box(ZERO, (.2,.2,.2), "steel")
        p.part("B", rotor.pivot, like=rotor)
        with self.assertRaisesRegex(ValueError, "overlapping edges.*A.*B"):
            kit.manifest(1024)

    def test_real_clearance_and_single_corner_contact(self):
        for pivot in ((0,1.25001,0), (1.5,1.25,1)):
            kit, p = example()
            p.part("Door", pivot, joint=("rotate", Z)).box(ZERO, (1,.5,1), "steel")
            kit.manifest(1024)

    def test_reversed_diagonal_overlap_and_projection_only(self):
        face = [(0,1,2)]
        base = ("Body", [(0,0,0),(3,6,-3),(0,7,1)], face)
        lip = [(4,8,-4),(2,4,-2),(5,7,0)]
        with self.assertRaisesRegex(ValueError, "overlapping edges"):
            check_edges([base,("Lip",lip,face)])
        check_edges([base,("Lip",[(x,y,z+.01) for x,y,z in lip],face)])

    def test_backtracking_and_t_junction_inside_one_manifold(self):
        # A box with one upper corner moved onto an edge. The face indices still
        # describe a closed manifold with distinct positions.
        for index, message in ((4, "overlapping edges"), (7, "T-junction")):
            kit, p = example()
            p.verts[index] = (-1, .4, -.5)
            with self.subTest(index=index), self.assertRaisesRegex(ValueError, message):
                kit.manifest(1024)


if __name__ == "__main__":
    unittest.main()
