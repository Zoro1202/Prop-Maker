"""Public archive, local install and language navigation checks."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "dist/prop-maker.zip"
SKILL = ROOT / "prop-maker"


def install(project, *targets):
    return subprocess.run([sys.executable, "-I", "-S", "-B", ROOT/"install.py",
                           *targets, "--project", project], cwd=project, capture_output=True)


class DistributionTests(unittest.TestCase):
    def test_default_agent_instructions_are_in_english(self):
        instructions = [SKILL/"SKILL.md", SKILL/"agents/openai.yaml",
                        *sorted((SKILL/"references").glob("*.md"))]
        for path in instructions:
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"[가-힣ぁ-んァ-ン一-鿿]", text), path.name)
        with ZipFile(ARCHIVE) as archive:
            self.assertIn("prop-maker/assets/catalog_ko.json", archive.namelist())

    def test_license_travels_with_the_skill(self):
        notice = (ROOT/"LICENSE").read_bytes()
        self.assertTrue(notice.startswith(b"MIT License\n"))
        self.assertEqual((SKILL/"LICENSE").read_bytes(), notice)
        with ZipFile(ARCHIVE) as archive:
            self.assertEqual(archive.read("prop-maker/LICENSE"), notice)
            header = archive.read("prop-maker/SKILL.md").decode("utf-8").split("---\n", 2)[1]
            self.assertIn("license: MIT", header.splitlines())

    def test_archive_is_one_current_runnable_skill(self):
        sources = {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in SKILL.rglob("*")
                   if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith(".")}
        with ZipFile(ARCHIVE) as z, tempfile.TemporaryDirectory() as tmp:
            self.assertCountEqual(z.namelist(), sources)
            for name, data in sources.items():
                self.assertEqual(z.read(name), data, name)
            z.extractall(tmp)
            entry = Path(tmp)/"prop-maker"
            text = (entry/"SKILL.md").read_text(encoding="utf-8")
            header = text.split("---\n", 2)[1]
            self.assertIn("name: "+entry.name, header.splitlines())
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if "://" not in link:
                    self.assertTrue((entry/link).is_file(), link)
            result = subprocess.run([sys.executable, "-I", "-S", "-B", entry/"scripts/make.py",
                                     "--validate-only"], cwd=tmp, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            reel = result.stdout.decode().split("CordReel ", 1)[1].splitlines()[1]
            self.assertIn("668 source vertices", reel)
            self.assertIn("1332 triangles", reel)

    def test_project_install_and_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)/"my project"
            folder.mkdir()
            targets = ["claude","shared","copilot","cursor"]
            result = install(folder,*targets)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in (".claude",".agents",".github",".cursor"):
                path = folder/name/"skills/prop-maker"
                self.assertEqual((path/"SKILL.md").read_bytes(), (SKILL/"SKILL.md").read_bytes())
                self.assertEqual((path/"LICENSE").read_bytes(), (ROOT/"LICENSE").read_bytes())
                self.assertTrue((path/"scripts/draft_obj.py").is_file())
            self.assertEqual(install(folder,*targets).returncode, 0)
            entry = folder/".claude/skills/prop-maker/SKILL.md"
            entry.write_text("My copy", encoding="utf-8")
            self.assertNotEqual(install(folder,"claude").returncode, 0)
            self.assertEqual(entry.read_text(encoding="utf-8"), "My copy")

    def test_readme_navigation_and_commands(self):
        gallery = "https://zoro1202.github.io/Prop-Maker/"

        def read(path):
            content = path.read_text(encoding="utf-8")
            links = re.findall(r"\]\(([^)]+)\)", content)
            locale = path.name.split(".")[1] if path.name != "README.md" else "en"
            localized = gallery if locale == "en" else gallery + "?lang=" + locale
            self.assertEqual(links.count(localized), 2, path.name)
            self.assertIn("docs/demo.gif", links)
            self.assertIn("https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip", links)
            for target in links:
                if "://" not in target:
                    self.assertTrue((ROOT/target).is_file(), target)
            shared = [gallery if link == localized else link for link in links]
            return shared, re.findall(r"```sh\n(.*?)```", content, re.S)

        baseline = read(ROOT/"README.md")
        for path in ROOT.glob("README.*.md"):
            self.assertIn(path.name, baseline[0])
            self.assertEqual(read(path), baseline, path.name)


if __name__ == "__main__":
    unittest.main()
