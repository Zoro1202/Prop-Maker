"""Offline catalog language, authored labels and format-1 compatibility."""
import copy
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "prop-maker"
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "assets")]
import catalog
import printshop


def payload(page):
    match = re.search(r'<script type="application/json" id="payload">(.*?)</script>', page)
    return json.loads(match[1])


class CatalogLanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample = printshop.build().manifest(1024)

    def test_default_printshop_is_english_and_offline(self):
        self.assertEqual(self.sample["title"], "Print studio props")
        for row in self.sample["assets"] + self.sample["clusters"]:
            self.assertTrue(row["label"])
            self.assertNotIn("ko", row)
        with tempfile.TemporaryDirectory() as tmp:
            page = catalog.write(tmp, self.sample).read_text(encoding="utf-8")
        self.assertNotRegex(page, r"[\uac00-\ud7af]")
        self.assertNotIn("{{", page)
        self.assertNotIn("<script src", page)
        for text in ('<html lang="en">', 'aria-label="Close"', 'placeholder="Search by name, ID or part"',
                     "en-US", "Source vertices", "All groups", "Dimension diagram"):
            self.assertIn(text, page)
        data = payload(page)
        self.assertEqual(data["models"][0]["label"], "Type cart")
        self.assertEqual(data["models"][0]["group"], "Transport")
        self.assertEqual(data["layouts"][0]["label"], "Print studio corner")

    def test_catalog_cli_selects_korean_without_changing_the_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "Manifest.json"
            manifest.write_text(json.dumps(self.sample), encoding="utf-8")
            command = [sys.executable, "-B", "-I", "-S", ROOT / "scripts/catalog.py", tmp]
            subprocess.run([*command, "--lang", "ko"], cwd=tmp, capture_output=True, check=True)
            page = (Path(tmp) / "index.html").read_text(encoding="utf-8")
            self.assertNotIn("{{", page)
            for text in ('<html lang="ko">', 'aria-label="닫기"', "ko-KR", "원본 정점", "전체 그룹"):
                self.assertIn(text, page)
            data = payload(page)
            self.assertEqual(data["title"], "인쇄 공방 소품")
            self.assertEqual(data["models"][0]["label"], "활자 운반 카트")
            self.assertEqual(data["models"][0]["group"], "운반")
            self.assertEqual(data["layouts"][0]["label"], "공방 한쪽")
            for row in data["models"]:
                self.assertRegex(row["label"], r"[\uac00-\ud7af]")
                self.assertRegex(row["group"], r"[\uac00-\ud7af]")
            subprocess.run(command, cwd=tmp, capture_output=True, check=True)
            page = (Path(tmp) / "index.html").read_text(encoding="utf-8")
            self.assertNotRegex(page, r"[\uac00-\ud7af]")
            self.assertEqual(json.loads(manifest.read_text(encoding="utf-8")), self.sample)

    def test_new_legacy_and_missing_labels_for_models_and_layouts(self):
        manifest = copy.deepcopy(self.sample)
        for row in (manifest["assets"][0], manifest["clusters"][0]):
            row["ko"] = "기존 이름"
            row["label"] = "Custom </script> & name"
        with tempfile.TemporaryDirectory() as tmp:
            for expected in ("Custom </script> & name", "기존 이름", None):
                page = catalog.write(tmp, manifest).read_text(encoding="utf-8")
                self.assertNotIn("Custom </script>", page)
                data = payload(page)
                for row in (data["models"][0], data["layouts"][0]):
                    self.assertEqual(row["label"], expected or row["id"])
                for row in (manifest["assets"][0], manifest["clusters"][0]):
                    row.pop("label" if "label" in row else "ko", None)

    def test_korean_catalog_preserves_authored_text(self):
        manifest = copy.deepcopy(self.sample)
        manifest["slug"] = "custom"
        manifest["assets"][1]["label"] = "{{Part}}"
        manifest["clusters"][0]["label"] = "My layout"
        with tempfile.TemporaryDirectory() as tmp:
            page = catalog.write(tmp, manifest, language="ko").read_text(encoding="utf-8")
        data = payload(page)
        self.assertEqual(data["title"], "Print studio props")
        self.assertEqual(data["models"][0]["label"], "Type cart")
        self.assertEqual(data["models"][0]["group"], "Transport")
        self.assertEqual(data["models"][1]["label"], "{{Part}}")
        self.assertEqual(data["layouts"][0]["label"], "My layout")

    def test_make_accepts_catalog_language_and_rejects_unknown_values(self):
        command = [sys.executable, "-B", "-I", "-S", ROOT / "scripts/make.py", "--validate-only", "--lang"]
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([*command, "ko"], cwd=tmp, capture_output=True, check=True)
            self.assertEqual(subprocess.run([*command, "invalid"], cwd=tmp, capture_output=True).returncode, 2)
            with self.assertRaises(ValueError):
                catalog.write(tmp, self.sample, language="invalid")


if __name__ == "__main__":
    unittest.main()
