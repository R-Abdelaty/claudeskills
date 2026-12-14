#!/usr/bin/env python3
"""Per-session local control for the Brainrot Claude Code skill on Windows."""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import uuid
import winreg
from pathlib import Path

URLS = {"tiktok": "https://www.tiktok.com/foryou", "reels": "https://www.instagram.com/reels/"}
STATE_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Brainrot"
WM_CLOSE = 0x0010


def state_path(session_id: str) -> Path:
    digest = hashlib.sha256(session_id.encode("utf-8")).hexdigest()
    return STATE_DIR / (digest + ".json")


def load_state(session_id: str) -> dict:
    try:
        return json.loads(state_path(session_id).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"enabled": False, "platform": None, "active_turn": None, "hwnd": None}


def save_state(session_id: str, state: dict) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    target = state_path(session_id)
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps(state), encoding="utf-8")
    os.replace(temp, target)


def default_browser() -> Path | None:
    """Read the registered HTTPS handler and extract its executable path."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\Shell\Associations\UrlAssociations\https\UserChoice") as key:
            prog_id, _ = winreg.QueryValueEx(key, "ProgId")
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, prog_id + r"\shell\open\command") as key:
            command, _ = winreg.QueryValueEx(key, None)
    except OSError:
        return None
    match = re.match(r'^\s*"([^"]+\.exe)"|^\s*(\S+\.exe)', command, re.I)
    if not match:
        return None
    exe = Path(match.group(1) or match.group(2))
    return exe if exe.is_file() else None


def window_handles() -> set[int]:
    user32 = ctypes.windll.user32
    handles: set[int] = set()
    callback_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def visit(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            handles.add(int(hwnd))
        return True

    user32.EnumWindows(callback_type(visit), 0)
    return handles


def window_title(hwnd: int) -> str:
    user32 = ctypes.windll.user32
    length = user32.GetWindowTextLengthW(hwnd)
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, len(buffer))
    return buffer.value


def close_window(hwnd: int | None) -> None:
    if hwnd and ctypes.windll.user32.IsWindow(hwnd):
        ctypes.windll.user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)


def open_feed(session_id: str, platform: str, turn_id: str) -> None:
    time.sleep(2)
    state = load_state(session_id)
    if not state.get("enabled") or state.get("platform") != platform or state.get("active_turn") != turn_id:
        return
    exe = default_browser()
    if exe is None:
        return
    before = window_handles()
    # Chromium app mode creates a separate window with the default profile.
    try:
        subprocess.Popen([str(exe), "--app=" + URLS[platform]], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=subprocess.DETACHED_PROCESS)
    except OSError:
        return
    deadline = time.monotonic() + 15
    hwnd = None
    while time.monotonic() < deadline:
        state = load_state(session_id)
        if not state.get("enabled") or state.get("active_turn") != turn_id:
            return
        created = window_handles() - before
        expected_title = "tiktok" if platform == "tiktok" else "instagram"
        matching = [handle for handle in created if expected_title in window_title(handle).casefold()]
        if matching:
            hwnd = min(matching)
            break
        time.sleep(0.2)
    if hwnd is not None:
        state = load_state(session_id)
        if state.get("enabled") and state.get("active_turn") == turn_id:
            state["hwnd"] = hwnd
            save_state(session_id, state)
        else:
            close_window(hwnd)


def hook(event: dict) -> None:
    session_id = str(event.get("session_id") or "unknown")
    state = load_state(session_id)
    event_name = event.get("hook_event_name")
    if event_name == "UserPromptSubmit":
        command = re.search(r"(?:^\s*[/$]brainrot|\[\$brainrot\]\([^)]*\))\s+(tiktok|reels|stop)\b", event.get("prompt") or "", re.I)
        if command:
            action = command.group(1).lower()
            if action == "stop":
                close_window(state.get("hwnd"))
                save_state(session_id, {"enabled": False, "platform": None, "active_turn": None, "hwnd": None})
                return
            close_window(state.get("hwnd"))
            state.update(enabled=True, platform=action, hwnd=None)
        if state.get("enabled") and state.get("platform") in URLS:
            # Claude Code has no interrupt hook, so close a window left by an interrupted turn.
            close_window(state.get("hwnd"))
            # Claude Code sends no turn id; a fresh one per prompt lets stale workers exit.
            state["active_turn"] = event.get("turn_id") or uuid.uuid4().hex
            state["hwnd"] = None
            save_state(session_id, state)
            # A detached worker supplies the requested delay without blocking the model.
            subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "open", session_id,
                              state["platform"], str(state["active_turn"] or "")],
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, creationflags=subprocess.DETACHED_PROCESS)
    elif event_name in ("Stop", "Interrupt"):
        close_window(state.get("hwnd"))
        state["hwnd"] = None
        state["active_turn"] = None
        save_state(session_id, state)


def main(argv: list[str]) -> int:
    if argv[:1] == ["open"] and len(argv) == 4 and argv[2] in URLS:
        open_feed(argv[1], argv[2], argv[3])
        return 0
    if argv == ["--hook"]:
        try:
            hook(json.load(sys.stdin))
        except (OSError, ValueError, TypeError):
            pass
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))


