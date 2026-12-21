# /// script
# requires-python = ">=3.14"
# dependencies = []
# ///

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK_REPO = Path(__file__).resolve().with_name("check_repo.py")

SKILL_VALID = """---
name: demo
description: 示例技能
---

# Demo
"""

SCRIPT_VALID = """#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = []
# ///

print("ok")
"""


class CheckRepoTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.write(".ruff.toml", 'target-version = "py314"\n')
        self.write("README.md", "- [demo](./utility/demo)\n")
        self.write("utility/demo/SKILL.md", SKILL_VALID)
        self.write("utility/demo/scripts/run.py", SCRIPT_VALID)
        os.chmod(self.root / "utility/demo/scripts/run.py", 0o755)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, content: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def run_check(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CHECK_REPO), "--root", str(self.root)], capture_output=True, text=True, check=False
        )

    def assert_fails(self, needle: str) -> None:
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(needle, result.stderr)

    def test_valid_repo_passes(self) -> None:
        self.write("utility/demo/SKILL.md", "---\nname: demo\ndescription: >-\n  折叠说明\n---\n\n# Demo\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_skill_name_must_match_directory(self) -> None:
        self.write("utility/demo/SKILL.md", SKILL_VALID.replace("name: demo", "name: other"))
        self.assert_fails("name 必须与目录名 demo 一致")

    def test_description_required(self) -> None:
        self.write("utility/demo/SKILL.md", SKILL_VALID.replace("description: 示例技能", "description: ''"))
        self.assert_fails("缺少 description")

    def test_readme_missing_link_fails(self) -> None:
        self.write("README.md", "")
        self.assert_fails("缺少技能链接 ./utility/demo")

    def test_readme_dangling_link_fails(self) -> None:
        self.write("README.md", "- [demo](./utility/demo)\n- [ghost](./utility/ghost)\n")
        self.assert_fails("链接指向不存在的技能 ./utility/ghost")

    def test_archive_requires_internal_metadata(self) -> None:
        self.write(".archive/old/SKILL.md", SKILL_VALID.replace("name: demo", "name: old"))
        self.assert_fails("metadata.internal: true")
        self.write(".archive/old/SKILL.md", "---\nname: old\ndescription: 旧技能\nmetadata:\n  internal: true\n---\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_script_requires_pep723_block(self) -> None:
        self.write("utility/demo/scripts/raw.py", "print('x')\n")
        self.assert_fails("缺少 PEP 723")

    def test_script_requires_python_matches_ruff_target(self) -> None:
        self.write(
            "utility/demo/scripts/old.py", '# /// script\n# requires-python = ">=3.12"\n# dependencies = []\n# ///\n'
        )
        self.assert_fails("requires-python 基线 3.12 与 .ruff.toml target-version 不一致")

    def test_prerelease_baseline_is_accepted(self) -> None:
        self.write(
            "utility/demo/scripts/pre.py",
            '# /// script\n# requires-python = ">=3.14.0rc1"\n# dependencies = []\n# ///\n',
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_ruff_target_must_stay_on_baseline(self) -> None:
        self.write(".ruff.toml", 'target-version = "py312"\n')
        self.assert_fails(".ruff.toml: target-version 必须是 py314")

    def test_executable_script_requires_shebang(self) -> None:
        self.write(
            "utility/demo/scripts/tool.py", '# /// script\n# requires-python = ">=3.14"\n# dependencies = []\n# ///\n'
        )
        os.chmod(self.root / "utility/demo/scripts/tool.py", 0o755)
        self.assert_fails("可执行脚本缺少 shebang")

    def test_non_executable_script_skips_shebang(self) -> None:
        self.write(
            "utility/demo/scripts/lib.py", '# /// script\n# requires-python = ">=3.14"\n# dependencies = []\n# ///\n'
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_wrong_shebang_fails_even_with_valid_metadata(self) -> None:
        self.write(
            "utility/demo/scripts/tool.py",
            '#!/usr/bin/env python3\n# /// script\n# requires-python = ">=3.14"\n# dependencies = []\n# ///\n',
        )
        os.chmod(self.root / "utility/demo/scripts/tool.py", 0o755)
        self.assert_fails("shebang 必须是")

    def test_pyproject_is_forbidden(self) -> None:
        self.write("pyproject.toml", '[project]\nname = "x"\n')
        self.assert_fails("禁止添加 pyproject.toml")

    def test_archive_scripts_are_exempt(self) -> None:
        self.write(".archive/old/SKILL.md", "---\nname: old\ndescription: 旧技能\nmetadata:\n  internal: true\n---\n")
        self.write(".archive/old/scripts/legacy.py", "print('legacy')\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_special_skill_and_script_names_are_checked(self) -> None:
        self.write("utility/demo.v2/SKILL.md", SKILL_VALID.replace("name: demo", "name: demo.v2"))
        self.write("README.md", "- [demo](./utility/demo)\n- [demo.v2](./utility/demo.v2)\n")
        self.write("utility/demo/scripts/带 空格.py", "print('x')\n")
        self.assert_fails("utility/demo/scripts/带 空格.py: 顶部缺少 PEP 723")


if __name__ == "__main__":
    unittest.main()
