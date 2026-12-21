# /// script
# requires-python = ">=3.14"
# dependencies = []
# ///

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SKILL_SHEBANG = "#!/usr/bin/env -S uv run --script"
BASELINE_PYTHON = (3, 14)
IGNORED_PARTS = {".git", ".archive", ".venv"}


def _ignored(path: Path, root: Path) -> bool:
    return any(part in IGNORED_PARTS for part in path.relative_to(root).parts)


def _scalar(raw: str) -> str:
    value = raw.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def _parse_frontmatter(text: str) -> dict[str, object]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return {}
    fields: dict[str, object] = {}
    i = 1
    while i < end:
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):(.*)$", line)
        if not match:
            i += 1
            continue
        key, raw = match.group(1), match.group(2).strip()
        if key == "metadata":
            nested: dict[str, str] = {}
            i += 1
            while i < end and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                nested_match = re.match(r"^\s+([A-Za-z0-9_-]+):(.*)$", lines[i])
                if nested_match:
                    nested[nested_match.group(1)] = _scalar(nested_match.group(2))
                i += 1
            fields[key] = nested
            continue
        if raw in {">", ">-", "|", "|-", ">+", "|+"}:
            block: list[str] = []
            i += 1
            while i < end and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                if lines[i].strip():
                    block.append(lines[i].strip())
                i += 1
            fields[key] = " ".join(block)
            continue
        fields[key] = _scalar(raw)
        i += 1
    return fields


def _check_skill_md(skill_md: Path, expected_name: str, archive: bool) -> list[str]:
    rel = skill_md.parent.as_posix()
    problems: list[str] = []
    frontmatter = _parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    if frontmatter.get("name") != expected_name:
        problems.append(f"{rel}/SKILL.md: frontmatter name 必须与目录名 {expected_name} 一致")
    if not str(frontmatter.get("description") or "").strip():
        problems.append(f"{rel}/SKILL.md: 缺少 description")
    if archive:
        metadata = frontmatter.get("metadata")
        if not isinstance(metadata, dict) or metadata.get("internal") != "true":
            problems.append(f"{rel}/SKILL.md: 存档技能必须带 metadata.internal: true")
    return problems


def _check_active_skills(root: Path) -> tuple[list[str], dict[str, Path]]:
    problems: list[str] = []
    skills: dict[str, Path] = {}
    for skill_md in sorted(root.glob("*/*/SKILL.md")):
        category = skill_md.parents[1].name
        if category.startswith("."):
            continue
        name = skill_md.parent.name
        rel = f"{category}/{name}"
        skills[rel] = skill_md
        problems.extend(_check_skill_md(skill_md, name, archive=False))
    return problems, skills


def _check_archive(root: Path) -> list[str]:
    problems: list[str] = []
    archive = root / ".archive"
    if not archive.is_dir():
        return problems
    for entry in sorted(archive.iterdir()):
        if not entry.is_dir() or entry.name.startswith("."):
            continue
        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            problems.append(f".archive/{entry.name}: 缺少 SKILL.md")
            continue
        problems.extend(_check_skill_md(skill_md, entry.name, archive=True))
    return problems


def _check_readme(root: Path, skills: dict[str, Path]) -> list[str]:
    problems: list[str] = []
    readme = root / "README.md"
    if not readme.is_file():
        return ["缺少 README.md"]
    categories = {rel.split("/", 1)[0] for rel in skills}
    links: set[str] = set()
    for match in re.finditer(r"\]\(\./([^)\s]+)\)", readme.read_text(encoding="utf-8")):
        target = match.group(1).split("#", 1)[0].rstrip("/")
        parts = target.split("/")
        if len(parts) == 2 and parts[0] in categories:
            links.add(target)
    for rel in sorted(set(skills) - links):
        problems.append(f"README.md: 缺少技能链接 ./{rel}")
    for rel in sorted(links - set(skills)):
        problems.append(f"README.md: 链接指向不存在的技能 ./{rel}")
    return problems


def _ruff_target(root: Path) -> tuple[tuple[int, int] | None, list[str]]:
    ruff = root / ".ruff.toml"
    if not ruff.is_file():
        return None, ["缺少 .ruff.toml"]
    match = re.search(r'(?m)^\s*target-version\s*=\s*["\']py(\d)(\d+)["\']\s*$', ruff.read_text(encoding="utf-8"))
    if not match:
        return None, [".ruff.toml: 缺少 target-version"]
    target = (int(match.group(1)), int(match.group(2)))
    if target != BASELINE_PYTHON:
        return target, [f".ruff.toml: target-version 必须是 py{BASELINE_PYTHON[0]}{BASELINE_PYTHON[1]}"]
    return target, []


def _check_script(path: Path, root: Path, ruff_target: tuple[int, int]) -> list[str]:
    rel = path.relative_to(root).as_posix()
    problems: list[str] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    executable = bool(path.stat().st_mode & 0o111)
    index = 0
    if lines and lines[0].startswith("#!"):
        if executable and lines[0].strip() != SKILL_SHEBANG:
            problems.append(f"{rel}: 可执行脚本的 shebang 必须是 {SKILL_SHEBANG}")
        index = 1
    elif executable:
        problems.append(f"{rel}: 可执行脚本缺少 shebang {SKILL_SHEBANG}")
    if index >= len(lines) or lines[index].strip() != "# /// script":
        problems.append(f"{rel}: 顶部缺少 PEP 723 的 `# /// script` 块")
        return problems
    end = next((i for i in range(index + 1, len(lines)) if lines[i].strip() == "# ///"), None)
    if end is None:
        problems.append(f"{rel}: PEP 723 块未闭合")
        return problems
    spec = None
    for line in lines[index + 1 : end]:
        match = re.match(r'^#\s*requires-python\s*=\s*["\']([^"\']+)["\']\s*$', line.strip())
        if match:
            spec = match.group(1)
            break
    if spec is None:
        problems.append(f"{rel}: PEP 723 块缺少 requires-python")
        return problems
    version = re.fullmatch(r">=\s*(\d+)\.(\d+)(?:\..*)?", spec.strip())
    if not version:
        problems.append(f"{rel}: requires-python 必须是 >= 下限，当前为 {spec}")
        return problems
    script_python = (int(version.group(1)), int(version.group(2)))
    if script_python != ruff_target:
        problems.append(
            f"{rel}: requires-python 基线 {script_python[0]}.{script_python[1]} 与 .ruff.toml target-version 不一致"
        )
    return problems


def _check_python(root: Path) -> list[str]:
    problems: list[str] = []
    for path in sorted(root.rglob("pyproject.toml")):
        if not _ignored(path, root):
            problems.append(f"{path.relative_to(root).as_posix()}: 本仓库禁止添加 pyproject.toml")
    target, target_problems = _ruff_target(root)
    problems.extend(target_problems)
    ruff_target = target or BASELINE_PYTHON
    for path in sorted(root.rglob("scripts/*.py")):
        if _ignored(path, root):
            continue
        problems.extend(_check_script(path, root, ruff_target))
    return problems


def check_repo(root: Path) -> list[str]:
    problems, skills = _check_active_skills(root)
    problems.extend(_check_archive(root))
    problems.extend(_check_readme(root, skills))
    problems.extend(_check_python(root))
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="检查技能仓库的机械不变量")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    root = args.root.resolve()
    problems = check_repo(root)
    if problems:
        for problem in problems:
            print(f"check_repo: {problem}", file=sys.stderr)
        return 1
    print("check_repo: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
