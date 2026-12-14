---
name: shutdown-pc
description: Shut down this Windows PC after 10 seconds only when the user explicitly invokes /shutdown-pc and directly asks to shut it down.
disable-model-invocation: true
---

# Shutdown PC

Run `python "$HOME/.claude/skills/shutdown-pc/scripts/shutdown.py"` only when the user explicitly requests the shutdown. If they ask what the skill does or how it works, explain it without running anything.

Before running it, tell the user that shutdown starts in 10 seconds and that `shutdown /a` cancels it. Do not execute the script during testing; syntax-check it instead. Do not retry a failed shutdown without reporting the failure.
