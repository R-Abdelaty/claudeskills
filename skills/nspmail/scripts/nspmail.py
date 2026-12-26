"""Says whether the NspMail watcher is running on this PC, and starts it if it isn't.

    python nspmail.py            # start it if needed
    python nspmail.py --status   # only look
"""

import json
import os
import re
import socket
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from pathlib import Path

PROJECT = Path(os.environ.get("NSPMAIL_DIR", r"F:\python code\code(1)\actual shit\finally work"))
EVERY = 120            # seconds between checks
STALE = 20 * 60        # a watcher that hasn't checked for this long is probably stuck
WAIT = 60              # how long to wait for the first check after starting
ERRORS = PROJECT / "output" / "watcher-error.log"


def powershell(script, **env):
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], capture_output=True,
                       text=True, env={**os.environ, **env}, creationflags=subprocess.CREATE_NO_WINDOW)
    return r.stdout.strip()


def lock_port():
    return int(re.search(r"^LOCK_PORT = (\d+)", (PROJECT / "run.py").read_text(encoding="utf-8"), re.M)[1])


def running(port):
    """run.py holds this port while it runs, whoever started it."""
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            return True
    return False


def details(port):
    """Which program holds the port: its id, command line and start time."""
    out = powershell(f"$c = Get-NetTCPConnection -LocalPort {port} -ErrorAction SilentlyContinue | Select-Object -First 1; "
                     "if ($c) { Get-CimInstance Win32_Process -Filter \"ProcessId=$($c.OwningProcess)\" | "
                     "Select-Object ProcessId, CommandLine, @{n='Since';e={$_.CreationDate.ToString('ddd d MMM, h:mm tt')}} "
                     "| ConvertTo-Json }")
    return json.loads(out) if out else {}


def last_check():
    try:
        with closing(sqlite3.connect(f"{(PROJECT / 'mail.db').as_uri()}?mode=ro", uri=True)) as db:
            row = db.execute("SELECT value FROM flow_state WHERE key='last_check'").fetchone()
        return int(row[0]) if row else 0
    except sqlite3.Error:
        return 0


def ago(when):
    if not when:
        return "never"
    minutes = int(time.time() - when) // 60
    if minutes < 1:
        return "less than a minute ago"
    if minutes < 120:
        return f"{minutes} minute{'s' * (minutes != 1)} ago"
    return f"{minutes // 60} hours ago"


def warn_ollama():
    try:
        socket.create_connection(("127.0.0.1", 11434), 2).close()
    except OSError:
        print("WARNING: Ollama is off, so accepted emails will wait until it is started.")


def report(port):
    p = details(port)
    if p and "--watch" not in (p["CommandLine"] or ""):
        print(f"A single run (not the watcher) is busy right now: {p['CommandLine']}\nTry again when it is done.")
        return
    print("ALREADY RUNNING" + (f" since {p['Since']} (process {p['ProcessId']})" if p else ""))
    print(f"Last inbox check: {ago(last_check())}")
    if time.time() - last_check() > STALE:
        print("WARNING: it hasn't checked the inbox for a while. It may be stuck, or offline.")
    warn_ollama()


def start(port):
    """Windows itself starts it, in its own minimized window, so it keeps going after Claude is closed."""
    ERRORS.parent.mkdir(exist_ok=True)
    began = int(time.time())
    command = f'cmd /c title NspMail watcher & "{sys.executable}" run.py --watch {EVERY} 2> "{ERRORS}"'
    code = powershell("$w = New-CimInstance -ClassName Win32_ProcessStartup -ClientOnly -Property @{ShowWindow=[uint16]7}; "
                      "(Invoke-CimMethod Win32_Process Create -Arguments @{CommandLine=$env:NSP_COMMAND; "
                      "CurrentDirectory=$env:NSP_FOLDER; ProcessStartupInformation=$w}).ReturnValue",
                      NSP_COMMAND=command, NSP_FOLDER=str(PROJECT))
    if code != "0":
        return f"Windows refused to start it (code {code or 'none'})."
    seen = False
    while time.time() < began + WAIT:
        time.sleep(1)
        if running(port):
            seen = True
            if last_check() >= began:
                print("STARTED, and it is checking the inbox.")
                return None
        elif seen or time.time() > began + 30:   # it stopped again, or never got going
            time.sleep(1)
            why = ERRORS.read_text(encoding="utf-8", errors="replace").strip() if ERRORS.exists() else ""
            return "\n".join(why.splitlines()[-5:]) or "It stopped without saying why."
    print("STARTED, but the first inbox check isn't done yet. Check again in a few minutes.")
    return None


def main():
    if not (PROJECT / "run.py").exists() or not (PROJECT / "mail.db").exists():
        raise SystemExit(f"NOT STARTED: NspMail isn't set up on this PC (looked in {PROJECT}).")
    port = lock_port()
    if running(port):
        return report(port)
    if "--status" in sys.argv[1:]:
        print(f"NOT RUNNING. Last inbox check: {ago(last_check())}")
        return
    problem = start(port)
    if problem:
        raise SystemExit(f"NOT STARTED: {problem}")
    warn_ollama()


if __name__ == "__main__":
    main()
