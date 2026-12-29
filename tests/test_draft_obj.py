"""Exercise the draft exporter without Blender, NumPy or an installed package."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "prop-maker"
sys.path[:0] = [str(ROOT/"scripts"), str(ROOT/"assets")]
import printshop


def draft(*args):
    return subprocess.run([sys.executable, "-I", "-S", "-B", ROOT/"scripts/make.py",
                           "--draft-obj", *args], capture_output=True)


class DraftTests(unittest.TestCase):
    def test_editable_reel_and_assembled_cart(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)/"shape study"
            result = draft("--out", out)
            self.assertEqual(result.returncode, 0, result.stderr)
            kit = printshop.build()
            self.assertEqual({p.name for p in out.iterdir()},
                             {key+ext for key in kit.props for ext in (".obj", ".mtl")})
            for key in ("CordReel", "TypeCart"):
                prop = kit.props[key]
                rows = [line.split() for line in (out/(key+".obj")).read_text().splitlines() if line]
                self.assertIn(["mtllib", key+".mtl"], rows)
                mtl = (out/(key+".mtl")).read_text().splitlines()
                self.assertEqual({r[1] for r in rows if r[0]=="usemtl"},
                                 {r.split()[1] for r in mtl if r.startswith("newmtl ")})
                self.assertEqual([r[1] for r in rows if r[0]=="o"],
                                 [key if len(prop.parts)==1 else key+"_"+p.name for p in prop.parts])
                positions = [tuple(map(float,r[1:])) for r in rows if r[0]=="v"]
                faces = [tuple(map(int,r[1:])) for r in rows if r[0]=="f"]
                base, start = 0, 0
                for part in prop.parts:
                    for i, vert in enumerate(part.verts):
                        for j in range(3):
                            self.assertAlmostEqual(positions[base+i][j], vert[j]+part.pivot[j])
                    self.assertEqual(faces[start:start+len(part.faces)],
                                     [tuple(base+1+k for k in f) for f in part.faces])
                    start += len(part.faces)
                    base += len(part.verts)
                self.assertEqual((len(positions),len(faces)), (base,start))
                self.assertEqual({r[1] for r in rows if r[0]=="s"}, {"1","off"})

    def test_recipe_colors_and_failed_publish(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            recipe = root/"test recipe.py"
            source = """from geometry import Kit
def build():
    kit = Kit('test', 'Test')
    name = '../red\\nmtllib extra.mtl'
    kit.palette('Paint', {name: dict(color='#FF0000')})
    kit.prop('Cube','Cube','Paint').box((0,.5,0),(1,1,1),name)
    return kit
"""
            recipe.write_text(source)
            result = draft("--recipe", recipe, "--out", root/"ok")
            self.assertEqual(result.returncode, 0, result.stderr)
            lines = (root/"ok/Cube.mtl").read_text().splitlines()
            self.assertEqual([list(map(float,r.split()[1:])) for r in lines if r.startswith("Kd ")],
                             [[1.,0.,0.]])
            self.assertNotIn("mtllib extra.mtl", (root/"ok/Cube.obj").read_text())
            recipe.write_text(source.replace("#FF0000", "bad"))
            self.assertNotEqual(draft("--recipe",recipe,"--out",root/"bad").returncode, 0)
            self.assertEqual(set(root.iterdir()), {recipe,root/"ok"})

    def test_no_mixed_mode_or_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            marker = root/"note"
            marker.write_text("preserve")
            self.assertEqual(draft("--validate-only","--out",root/"new").returncode, 2)
            self.assertEqual(draft().returncode, 2)
            self.assertNotEqual(draft("--out", root).returncode, 0)
            self.assertEqual(list(root.iterdir()), [marker])
            self.assertEqual(marker.read_text(), "preserve")

    def test_plain_python_explains_full_export_requirement(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"no-blender"
            result = subprocess.run([sys.executable, "-I", "-S", "-B", ROOT/"scripts/make.py",
                                     "--out", path], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"--draft-obj", result.stderr)
            self.assertFalse(path.exists())
