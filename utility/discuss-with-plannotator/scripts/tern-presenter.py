#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = []
# ///
"""Plannotator 外部呈现器：在 Tern 当前标签页的浏览器窗格中打开并最大化页面。"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from typing import Any


def run_tern(*args: str) -> tuple[int, str, str]:
    """执行 tern CLI 命令并返回 (返回码, 标准输出, 标准错误)。"""
    try:
        proc = subprocess.run(["tern", *args], check=False, capture_output=True, text=True)
    except OSError as exc:
        return 127, "", str(exc)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def respond(payload: dict[str, Any]) -> None:
    """向标准输出写入一行协议 JSON 响应并立即刷新。"""
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def fail(code: str, message: str) -> int:
    """返回协议失败响应，让 Plannotator 回退到系统浏览器。"""
    respond({"protocol": 1, "ok": False, "error": {"code": code, "message": message}})
    return 0


def query_local_tab_state() -> tuple[bool, bool]:
    """探测本机 Tern 窗口是否可用及当前活跃标签页是否已最大化。"""
    rc, out, _ = run_tern("ctl", "state")
    if rc != 0 or not out:
        return False, False
    try:
        state = json.loads(out)
    except json.JSONDecodeError:
        return False, False
    if state.get("ok") is not True:
        return False, False
    for tab in state.get("tabs") or []:
        if tab.get("active") or tab.get("shown"):
            return True, bool(tab.get("zoomed"))
    return True, False


def handle_present(req: dict[str, Any]) -> int:
    """在 Tern 中打开浏览器窗格并解除自动化接管，必要时最大化窗格。"""
    pane_raw = os.environ.get("TERN_PANE", "").strip()
    if not pane_raw:
        return fail("no_tern_pane", "TERN_PANE is unset")

    url = req.get("url")
    if not isinstance(url, str) or not url:
        return fail("invalid_url", "missing url in presenter request")

    owner: int | str = int(pane_raw) if pane_raw.isdigit() else pane_raw
    local_window, was_zoomed = query_local_tab_state()
    how = "beside" if local_window else "over"

    rc_open, out_open, err_open = run_tern(
        "browser", json.dumps({"op": "open", "owner": owner, "url": url, "how": how})
    )
    if rc_open != 0:
        return fail("tern_open_failed", err_open or out_open or "tern browser open failed")

    try:
        block = json.loads(out_open).get("ok", {}).get("block")
    except json.JSONDecodeError:
        block = None
    if block is None:
        return fail("missing_block", out_open or "tern browser returned no block id")

    run_tern("browser", json.dumps({"op": "release", "block": block}))

    if local_window:
        _, now_zoomed = query_local_tab_state()
        if not now_zoomed:
            run_tern("ctl", "zoom")

    respond({"protocol": 1, "ok": True, "handle": {"block": block, "owner": owner, "was_zoomed": was_zoomed}})
    return 0


def handle_dismiss(req: dict[str, Any]) -> int:
    """关闭已打开的浏览器窗格并将焦点还原到原终端窗格。"""
    handle = req.get("handle")
    if isinstance(handle, dict):
        block = handle.get("block")
        owner = handle.get("owner")
        was_zoomed = handle.get("was_zoomed")
        if block is not None:
            run_tern("browser", json.dumps({"op": "close", "block": block}))
        focus_ok = owner is not None and run_tern("focus", str(owner))[0] == 0
        if focus_ok and was_zoomed is False:
            local_window, now_zoomed = query_local_tab_state()
            if local_window and now_zoomed:
                run_tern("ctl", "zoom")

    respond({"protocol": 1, "ok": True})
    return 0


def main() -> int:
    """读取 Plannotator 呈现器协议请求并分发处理。"""
    raw = sys.stdin.readline().strip()
    if not raw:
        return fail("empty_request", "empty stdin")
    try:
        req = json.loads(raw)
    except json.JSONDecodeError as exc:
        return fail("invalid_json", str(exc))

    if not isinstance(req, dict) or req.get("protocol") != 1:
        return fail("unsupported_protocol", "expected protocol 1 object")

    action = req.get("action")
    if action == "present":
        return handle_present(req)
    if action == "dismiss":
        return handle_dismiss(req)
    return fail("unknown_action", f"unsupported action: {action}")


if __name__ == "__main__":
    raise SystemExit(main())
