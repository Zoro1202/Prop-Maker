"""A pattern must keep its boundaries and cost when a recipe changes size."""
from collections import Counter
from math import hypot, tau
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]/"prop-maker"
sys.path[:0] = [str(ROOT/"scripts"), str(ROOT/"assets")]
from geometry import Part, Y
from surface import Surface, check_edges
from patterns import ArchedOpening, fin_stack, panel_profile, roof_courses, transition_2to1, wound_lead
import access_cover
import canopy
import portal
import sash


class PatternTests(unittest.TestCase):
    def test_discovery_from_a_read_only_install(self):
        cmd = [sys.executable, "-B", "-I", "-S", ROOT/"scripts/patterns.py"]
        listing = subprocess.check_output(cmd+["--list"], text=True)
        for name in ("fin_stack", "transition_2to1", "roof_courses", "ArchedOpening",
                     "panel_profile", "wound_lead"):
            self.assertIn(name,listing)
        detail = subprocess.check_output(cmd+["--show","fin_stack"],text=True)
        self.assertIn("pitch",detail)
        self.assertIn("flat_six.py",detail)

    def test_gallery_runs_offline_and_preserves_existing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp)/"mesh examples.html"
            command = [sys.executable,"-I","-S","-B",ROOT/"scripts/patterns.py","--gallery",page]
            subprocess.run(command,check=True,capture_output=True,cwd=tmp)
            src = page.read_text(encoding="utf-8")
            for value in ("ArchedOpening","fin_stack","wound_lead","panel_profile",
                          "transition_2to1","roof_courses","<canvas","Content-Security-Policy",
                          "from boxer_six import build","from flat_six import build","#boxer-six"):
                self.assertIn(value,src)
            self.assertNotIn(str(ROOT),src)
            self.assertNotIn("<script src",src)
            page.write_text("Keep me",encoding="utf-8")
            self.assertNotEqual(subprocess.run(command,capture_output=True,cwd=tmp).returncode,0)
            self.assertEqual(page.read_text(encoding="utf-8"),"Keep me")

    def test_proportions_and_an_open_passage_without_leaf(self):
        for w, h, d in ((.82,1.65,.2), (1.56,2.12,.39)):
            arch = ArchedOpening(clear_width=w, spring_height=h, wall_depth=d,
                                 wall_width=2.4*w, wall_height=h+w)
            kit = portal.build(arch,leaf_name=None)
            row, = kit.manifest(2048)["assets"]
            self.assertEqual(row["parts"],["Body"])
            self.assertEqual(row["size"],[round(2.4*w,6),round(h+w,6),round(d+.065*w/1.16,6)])
            kit = portal.build(arch)
            self.assertEqual(kit.manifest(2048)["assets"][0]["triangles"],564)
            leaf = kit.props["Portal"].parts[1]
            self.assertAlmostEqual(leaf.pivot[0],-.555*w/1.16)
            self.assertAlmostEqual(leaf.pivot[2],-d/2-.021*w/1.16)
            self.assertEqual(leaf.joint["axis"],list(Y))

    def test_impossible_envelope_rejected_before_drawing(self):
        for kw in (dict(wall_width=1.4),dict(wall_height=2.35),dict(wall_depth=0),
                   dict(clear_width=float("nan")),dict(spring_height=.12)):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                ArchedOpening(**kw)

    def test_repeated_fins_are_one_open_profile_until_the_caller_caps_it(self):
        core = [(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)]
        outer = [(2*x,y,2*z) for x,y,z in core]
        for n in (1,3,8):
            s = Surface()
            root = s.loop(core)
            s.face(root,"cap")
            end = fin_stack(s,root,outer,Y,count=n,lead=.3,pitch=.5,thickness=.12,
                            core="root",shoulder="deck",edge="tip")
            self.assertEqual(len(s.verts),4+16*n)
            self.assertEqual(len(s.faces),1+16*n)
            self.assertEqual(s.mats.count("tip"),4*n)
            self.assertAlmostEqual(s.verts[end[0]][1],.42+.5*(n-1))
            # Continue before capping to avoid a coplanar shoulder and cap.
            cap = s.loop((x,n*.5+.2,z) for x,y,z in core)
            s.bridge(end,cap,"root")
            s.face(cap,"cap")
            p = s.finish(Part("Test"))
            self.assertEqual(p.components,1)
            check_edges([(p.name,p.verts,p.faces)])

    def test_bad_parameters_do_not_leave_partial_fins(self):
        s = Surface()
        root = s.loop([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)])
        outer = [(2*x,y,2*z) for x,y,z in s.verts]
        default = dict(count=3, lead=.2, pitch=.5, thickness=.1, core="a",shoulder="b",edge="c")
        for change in (dict(thickness=.5), dict(count=0), dict(lead=-1), dict(pitch=float("inf")),
                       dict(cuts=()),dict(cuts=(4,)),dict(cuts=(.5,))):
            with self.assertRaises(ValueError):
                fin_stack(s,root,outer,Y,**{**default,**change})
        for wrong in (outer[:-1],s.verts,outer[::-1],[(x,y+1,z) for x,y,z in outer],
                      [(x*.2,y,z*.2) for x,y,z in outer]):
            with self.assertRaises(ValueError):
                fin_stack(s,root,wrong,Y,**default)
        self.assertEqual((len(s.verts),s.faces,s.seams),(4,[],set()))

    def test_rectangular_stack_splits_uv_at_each_corner_without_new_positions(self):
        def sample(cuts):
            s = Surface()
            root = s.loop([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)])
            outer = [(2*x,y,2*z) for x,y,z in s.verts]
            fin_stack(s,root,outer,Y,count=5,lead=.2,pitch=.5,thickness=.1,
                      core="core",shoulder="fin",edge="edge",cuts=cuts)
            return s
        default,single = sample(None),sample((0,))
        self.assertEqual((default.verts,default.faces),(single.verts,single.faces))
        self.assertEqual(default.seams,sample((0,1,2,3)).seams)
        self.assertEqual(len(default.seams)-len(single.seams),5*4*3)

    def test_transition_only_uses_existing_indices(self):
        s = Surface()
        a = s.loop([(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)])
        b = s.loop([(-1,-1,0),(0,-1,0),(1,-1,0),(1,0,0),
                    (1,1,0),(0,1,0),(-1,1,0),(-1,0,0)])
        with self.assertRaises(ValueError):
            transition_2to1(s,a,b[:-1],"flange")
        with self.assertRaises(ValueError):
            transition_2to1(s,a,b[2:]+b[:2],"flange")
        self.assertEqual(s.faces,[])
        transition_2to1(s,a,b,"flange")
        self.assertEqual(len(s.verts),12)
        self.assertEqual(Counter(map(len,s.faces)),{3:4,4:4})
        self.assertEqual(len(s.seams),8)

    def test_panel_follows_its_own_plane_and_shares_the_rim(self):
        s = Surface()
        rim = s.loop([(0,0,0),(0,0,2),(0,1,2),(0,1,0)])
        for steps in ([],[(.5,0,"a")],[(.1,.02,"b"),(.1,.02,"c")],
                      [(.1,0,"a"),(.05,.2,"b")],[(0,.2,"a"),(0,.1,"b")]):
            with self.assertRaises(ValueError):
                panel_profile(s,rim,(1,0,0),steps)
        with self.assertRaises(ValueError):
            panel_profile(s,rim,Y,[(.05,.2,"a")])
        self.assertEqual(len(s.verts),4)
        end = panel_profile(s,rim,(1,0,0),[(.05,.02,"trim"),(.05,-.1,"reveal")])
        self.assertEqual(s.verts[end[0]],(-.1,.05,.05))
        self.assertEqual(len(s.verts),12)
        self.assertEqual(len(s.faces),8)
        self.assertTrue(set(rim).issubset({i for f in s.faces[:4] for i in f}))

    def test_two_recesses_share_one_wall(self):
        for width in (1.0,1.7,2.4):
            kit = sash.build(width=width)
            row, = kit.manifest(2048)["assets"]
            self.assertEqual(row["parts"],["Body"])
            p = kit.props["Sash"]
            self.assertEqual(p.components,1)
            self.assertEqual(p.mats.count("pane"),2)
            self.assertLess(row["triangles"],250)

    def test_cover_continues_through_three_patterns_with_no_extra_shells(self):
        for count in (1,5,9):
            kit = access_cover.build(count=count)
            p = kit.props["AccessCover"]
            row, = kit.manifest(1024)["assets"]
            self.assertEqual((p.components,p.patches),(1,0))
            self.assertEqual(row["size"],[.306,.226,round(.023+.010*count,6)])
            self.assertEqual(row["vertices"],44+16*count)
            self.assertEqual(row["triangles"],84+32*count)
            self.assertEqual(row["normalDetails"],["meter"])

    def test_winding_advances_one_pitch_and_releases_tangentially(self):
        for n in (12,20,28):
            kw = dict(radius=.24,cable_radius=.01,start=2*tau,end=0,rear=.04,
                      front=.11,stations=n,tail=.15)
            path = wound_lead(**kw)
            self.assertEqual(len(path),2*n+1)
            self.assertAlmostEqual(path[-2][2]-path[-2-n][2],.035)
            x,y,z,_,_ = path[-2]
            a,b,c,_,_ = path[-1]
            self.assertAlmostEqual(hypot(a-x,b-y),.15)
            self.assertAlmostEqual(x*(a-x)+y*(b-y),0)
            self.assertGreater(c,z)
            for bad in (dict(front=.075),dict(stations=7),dict(start=-2),dict(tail=0)):
                with self.assertRaises(ValueError):
                    wound_lead(**{**kw,**bad})

    def test_partial_winding_checks_the_free_tail_against_the_inlet(self):
        kw = dict(radius=.183,cable_radius=.018,start=tau-.1,end=0,rear=.08,
                  front=.09,stations=20,tail=.106)
        with self.assertRaisesRegex(ValueError,"tail"):
            wound_lead(**kw)
        self.assertTrue(wound_lead(**{**kw,"front":.135}))
        self.assertTrue(wound_lead(**{**kw,"start":tau/2}))

    def test_roof_cost_scales_only_with_courses(self):
        for rows in (1,5,12):
            kit = canopy.build(rows=rows)
            p = kit.props["Canopy"]
            row, = kit.manifest(2048)["assets"]
            self.assertEqual(p.components,1)
            self.assertEqual(len(p.verts),6*rows+2)
            self.assertEqual(row["triangles"],12*rows)
            self.assertEqual(sum(m in ("tileA","tileB") for m in p.mats),rows)
            self.assertEqual(set(row["normalDetails"]),{"tileA","tileB"} if rows>1 else {"tileA"})
            self.assertTrue(p.seams)

    def test_roof_can_continue_into_a_parent_wall(self):
        s = Surface()
        kw = dict(width=3,run=1.2,rise=.6,rows=4,lip=.012,thickness=.13,
                  tiles=("a","b"),edge="edge",soffit="wood")
        for change in (dict(rows=0),dict(lip=.14),dict(rise=.02),dict(tiles=())):
            with self.assertRaises(ValueError):
                roof_courses(s,**{**kw,**change})
        rim = roof_courses(s,**kw,open_back=True)
        self.assertEqual(len(rim),4)
        self.assertTrue(all(s.verts[v][2]==0 for v in rim))
        back = s.loop((s.verts[v][0],s.verts[v][1],.2) for v in rim)
        s.bridge(rim,back,"bar")
        s.face(back,"end")
        s.finish(Part("Extended"))


if __name__=="__main__":
    unittest.main()
