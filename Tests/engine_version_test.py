import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Tools"))
from check_engine_version import check


class EngineVersionTest(unittest.TestCase):
    def test_version_check(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            version_file = root / "Engine/Build/Build.version"
            version_file.parent.mkdir(parents=True)
            project = ROOT / "FazendaCerrado.uproject"
            for minor, patch in ((9, 0), (9, 1)):
                version_file.write_text(json.dumps(dict(MajorVersion=5, MinorVersion=minor, PatchVersion=patch)))
                self.assertEqual(check(root, project), f"5.9.{patch}")
            version_file.write_text(json.dumps(dict(MajorVersion=5, MinorVersion=5, PatchVersion=0)))
            with self.assertRaises(ValueError):
                check(root, project)
            version_file.unlink()
            with self.assertRaises(FileNotFoundError):
                check(root, project)

    def test_project_and_packaging_defaults_match(self):
        version = json.loads((ROOT / "FazendaCerrado.uproject").read_text())["EngineAssociation"]
        self.assertEqual(version, "5.9")
        self.assertIn(f"UE_{version}", (ROOT / "Tools/Package-Windows.ps1").read_text())
        self.assertIn(f"unreal-{version}", (ROOT / ".github/workflows/unreal-windows.yml").read_text())


if __name__ == "__main__":
    unittest.main()
