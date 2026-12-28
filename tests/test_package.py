import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_skill_zip  # noqa: E402


class PackageTests(unittest.TestCase):
    def test_version_and_changelogs_match_package(self):
        manifest = dict(
            line.split(": ", 1)
            for line in (ROOT / "plugin.yaml").read_text(encoding="utf-8").splitlines()
        )
        version = manifest["version"]
        root_changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        skill_changelog = (ROOT / manifest["skill_dir"] / "references/changelog.md").read_text(encoding="utf-8")
        self.assertEqual(root_changelog, skill_changelog)
        self.assertRegex(root_changelog, rf"(?m)^## {re.escape(version)} - \d{{4}}-\d{{2}}-\d{{2}}$")

        with tempfile.TemporaryDirectory() as dist, patch.object(build_skill_zip, "DIST", dist):
            build_skill_zip.main()
            with zipfile.ZipFile(Path(dist) / "skill.zip") as archive:
                skill = archive.read("SKILL.md").decode("utf-8")
                changelog = archive.read("references/changelog.md").decode("utf-8")
        self.assertRegex(skill, rf"(?m)^Plugin version: {re.escape(version)}$")
        self.assertEqual(changelog, root_changelog)


if __name__ == "__main__":
    unittest.main()
