#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = []
# ///
"""管理本地 GitHub 参考库。

子命令：
  sync       抓取全部仓库：浅副本先补史，有上游的做当前分支快进（默认）
  clone      按 属主/仓库名 浅克隆一个仓库到参考库
  ensure     给出本地副本路径：缺则浅克隆，--fresh 时先补史并快进
  path       只查本地副本路径，不联网
  unshallow  补全指定仓库（或全部浅副本）的历史，不刷新代码
  list       按上次更新时间列出各仓库，标注浅副本与命名问题
  rename     把裸名目录规范为 属主@仓库名
  prune      按 obelisk 会话索引清理最近 N 天未使用的副本（默认干跑）

参考库根目录取环境变量 LOCAL_GITHUB_ROOT，默认 ~/github。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import NamedTuple
from urllib.parse import quote

ROOT = Path(os.environ.get("LOCAL_GITHUB_ROOT") or Path.home() / "github").expanduser()
_use_color = sys.stdout.isatty()


def _c(code: str, s: str) -> str:
    return f"\033[{code}m{s}\033[0m" if _use_color else s


def green(s: str) -> str:
    return _c("32", s)


def yellow(s: str) -> str:
    return _c("33", s)


def red(s: str) -> str:
    return _c("31", s)


def dim(s: str) -> str:
    return _c("2", s)


def run(cmd: list[str]) -> tuple[int, str, str]:
    p = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return p.returncode, p.stdout, p.stderr


def last_line(text: str) -> str:
    lines = text.strip().splitlines()
    return lines[-1] if lines else ""


def parse_origin(url: str) -> tuple[str, str] | None:
    m = re.search(r"github\.com[:/]([^/]+)/(.+?)(?:\.git)?/?$", url.strip())
    if not m:
        return None
    return m.group(1), m.group(2)


def list_repos() -> list[Path]:
    if not ROOT.exists():
        return []
    return sorted(d for d in ROOT.iterdir() if d.is_dir() and (d / ".git").exists())


def origin_of(d: Path) -> tuple[str, str] | None:
    rc, out, _ = run(["git", "-C", str(d), "remote", "get-url", "origin"])
    if rc != 0:
        return None
    return parse_origin(out)


def find_repo(owner: str, repo: str) -> Path | None:
    """按 属主@仓库 找本地副本，大小写不敏感。"""
    wanted = f"{owner}@{repo}".lower()
    for d in list_repos():
        if d.name.lower() == wanted:
            return d
    return None


def naming_warn(d: Path) -> list[str]:
    origin = origin_of(d)
    if not origin:
        return ["无 origin 或非 GitHub 仓库"]
    expected = f"{origin[0]}@{origin[1]}"
    if d.name.lower() == expected.lower():
        return []
    return [f"命名不规范，应为 {expected}"]


def run_stream(cmd: list[str]) -> tuple[int, str]:
    """运行 git 并把 stderr 直通终端，让 git 自己画进度。返回 (退出码, stdout)。"""
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=None, text=True, check=False)
    return p.returncode, p.stdout


def is_shallow(d: Path) -> bool:
    _, out, _ = run(["git", "-C", str(d), "rev-parse", "--is-shallow-repository"])
    return out.strip() == "true"


def deepen_cmd(d: Path) -> list[str]:
    """补史命令：当前分支 + 全部 tag 的完整历史。"""
    return ["git", "-C", str(d), "fetch", "--unshallow", "--tags", "--prune", "origin"]


def deepen(d: Path, *, stream: bool = False) -> str | None:
    """把浅副本补成完整历史（当前分支 + 全部 tag）。返回失败原因，成功返回 None。

    失败不阻断刷新：调用方退化回普通抓取。``stream`` 让 git 自己向终端画进度，
    此时错误已经由 git 直接输出，只回一句可打印的原因。
    """
    if stream:
        rc, _ = run_stream(deepen_cmd(d))
        return None if rc == 0 else "git 已报错"
    rc, _, err = run(deepen_cmd(d))
    return None if rc == 0 else last_line(err) or "未知错误"


class Refresh(NamedTuple):
    """一次刷新的结果：状态、说明、警告，以及本次是否补了史。"""

    status: str
    note: str
    warns: list[str]
    deepened: bool = False


def refresh(d: Path, *, unshallow: bool = True) -> Refresh:
    """补史（浅副本）、抓取、在不冲突时快进当前分支。"""
    warns = naming_warn(d)
    notes: list[str] = []
    deepened = False

    if unshallow and is_shallow(d):
        failure = deepen(d)
        if failure is None:
            notes.append("已补史")
            deepened = True
        else:
            notes.append(f"补史失败：{failure}")

    if not deepened:
        rc, _, err = run(["git", "-C", str(d), "fetch", "--prune", "origin"])
        if rc != 0:
            return Refresh("失败", join_notes([*notes, last_line(err) or "fetch 失败"]), warns)

    _, branch, _ = run(["git", "-C", str(d), "branch", "--show-current"])
    if not branch.strip():
        return Refresh("跳过", join_notes([*notes, "分离 HEAD"]), warns, deepened)

    rc, _, _ = run(["git", "-C", str(d), "rev-parse", "--abbrev-ref", "@{upstream}"])
    if rc != 0:
        return Refresh("跳过", join_notes([*notes, "无上游"]), warns, deepened)

    _, before, _ = run(["git", "-C", str(d), "rev-parse", "HEAD"])
    rc, _, err = run(["git", "-C", str(d), "merge", "--ff-only"])
    if rc != 0:
        _, ahead, _ = run(["git", "-C", str(d), "rev-list", "--count", "@{upstream}..HEAD"])
        ahead = ahead.strip()
        if ahead and ahead != "0":
            reason = f"本地领先 {ahead} 个提交，未快进"
        elif "would be overwritten" in err:
            reason = "本地改动挡住更新"
        else:
            reason = last_line(err) or "无法快进"
        return Refresh("跳过", join_notes([*notes, reason]), warns, deepened)
    _, after, _ = run(["git", "-C", str(d), "rev-parse", "HEAD"])

    if before.strip() == after.strip():
        return Refresh("已最新", join_notes(notes), warns, deepened)
    return Refresh("已更新", join_notes([f"{before.strip()[:8]} → {after.strip()[:8]}", *notes]), warns, deepened)


def join_notes(parts: list[str]) -> str:
    return "；".join(x for x in parts if x)


class Progress:
    """终端单行进度：原地刷新已完成数，收尾时清掉这一行。"""

    def __init__(self, total: int) -> None:
        self.total = total
        self.done = 0
        self.width = 0

    def tick(self, name: str) -> None:
        self.done += 1
        line = f"同步 {self.done}/{self.total}：{name}"
        pad = max(0, self.width - len(line))
        sys.stderr.write("\r" + line + " " * pad)
        sys.stderr.flush()
        self.width = max(self.width, len(line))

    def clear(self) -> None:
        if self.width:
            sys.stderr.write("\r" + " " * self.width + "\r")
            sys.stderr.flush()


def cmd_sync(keep_shallow: bool) -> int:
    repos = list_repos()
    if not repos:
        print("参考库为空")
        return 0
    progress = Progress(len(repos)) if sys.stderr.isatty() else None
    results: list[tuple[Path, Refresh]] = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = {ex.submit(refresh, d, unshallow=not keep_shallow): d for d in repos}
        for fut in as_completed(futures):
            d = futures[fut]
            results.append((d, fut.result()))
            if progress:
                progress.tick(d.name)
    if progress:
        progress.clear()
    rows = sorted((d.name, *r) for d, r in results)
    width = max(len(r[0]) for r in rows)
    counts: dict[str, int] = {}
    deepened = 0
    for name, status, note, warns, was_deepened in rows:
        counts[status] = counts.get(status, 0) + 1
        if was_deepened:
            deepened += 1
        styled = {"已更新": green(status), "已最新": dim(status), "失败": red(status)}.get(status, yellow(status))
        line = f"{name.ljust(width)}  {styled}"
        detail = join_notes([note, *warns])
        if detail:
            line += f"  {detail}"
        print(line)
    summary = "  ".join(f"{k}:{counts[k]}" for k in ("已更新", "已最新", "跳过", "失败") if k in counts)
    if deepened:
        summary += f"  补史:{deepened}"
    print(summary)
    return 0


def parse_spec(spec: str) -> tuple[str, str] | None:
    origin = parse_origin(spec)
    if origin:
        return origin
    if "@" in spec:
        owner, _, repo = spec.partition("@")
    elif "/" in spec:
        owner, _, repo = spec.partition("/")
    else:
        return None
    repo = repo.removesuffix(".git")
    if not owner or not repo:
        return None
    return owner, repo


def canonical_spec(owner: str, repo: str) -> tuple[str, str, list[str]]:
    """用 gh 取 GitHub 上的规范大小写；取不到时沿用输入。"""
    gh = shutil.which("gh")
    if not gh:
        return owner, repo, ["未找到 gh，沿用输入大小写"]
    rc, out, _ = run([gh, "api", f"repos/{owner}/{repo}", "--jq", ".full_name"])
    if rc == 0 and "/" in out:
        full_owner, full_repo = out.strip().split("/", 1)
        return full_owner, full_repo, []
    return owner, repo, ["gh 取规范大小写失败，沿用输入大小写"]


class CloneError(Exception):
    """克隆失败，消息可直接展示给用户。"""


def clone_repo(owner: str, repo: str) -> tuple[Path, bool, list[str]]:
    """克隆到参考库。返回 (目录, 是否新建, 提示)。已存在时直接返回现有目录。"""
    owner, repo, notes = canonical_spec(owner, repo)
    existing = find_repo(owner, repo)
    if existing:
        return existing, False, notes

    ROOT.mkdir(parents=True, exist_ok=True)
    target = ROOT / f"{owner}@{repo}"
    if target.exists():
        raise CloneError(f"目录已存在但不是仓库：{target}")

    gh = shutil.which("gh")
    if gh:
        rc, _, _ = run([gh, "repo", "clone", f"{owner}/{repo}", str(target), "--", "--depth", "1", "--no-tags"])
        if rc == 0:
            return target, True, notes
        notes.append("gh repo clone 失败，退回 git clone")

    rc, _, err = run(
        ["git", "clone", "--depth", "1", "--no-tags", f"https://github.com/{owner}/{repo}.git", str(target)]
    )
    if rc != 0:
        raise CloneError(last_line(err) or "未知错误")
    return target, True, notes


def parse_or_fail(spec: str) -> tuple[str, str] | None:
    parsed = parse_spec(spec)
    if not parsed:
        print(red(f"无法解析仓库：{spec}（请用 属主/仓库名）"), file=sys.stderr)
    return parsed


def cmd_clone(spec: str) -> int:
    parsed = parse_or_fail(spec)
    if not parsed:
        return 2
    try:
        target, created, notes = clone_repo(*parsed)
    except CloneError as e:
        print(red(f"克隆失败：{e}"))
        return 1
    for note in notes:
        print(yellow(note), file=sys.stderr)
    print(green(f"已克隆：{target}") if created else f"已存在：{target}")
    return 0


def cmd_ensure(spec: str, fresh: bool) -> int:
    """缺则克隆、有则给出路径。stdout 只有路径，诊断走 stderr。"""
    parsed = parse_or_fail(spec)
    if not parsed:
        return 2
    owner, repo = parsed
    notes: list[str] = []
    target = find_repo(owner, repo)
    if target is None:
        try:
            target, _, notes = clone_repo(owner, repo)
        except CloneError as e:
            print(red(f"克隆失败：{e}"), file=sys.stderr)
            return 1
    elif fresh:
        status, note, warns, _ = refresh(target)
        if status != "已最新":
            notes = [f"{status}：{note}" if note else status, *warns]
    for note in notes:
        print(yellow(note), file=sys.stderr)
    print(target)
    return 0


def cmd_path(spec: str) -> int:
    parsed = parse_or_fail(spec)
    if not parsed:
        return 2
    target = find_repo(*parsed)
    if target is None:
        print(red(f"参考库没有 {parsed[0]}/{parsed[1]}：{ROOT}"), file=sys.stderr)
        return 1
    print(target)
    return 0


def cmd_unshallow(specs: list[str], all_: bool) -> int:
    """补全浅副本的历史（当前分支 + 全部 tag），不刷新代码。"""
    if all_:
        targets = [d for d in list_repos() if is_shallow(d)]
        if not targets:
            print("没有浅副本")
            return 0
    else:
        if not specs:
            print(red("用法：unshallow <仓库>... 或 unshallow --all"), file=sys.stderr)
            return 2
        targets = []
        for spec in specs:
            parsed = parse_or_fail(spec)
            if not parsed:
                return 2
            target = find_repo(*parsed)
            if target is None:
                print(red(f"参考库没有 {parsed[0]}/{parsed[1]}：{ROOT}"), file=sys.stderr)
                return 1
            targets.append(target)

    failed = 0
    for d in targets:
        if not is_shallow(d):
            print(dim(f"{d.name} 已是全量"))
            continue
        print(f"补全 {d.name} 的历史…", file=sys.stderr)
        if deepen(d, stream=True) is not None:
            print(red(f"{d.name} 补史失败"), file=sys.stderr)
            failed += 1
            continue
        _, count, _ = run(["git", "-C", str(d), "rev-list", "--count", "HEAD"])
        print(f"{d.name}  已补史（{count.strip()} 个提交）")
    return 1 if failed else 0


def last_update(d: Path) -> float | None:
    """上次抓取或克隆时间：fetch 写 .git/FETCH_HEAD，clone 只写 .git/packed-refs。"""
    marks = [d / ".git" / "FETCH_HEAD", d / ".git" / "packed-refs"]
    stamps = [m.stat().st_mtime for m in marks if m.exists()]
    return max(stamps) if stamps else None


def ago(ts: float | None) -> str:
    if ts is None:
        return "从未更新"
    delta = time.time() - ts
    if delta >= 86400:
        return f"{int(delta // 86400)} 天前"
    if delta >= 3600:
        return f"{int(delta // 3600)} 小时前"
    if delta >= 60:
        return f"{int(delta // 60)} 分钟前"
    return "刚刚"


def cmd_list() -> int:
    repos = list_repos()
    if not repos:
        print("参考库为空")
        return 0
    rows = [(d.name, last_update(d), naming_warn(d), is_shallow(d)) for d in repos]
    rows.sort(key=lambda r: r[1] or 0)
    width = max(len(r[0]) for r in rows)
    for name, fetched, warns, shallow in rows:
        line = f"{name.ljust(width)}  {ago(fetched).rjust(9)}"
        if shallow:
            line += "  " + yellow("浅")
        detail = join_notes(warns)
        if detail:
            line += f"  {yellow(detail)}"
        print(line)
    return 0


def cmd_rename() -> int:
    renamed: list[tuple[str, str]] = []
    skipped: list[tuple[str, str]] = []
    conflicts: list[tuple[str, str]] = []
    for d in list_repos():
        origin = origin_of(d)
        if not origin:
            skipped.append((d.name, "无 origin 或非 GitHub"))
            continue
        expected = f"{origin[0]}@{origin[1]}"
        if d.name == expected:
            continue
        if any(x.is_dir() and x != d and x.name.lower() == expected.lower() for x in ROOT.iterdir()):
            conflicts.append((d.name, expected))
            continue
        d.rename(ROOT / expected)
        renamed.append((d.name, expected))
    for old, new in renamed:
        print(f"{old} → {green(new)}")
    for name, why in skipped:
        print(yellow(f"跳过 {name}：{why}"))
    for old, new in conflicts:
        print(red(f"冲突 {old} → {new}：目标已存在"))
    print(dim(f"改名 {len(renamed)} 个，跳过 {len(skipped)} 个，冲突 {len(conflicts)} 个"))
    return 1 if conflicts else 0


SIGNAL_SESSION = "会话路径"
SIGNAL_CWD = "工作目录"
SIGNAL_FILE = "工具文件路径"
SIGNAL_CMD_PATH = "命令本地路径"
SIGNAL_CMD_REPO = "命令仓库参数"
SIGNAL_TEXT = "消息文本"
SIGNAL_CLONE = "本地克隆时间"

ACTIVE_SUBCOMMANDS = {"ensure", "path", "clone", "unshallow"}
MAINTENANCE_SUBCOMMANDS = {"sync", "list", "rename", "prune"}

MANAGE_RE = re.compile(r"manage-local-github\.py\b")
FOR_RE = re.compile(r"\bfor\s+([A-Za-z_]\w*)\s+in\s+([^;\n]+)")
LISTING_RE = re.compile(r"(?:^|[\s;&|/])(?:ls|du|find|fd)(?:\s|$)")
CLEANUP_RE = re.compile(r"manage-local-github\.py\s+prune\b", re.IGNORECASE)
TRASH_RE = re.compile(r"(?:^|[\s;&|/])(?:trash-put|trash)(?:\s|$)", re.IGNORECASE)
ACTIVE_TEXT_RE = re.compile(r"manage-local-github\.py\s+(?:ensure|path|clone|unshallow)\b", re.IGNORECASE)
SPEC_URL_RE = re.compile(
    r"(?:[a-z][a-z0-9+.-]*://)?(?:[^/@\s]+@)?(?:www\.)?"
    r"(?:github\.com|raw\.githubusercontent\.com|api\.github\.com)(?:/repos)?[:/]([^/\s]+)/([^/\s#?]+)",
    re.IGNORECASE,
)
QUERY_SCRIPT = """const rows = sessions({ limit: 5 });
const invokingSessionId = overview().current.session_id;
return rows.map((row) => {
  const invoking = row.is_invoking === true;
  let sessionId = row.invoking_session_id;
  if (sessionId == null && invoking) sessionId = invokingSessionId;
  return { invoking, invoking_session_id: sessionId };
});
"""


@dataclass(frozen=True)
class Repo:
    path: Path
    name: str
    origin: tuple[str, str] | None
    refs: tuple[str, ...]
    bases: tuple[str, ...]
    keys: frozenset[str]


@dataclass(frozen=True)
class Hit:
    timestamp: str | None
    signal: str


class PruneError(Exception):
    """清理前无法满足的安全条件，消息可直接展示给用户。"""


def home_variants(path: Path) -> set[str]:
    variants: set[str] = set()
    for home in {Path.home(), Path.home().resolve()}:
        try:
            rel = path.relative_to(home)
        except ValueError:
            continue
        variants.add(f"~/{rel}")
        variants.add(f"$HOME/{rel}")
        variants.add(f"${{HOME}}/{rel}")
    return variants


def root_patterns() -> list[str]:
    bases = {str(ROOT.absolute())}
    try:
        bases.add(str(ROOT.resolve()))
    except OSError:
        pass
    patterns: set[str] = set()
    for base in bases:
        patterns.add(base)
        patterns.update(home_variants(Path(base)))
    return sorted(patterns)


def repo_infos() -> list[Repo]:
    infos: list[Repo] = []
    for d in list_repos():
        origin = origin_of(d)
        bases = {str(d.absolute())}
        try:
            bases.add(str(d.resolve()))
        except OSError:
            pass
        refs: set[str] = set()
        for base in bases:
            refs.add(base)
            refs.update(home_variants(Path(base)))
        keys = {d.name.lower()}
        if origin:
            owner, repo = origin
            keys.add(f"{owner}/{repo}".lower())
            keys.add(f"{owner}@{repo}".lower())
        infos.append(
            Repo(
                path=d,
                name=d.name,
                origin=origin,
                refs=tuple(sorted(ref.lower() for ref in refs)),
                bases=tuple(sorted(base.lower() for base in bases)),
                keys=frozenset(keys),
            )
        )
    return infos


def contains_path(text: str, ref: str) -> bool:
    start = 0
    while True:
        index = text.find(ref, start)
        if index < 0:
            return False
        end = index + len(ref)
        if end == len(text) or not (text[end].isalnum() or text[end] in "_.@-"):
            return True
        start = index + 1


def match_path_repos(text: str, repos: list[Repo]) -> set[Repo]:
    lowered = text.lower()
    return {repo for repo in repos if any(contains_path(lowered, ref) for ref in repo.refs)}


def expand_local(path: str) -> str:
    home = str(Path.home())
    if path == "~":
        return home
    if path.startswith("~/"):
        return home + path[1:]
    return path.replace("$HOME/", home + "/").replace("${HOME}/", home + "/")


def repos_under(path: str, repos: list[Repo]) -> list[Repo]:
    value = expand_local(path).rstrip("/").lower()
    return [repo for repo in repos if any(value == base or value.startswith(base + "/") for base in repo.bases)]


def command_text(raw: str) -> str | None:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError, TypeError:
        return None
    if not isinstance(data, dict):
        return None
    for key in ("command", "CommandLine", "cmd", "command_line"):
        value = data.get(key)
        if isinstance(value, str):
            return value
    return None


def manage_invocations(raw: str) -> list[tuple[str, list[str]]]:
    text = raw.replace("\\\n", " ")
    calls: list[tuple[str, list[str]]] = []
    for match in MANAGE_RE.finditer(text):
        rest = text[match.end() :].lstrip(" \t\r\n\"'")
        segment = re.split(r"[;\n|&]", rest, maxsplit=1)[0]
        words = segment.split()
        if not words:
            continue
        subcommand = words[0].strip("\"'").lower()
        args = [word.strip("\"'") for word in words[1:]]
        calls.append((subcommand, args))
    return calls


def loop_lists(cmd: str) -> dict[str, list[str]]:
    text = cmd.replace("\\\n", " ")
    loops: dict[str, list[str]] = {}
    for match in FOR_RE.finditer(text):
        items = [item.strip("\"'") for item in match.group(2).split()]
        loops.setdefault(match.group(1), []).extend(item for item in items if item)
    return loops


def spec_from_token(token: str) -> tuple[str, str] | None:
    value = token.strip().strip("\"'")
    if not value:
        return None
    match = SPEC_URL_RE.match(value)
    if match:
        return match.group(1), match.group(2).removesuffix(".git")
    return parse_spec(value)


def specs_from_invocations(invocations: list[tuple[str, list[str]]], cmd: str) -> set[tuple[str, str]]:
    loops = loop_lists(cmd)
    specs: set[tuple[str, str]] = set()
    for subcommand, args in invocations:
        if subcommand not in ACTIVE_SUBCOMMANDS:
            continue
        for arg in args:
            if not arg or arg.startswith("-"):
                continue
            variable = re.fullmatch(r"\$\{?([A-Za-z_]\w*)\}?", arg)
            values = loops.get(variable.group(1), []) if variable else [arg]
            for value in values:
                parsed = spec_from_token(value)
                if parsed:
                    specs.add(parsed)
    return specs


def is_cleanup(cmd: str) -> bool:
    return bool(CLEANUP_RE.search(cmd) or TRASH_RE.search(cmd))


def strip_cleanup_segments(text: str) -> str:
    segments = re.split(r"[;\n|&]+", text.replace("\\\n", " "))
    return "\n".join(segment for segment in segments if segment.strip() and not is_cleanup(segment))


def cleanup_path(path: str) -> bool:
    return bool(CLEANUP_RE.search(path) or TRASH_RE.search(path) or MANAGE_RE.search(path))


def is_root_listing(cmd: str, root_refs: list[str], repo_refs: list[str]) -> bool:
    if not LISTING_RE.search(cmd):
        return False
    lowered = cmd.lower()
    if not any(contains_path(lowered, ref) for ref in root_refs):
        return False
    return not any(contains_path(lowered, ref) for ref in repo_refs)


def ts_epoch(value: str | None) -> float | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.timestamp()


def format_ts(value: str | None) -> str:
    epoch = ts_epoch(value)
    if epoch is None:
        return value or "时间未知"
    return datetime.fromtimestamp(epoch, UTC).astimezone().strftime("%Y-%m-%d %H:%M")


def format_db_mtime(path: Path) -> str:
    try:
        return datetime.fromtimestamp(path.stat().st_mtime, UTC).astimezone().strftime("%Y-%m-%d %H:%M")
    except OSError:
        return "未知"


def human_size(size: int) -> str:
    value = float(size)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return f"{int(value)} B" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TiB"


def path_size(path: Path) -> int:
    try:
        info = path.lstat()
    except OSError:
        return 0
    if path.is_symlink() or not path.is_dir():
        return info.st_size
    total = 0
    stack = [path]
    while stack:
        current = stack.pop()
        try:
            entries = list(os.scandir(current))
        except OSError:
            continue
        for entry in entries:
            try:
                stat = entry.stat(follow_symlinks=False)
            except OSError:
                continue
            if entry.is_dir(follow_symlinks=False):
                stack.append(Path(entry.path))
            else:
                total += stat.st_size
    return total


def clone_stamp(d: Path) -> float | None:
    stamps = []
    for mark in (d / ".git" / "config", d / ".git" / "HEAD"):
        try:
            stamps.append(mark.stat().st_mtime)
        except OSError:
            continue
    return max(stamps) if stamps else None


def protection_reasons(d: Path) -> list[str]:
    if d.is_symlink():
        return ["目录是符号链接"]
    reasons: list[str] = []
    rc, out, _ = run(["git", "-C", str(d), "remote", "get-url", "origin"])
    if rc != 0:
        reasons.append("无 origin")
    elif parse_origin(out) is None:
        reasons.append("非 GitHub 仓库")
    rc, branch, _ = run(["git", "-C", str(d), "branch", "--show-current"])
    branch = branch.strip()
    if rc != 0:
        reasons.append("无法读取当前分支")
    elif not branch:
        reasons.append("分离 HEAD")
    else:
        rc, _, _ = run(["git", "-C", str(d), "rev-parse", "--abbrev-ref", "@{upstream}"])
        if rc != 0:
            reasons.append("当前分支无上游")
        else:
            rc, ahead, _ = run(["git", "-C", str(d), "rev-list", "--count", "@{upstream}..HEAD"])
            ahead = ahead.strip()
            if rc != 0:
                reasons.append("无法统计领先提交")
            elif ahead.isdigit() and int(ahead) > 0:
                reasons.append(f"本地提交领先上游 {ahead} 个")
    rc, status, _ = run(
        ["git", "--no-optional-locks", "-C", str(d), "status", "--porcelain", "--untracked-files=normal"]
    )
    if rc != 0:
        reasons.append("无法读取工作区状态")
    else:
        lines = status.splitlines()
        if any(not line.startswith("??") for line in lines):
            reasons.append("工作区脏")
        if any(line.startswith("??") for line in lines):
            reasons.append("有未跟踪文件")
    rc, branches, _ = run(["git", "-C", str(d), "for-each-ref", "--format=%(refname:short)", "refs/heads"])
    if rc != 0:
        reasons.append("无法读取本地分支")
    else:
        local = [line for line in branches.splitlines() if line.strip()]
        if len(local) > 1:
            reasons.append(f"存在 {len(local) - 1} 个额外本地分支")
    return reasons


def resolve_db_path() -> Path:
    override = os.environ.get("OBELISK_DB")
    if override:
        path = Path(override).expanduser()
        if not path.exists():
            raise PruneError(f"OBELISK_DB 指向的索引不存在：{path}")
        return path
    default = Path.home() / ".obelisk" / "obelisk.sqlite"
    if default.exists():
        return default
    legacy = Path.home() / ".claude" / "obelisk.sqlite"
    if legacy.exists():
        return legacy
    raise PruneError(f"找不到 obelisk 索引：{default} 或 {legacy}")


def connect_db(path: Path) -> sqlite3.Connection:
    uri = f"file:{quote(str(path))}?mode=ro"
    try:
        conn = sqlite3.connect(uri, uri=True, timeout=5)
        conn.execute("PRAGMA query_only = ON")
        return conn
    except sqlite3.Error as exc:
        raise PruneError(f"无法只读打开索引 {path}：{exc}") from exc


def check_tables(conn: sqlite3.Connection) -> None:
    names = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    missing = {"sessions", "messages", "tool_calls"} - names
    if missing:
        raise PruneError(f"索引缺少表：{', '.join(sorted(missing))}")


def pick_invoking(rows: list[object]) -> str | None:
    for row in rows:
        if isinstance(row, dict) and row.get("invoking") is True:
            session_id = row.get("invoking_session_id")
            if isinstance(session_id, str) and session_id:
                return session_id
    return None


def refresh_index() -> str | None:
    obelisk = shutil.which("obelisk")
    if not obelisk:
        raise PruneError("未安装 obelisk；无法刷新索引（确认索引已是最新时可加 --no-refresh）")
    fd, name = tempfile.mkstemp(prefix="local-github-prune-", suffix=".js")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(QUERY_SCRIPT)
        try:
            proc = subprocess.run([obelisk, "--query", name], capture_output=True, text=True, check=False, timeout=120)
        except subprocess.TimeoutExpired as exc:
            raise PruneError("obelisk 增量刷新超时（120 秒）") from exc
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout).strip() or f"退出码 {proc.returncode}"
            raise PruneError(f"obelisk 增量刷新失败：\n{detail}")
        try:
            rows = json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            raise PruneError(f"obelisk 刷新输出不是 JSON：{last_line(proc.stdout) or '空输出'}") from exc
        if not isinstance(rows, list):
            raise PruneError("obelisk 刷新输出格式异常：期望会话数组")
        return pick_invoking(rows)
    finally:
        Path(name).unlink(missing_ok=True)


def add_hit(hits: dict[Path, list[Hit]], repo: Repo, timestamp: str | None, signal: str) -> None:
    hits.setdefault(repo.path, []).append(Hit(timestamp, signal))


def collect_activity(
    conn: sqlite3.Connection, cutoff_iso: str, cutoff_epoch: float, repos: list[Repo], invoking: str | None
) -> dict[Path, list[Hit]]:
    hits: dict[Path, list[Hit]] = {}
    root_pats = root_patterns()
    root_refs = [pattern.lower() for pattern in root_pats]
    repo_refs = [ref for repo in repos for ref in repo.refs]
    by_key: dict[str, list[Repo]] = {}
    for repo in repos:
        for key in repo.keys:
            by_key.setdefault(key, []).append(repo)
    window_sql = "SELECT id FROM sessions WHERE COALESCE(ended_at, started_at) >= ?"
    window_like = [f"%{pattern}%" for pattern in root_pats]

    session_sql = (
        "SELECT id, project_path, COALESCE(ended_at, started_at) FROM sessions "
        "WHERE COALESCE(ended_at, started_at) >= ?"
    )
    session_params: list[object] = [cutoff_iso]
    if invoking:
        session_sql += " AND id != ?"
        session_params.append(invoking)
    for _, project_path, seen in conn.execute(session_sql, session_params):
        if project_path:
            for repo in repos_under(project_path, repos):
                add_hit(hits, repo, seen, SIGNAL_SESSION)

    cleanup_messages: set[str] = set()
    cleanup_sql = f"""SELECT tc.message_uuid, tc.file_path, tc.input_json FROM tool_calls tc
WHERE tc.session_id IN ({window_sql})
  AND (tc.input_json LIKE '%manage-local-github.py%' OR tc.input_json LIKE '%trash%'
       OR tc.file_path LIKE '%manage-local-github.py%' OR tc.file_path LIKE '%trash%')"""
    cleanup_params: list[object] = [cutoff_iso]
    if invoking:
        cleanup_sql += " AND tc.session_id != ?"
        cleanup_params.append(invoking)
    for message_uuid, file_path, raw_input in conn.execute(cleanup_sql, cleanup_params):
        if message_uuid is None:
            continue
        cleanup_cmd = command_text(raw_input) if raw_input is not None else None
        invocations = manage_invocations(cleanup_cmd) if cleanup_cmd is not None else []
        if any(subcommand in ACTIVE_SUBCOMMANDS for subcommand, _ in invocations):
            continue
        if file_path is not None and cleanup_path(file_path):
            cleanup_messages.add(message_uuid)
        elif cleanup_cmd is not None and is_cleanup(cleanup_cmd):
            cleanup_messages.add(message_uuid)

    cwd_sql = f"""SELECT m.uuid, m.cwd, m.timestamp, m.text FROM messages m
WHERE m.session_id IN ({window_sql})
  AND (m.timestamp IS NULL OR m.timestamp >= ?)
  AND m.cwd IS NOT NULL
  AND ({" OR ".join("m.cwd LIKE ?" for _ in root_pats)})"""
    cwd_params: list[object] = [cutoff_iso, cutoff_iso, *window_like]
    if invoking:
        cwd_sql += " AND m.session_id != ?"
        cwd_params.append(invoking)
    for message_uuid, cwd, timestamp, text in conn.execute(cwd_sql, cwd_params):
        if message_uuid in cleanup_messages:
            continue
        if text is not None and is_cleanup(text):
            continue
        for repo in repos_under(cwd, repos):
            add_hit(hits, repo, timestamp, SIGNAL_CWD)

    text_sql = f"""SELECT m.text, m.timestamp FROM messages m
WHERE m.session_id IN ({window_sql})
  AND (m.timestamp IS NULL OR m.timestamp >= ?)
  AND COALESCE(m.is_meta, 0) = 0
  AND COALESCE(m.visibility, 'visible') = 'visible'
  AND m.text IS NOT NULL
  AND ({" OR ".join("m.text LIKE ?" for _ in root_pats)})"""
    text_params: list[object] = [cutoff_iso, cutoff_iso, *window_like]
    if invoking:
        text_sql += " AND m.session_id != ?"
        text_params.append(invoking)
    for text, timestamp in conn.execute(text_sql, text_params):
        cleaned_text = strip_cleanup_segments(text)
        if not cleaned_text.strip():
            continue
        matched = match_path_repos(cleaned_text, repos)
        if len(matched) >= 6 and not ACTIVE_TEXT_RE.search(cleaned_text):
            continue
        for repo in matched:
            add_hit(hits, repo, timestamp, SIGNAL_TEXT)

    file_ranges = [(pattern, pattern + "\x7f") for pattern in root_pats]
    file_range_sql = " OR ".join("(tc.file_path >= ? AND tc.file_path < ?)" for _ in file_ranges)
    file_sql = f"""SELECT tc.message_uuid, tc.file_path, m.timestamp FROM tool_calls tc INDEXED BY idx_tc_file
LEFT JOIN messages m ON m.uuid = tc.message_uuid
WHERE tc.session_id IN ({window_sql})
  AND (m.timestamp IS NULL OR m.timestamp >= ?)
  AND ({file_range_sql})"""
    file_params: list[object] = [cutoff_iso, cutoff_iso, *[value for pair in file_ranges for value in pair]]
    if invoking:
        file_sql += " AND tc.session_id != ?"
        file_params.append(invoking)
    for message_uuid, file_path, timestamp in conn.execute(file_sql, file_params):
        if message_uuid in cleanup_messages or cleanup_path(file_path):
            continue
        for repo in repos_under(file_path, repos):
            add_hit(hits, repo, timestamp, SIGNAL_FILE)

    input_pats = [*root_pats, "manage-local-github.py"]
    input_sql = f"""SELECT tc.message_uuid, tc.input_json, m.timestamp FROM tool_calls tc
LEFT JOIN messages m ON m.uuid = tc.message_uuid
WHERE tc.session_id IN ({window_sql})
  AND (m.timestamp IS NULL OR m.timestamp >= ?)
  AND tc.input_json IS NOT NULL
  AND ({" OR ".join("tc.input_json LIKE ?" for _ in input_pats)})"""
    input_params: list[object] = [cutoff_iso, cutoff_iso, *[f"%{pattern}%" for pattern in input_pats]]
    if invoking:
        input_sql += " AND tc.session_id != ?"
        input_params.append(invoking)

    def process_input(raw: str, timestamp: str | None) -> None:
        cmd = command_text(raw)
        spec_repos: set[Repo] = set()
        active = False
        path_source = raw.replace("\\/", "/")
        if cmd is not None:
            invocations = manage_invocations(cmd)
            active = any(subcommand in ACTIVE_SUBCOMMANDS for subcommand, _ in invocations)
            cleaned_cmd = strip_cleanup_segments(cmd)
            if not cleaned_cmd.strip():
                return
            if is_cleanup(cmd):
                path_source = cleaned_cmd
            if not active and is_root_listing(cleaned_cmd, root_refs, repo_refs):
                return
            if not active and any(subcommand in MAINTENANCE_SUBCOMMANDS for subcommand, _ in invocations):
                return
            if any(subcommand == "unshallow" and "--all" in args for subcommand, args in invocations):
                for repo in repos:
                    if is_shallow(repo.path):
                        add_hit(hits, repo, timestamp, SIGNAL_CMD_REPO)
            for owner, repo_name in specs_from_invocations(invocations, cmd):
                spec_repos.update(by_key.get(f"{owner.lower()}/{repo_name.lower()}", []))
                spec_repos.update(by_key.get(f"{owner.lower()}@{repo_name.lower()}", []))
        path_repos = match_path_repos(path_source, repos)
        if len(path_repos | spec_repos) >= 6 and not active:
            return
        for repo in path_repos:
            add_hit(hits, repo, timestamp, SIGNAL_CMD_PATH)
        for repo in spec_repos:
            add_hit(hits, repo, timestamp, SIGNAL_CMD_REPO)

    for message_uuid, raw, timestamp in conn.execute(input_sql, input_params):
        if message_uuid in cleanup_messages:
            continue
        process_input(raw, timestamp)

    for repo in repos:
        if repo.path in hits or repo.path.is_symlink():
            continue
        stamp = clone_stamp(repo.path)
        if stamp is not None and stamp >= cutoff_epoch:
            add_hit(hits, repo, datetime.fromtimestamp(stamp, UTC).isoformat(timespec="seconds"), SIGNAL_CLONE)
    return hits


def keep_paths(repos: list[Repo], specs: list[tuple[str, str]]) -> tuple[set[Path], list[tuple[str, str]]]:
    matched: set[Path] = set()
    unmatched: list[tuple[str, str]] = []
    for owner, repo_name in specs:
        keys = {f"{owner}/{repo_name}".lower(), f"{owner}@{repo_name}".lower()}
        found = [repo for repo in repos if repo.keys & keys]
        if not found:
            unmatched.append((owner, repo_name))
        matched.update(repo.path for repo in found)
    return matched, unmatched


def summarize_hits(items: list[Hit]) -> tuple[str | None, dict[str, int]]:
    counts: dict[str, int] = {}
    latest: tuple[float, str] | None = None
    for hit in items:
        counts[hit.signal] = counts.get(hit.signal, 0) + 1
        if hit.timestamp:
            epoch = ts_epoch(hit.timestamp)
            if epoch is not None and (latest is None or epoch > latest[0]):
                latest = (epoch, hit.timestamp)
    return (latest[1] if latest else None), counts


def signal_summary(counts: dict[str, int]) -> str:
    return "、".join(
        f"{label}×{count}" for label, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    )


def non_git_entries() -> list[Path]:
    if not ROOT.exists():
        return []
    return [entry for entry in sorted(ROOT.iterdir()) if not (entry.is_dir() and (entry / ".git").exists())]


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("必须是正整数") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("必须 >= 1")
    return number


def spec_arg(value: str) -> tuple[str, str]:
    parsed = parse_spec(value)
    if not parsed:
        raise argparse.ArgumentTypeError(f"无法解析仓库：{value}（请用 属主/仓库名）")
    return parsed


def cmd_prune(
    days: int, keeps: list[tuple[str, str]], verbose: bool, as_json: bool, apply: bool, no_refresh: bool
) -> int:
    if apply and not shutil.which("trash-put"):
        print(red("--apply 需要 trash-put，但当前 PATH 找不到；拒绝降级为 rm"), file=sys.stderr)
        return 1

    conn: sqlite3.Connection | None = None
    try:
        if not shutil.which("obelisk"):
            raise PruneError("未安装 obelisk；无法读取或刷新索引")
        db = resolve_db_path()
        invoking: str | None = None
        if no_refresh:
            conn = connect_db(db)
            check_tables(conn)
            refreshed = False
        else:
            print(dim("正在增量刷新 obelisk 索引…"), file=sys.stderr)
            invoking = refresh_index()
            conn = connect_db(db)
            check_tables(conn)
            refreshed = True
        db_mtime = format_db_mtime(db)
        if not refreshed and not as_json:
            print(yellow(f"未刷新索引：{db}（修改于 {db_mtime}）"))

        if not ROOT.exists():
            if as_json:
                print(json.dumps({"root": str(ROOT), "candidates": [], "error": "参考库不存在"}, ensure_ascii=False))
            else:
                print(yellow(f"参考库不存在：{ROOT}"))
            return 0

        now = datetime.now(UTC)
        cutoff = now - timedelta(days=days)
        cutoff_iso = cutoff.isoformat(timespec="milliseconds").replace("+00:00", "Z")
        window_start = cutoff.astimezone().strftime("%Y-%m-%d %H:%M")

        repos = repo_infos()
        hits = collect_activity(conn, cutoff_iso, cutoff.timestamp(), repos, invoking)
        forced, unmatched_keep = keep_paths(repos, keeps)
        for owner, repo_name in unmatched_keep:
            print(yellow(f"--keep 未找到本地副本：{owner}/{repo_name}"), file=sys.stderr)

        kept: list[Repo] = []
        manual: list[Repo] = []
        protected: list[tuple[Repo, list[str]]] = []
        candidates: list[Repo] = []
        for repo in repos:
            reasons = protection_reasons(repo.path)
            if reasons:
                protected.append((repo, reasons))
            if repo.path in hits:
                kept.append(repo)
            elif repo.path in forced:
                manual.append(repo)
            elif not reasons:
                candidates.append(repo)

        candidate_sizes = {repo.path: path_size(repo.path) for repo in candidates}
        planned = sum(candidate_sizes.values())
        loose = [(entry, path_size(entry)) for entry in non_git_entries()]

        removed: list[dict[str, object]] = []
        failures = 0
        freed = 0
        if apply:
            for repo in candidates:
                proc = subprocess.run(["trash-put", "--", str(repo.path)], capture_output=True, text=True, check=False)
                if proc.returncode == 0:
                    freed += candidate_sizes[repo.path]
                    removed.append({"name": repo.name, "path": str(repo.path), "ok": True})
                else:
                    failures += 1
                    error = last_line(proc.stderr) or f"退出码 {proc.returncode}"
                    removed.append({"name": repo.name, "path": str(repo.path), "ok": False, "error": error})

        kept_rows = []
        for repo in kept:
            latest, counts = summarize_hits(hits.get(repo.path, []))
            kept_rows.append({"name": repo.name, "path": str(repo.path), "latest_hit": latest, "signals": counts})
        payload = {
            "root": str(ROOT),
            "days": days,
            "cutoff": cutoff_iso,
            "refreshed": refreshed,
            "database": str(db),
            "database_mtime": db_mtime,
            "dry_run": not apply,
            "candidates": [
                {
                    "name": repo.name,
                    "path": str(repo.path),
                    "size": candidate_sizes[repo.path],
                    "size_human": human_size(candidate_sizes[repo.path]),
                }
                for repo in candidates
            ],
            "protected": [
                {"name": repo.name, "path": str(repo.path), "reasons": reasons} for repo, reasons in protected
            ],
            "manual_keep": [{"name": repo.name, "path": str(repo.path)} for repo in manual],
            "non_git": [
                {"name": entry.name, "path": str(entry), "size": size, "size_human": human_size(size)}
                for entry, size in loose
            ],
            "kept": kept_rows,
            "planned_bytes": planned,
            "planned_human": human_size(planned),
            "freed_bytes": freed,
            "freed_human": human_size(freed),
        }
        if unmatched_keep:
            payload["unmatched_keep"] = [f"{owner}/{repo_name}" for owner, repo_name in unmatched_keep]
        if apply:
            payload["removed"] = removed

        if as_json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"参考库 {ROOT}：最近 {days} 天（自 {window_start} 起）未使用的副本")
            print()
            if candidates:
                print(yellow(f"待清理 {len(candidates)} 个副本："))
                width = max(len(repo.name) for repo in candidates)
                for repo in candidates:
                    print(f"  {repo.name.ljust(width)}  {human_size(candidate_sizes[repo.path]).rjust(9)}")
            else:
                print(green("没有待清理副本"))
            if protected:
                print()
                print(yellow(f"受保护跳过 {len(protected)} 个副本："))
                width = max(len(repo.name) for repo, _ in protected)
                for repo, reasons in protected:
                    print(f"  {repo.name.ljust(width)}  {'；'.join(reasons)}")
            if loose:
                print()
                print(yellow("非 Git 条目（未纳入清理，请人工确认）："))
                width = max(len(entry.name) for entry, _ in loose)
                for entry, size in loose:
                    print(f"  {entry.name.ljust(width)}  {human_size(size).rjust(9)}")
            if manual:
                print()
                print(yellow(f"手动保留 {len(manual)} 个副本（--keep）："))
                for repo in manual:
                    print(f"  {repo.name}")
            print()
            if verbose and kept:
                rows = []
                for repo in kept:
                    latest, counts = summarize_hits(hits.get(repo.path, []))
                    rows.append((repo, latest, counts))
                rows.sort(key=lambda row: (-(ts_epoch(row[1]) or 0), row[0].name))
                width = max(len(repo.name) for repo, _, _ in rows)
                print(dim(f"活跃保留 {len(kept)} 个副本："))
                for repo, latest, counts in rows:
                    print(f"  {repo.name.ljust(width)}  {format_ts(latest)}  {signal_summary(counts)}")
            else:
                print(dim(f"活跃保留 {len(kept)} 个副本"))
            if apply:
                ok = len(candidates) - failures
                if ok:
                    print(green(f"已移入回收站 {ok} 个（约 {human_size(freed)}）"))
                else:
                    print(yellow("没有移入任何副本"))
                for item in removed:
                    if not item["ok"]:
                        print(red(f"失败 {item['name']}：{item['error']}"))
            else:
                print(dim(f"预计释放 {human_size(planned)}；干跑未改动磁盘，加 --apply 用 trash-put 清理"))
        return 1 if failures else 0
    except PruneError as exc:
        print(red(str(exc)), file=sys.stderr)
        return 1
    except sqlite3.Error as exc:
        print(red(f"读取 obelisk 索引失败：{exc}"), file=sys.stderr)
        return 1
    except OSError as exc:
        print(red(f"清理失败：{exc}"), file=sys.stderr)
        return 1
    finally:
        if conn is not None:
            conn.close()


def main() -> int:
    p = argparse.ArgumentParser(
        prog="manage-local-github.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = p.add_subparsers(dest="cmd")
    ps = sub.add_parser("sync", help="抓取全部仓库并快进当前分支（默认）；浅副本先补史")
    ps.add_argument("--keep-shallow", action="store_true", help="本次跳过补史，只推进浅副本的 tip")
    pc = sub.add_parser("clone", help="浅克隆仓库到 属主@仓库名 目录")
    pc.add_argument("repo", help="属主/仓库名（也接受 属主@仓库名 或 GitHub 地址）")
    pe = sub.add_parser("ensure", help="给出本地副本路径，缺则克隆（stdout 只有路径）")
    pe.add_argument("repo", help="属主/仓库名（也接受 属主@仓库名 或 GitHub 地址）")
    pe.add_argument("--fresh", action="store_true", help="先补史并快进，副本仍不可刷新时只提示")
    pp = sub.add_parser("path", help="只查本地副本路径，不联网")
    pp.add_argument("repo", help="属主/仓库名（也接受 属主@仓库名 或 GitHub 地址）")
    pu = sub.add_parser("unshallow", help="补全指定仓库（或 --all 全部浅副本）的历史，不刷新代码")
    pu.add_argument("repos", nargs="*", metavar="仓库", help="属主/仓库名（也接受 属主@仓库名 或 GitHub 地址）")
    pu.add_argument("--all", action="store_true", dest="all_repos", help="补全参考库内全部浅副本")
    sub.add_parser("list", help="按上次更新时间列出各仓库，标注浅副本")
    sub.add_parser("rename", help="把裸名目录规范为 属主@仓库名")
    ppr = sub.add_parser("prune", help="按 obelisk 会话索引清理最近 N 天未使用的副本（默认干跑）")
    ppr.add_argument("--days", type=positive_int, default=30, metavar="N", help="未使用天数窗口（默认 30，最小 1）")
    ppr.add_argument(
        "--keep", type=spec_arg, action="append", default=[], metavar="仓库", help="始终保留的副本，可重复"
    )
    ppr.add_argument("-v", "--verbose", action="store_true", help="展开活跃保留副本的命中时间与信号来源")
    ppr.add_argument("--json", action="store_true", help="输出结构化 JSON")
    ppr.add_argument("--apply", action="store_true", help="执行 trash-put 清理（默认只干跑）")
    ppr.add_argument("--no-refresh", action="store_true", help="跳过 obelisk 增量刷新，直接读现有索引")
    args = p.parse_args()
    if args.cmd == "sync":
        return cmd_sync(args.keep_shallow)
    if args.cmd is None:
        return cmd_sync(False)
    if args.cmd == "clone":
        return cmd_clone(args.repo)
    if args.cmd == "ensure":
        return cmd_ensure(args.repo, args.fresh)
    if args.cmd == "path":
        return cmd_path(args.repo)
    if args.cmd == "unshallow":
        return cmd_unshallow(args.repos, args.all_repos)
    if args.cmd == "list":
        return cmd_list()
    if args.cmd == "rename":
        return cmd_rename()
    if args.cmd == "prune":
        return cmd_prune(args.days, args.keep, args.verbose, args.json, args.apply, args.no_refresh)
    return 0


def _exit_if_broken_pipe() -> None:
    """被 head 之类的下游提前关掉时安静退出，像普通 Unix 过滤器一样。"""
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)


if __name__ == "__main__":
    _exit_if_broken_pipe()
    sys.exit(main())
