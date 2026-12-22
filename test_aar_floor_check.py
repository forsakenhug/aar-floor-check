import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

SCRIPT = Path(__file__).with_name("aar_floor_check.py")


class FloorCheck(unittest.TestCase):
    def check(self, child, expected=34, include=True):
        with tempfile.TemporaryDirectory() as tmp:
            artifact = Path(tmp) / "fixture.aar"
            with ZipFile(artifact, "w") as archive:
                if include:
                    archive.writestr("AndroidManifest.xml",
                        '<manifest xmlns:a="http://schemas.android.com/apk/res/android">'
                        + child + '</manifest>')
                archive.writestr("jni/arm64-v8a/readme.txt", "Not executable.")
            return subprocess.run([sys.executable, str(SCRIPT), str(artifact),
                                   "--expected", str(expected)], capture_output=True, text=True)

    def test_missing_floor(self):
        result = self.check("")
        self.assertEqual(result.returncode, 1)
        self.assertIn("not declared; expected API 34", result.stderr)

    def test_exact_numeric_floor(self):
        self.assertEqual(self.check('<uses-sdk a:minSdkVersion="34"/>').returncode, 0)

    def test_target_sdk_is_not_min_sdk(self):
        self.assertEqual(self.check('<uses-sdk a:targetSdkVersion="34"/>').returncode, 1)

    def test_different_floors(self):
        for value in (33, 35):
            self.assertEqual(self.check(f'<uses-sdk a:minSdkVersion="{value}"/>').returncode, 1)

    def test_codename_is_not_an_api_number(self):
        self.assertEqual(self.check('<uses-sdk a:minSdkVersion="Preview"/>').returncode, 2)

    def test_missing_manifest_member(self):
        self.assertEqual(self.check("", include=False).returncode, 2)

    def test_duplicate_uses_sdk(self):
        self.assertEqual(self.check("<uses-sdk/><uses-sdk/>").returncode, 2)


if __name__ == "__main__":
    unittest.main()
