---
name: shutdown-pc
description: Shut down this Windows PC after 10 seconds as soon as the user invokes /shutdown-pc.
disable-model-invocation: true
---

# Shutdown PC

The user typing `/shutdown-pc` is the shutdown request. Do not ask for confirmation: in one short line, say the PC shuts down in 10 seconds and that `shutdown /a` cancels it, then immediately run `python "$HOME/.claude/skills/shutdown-pc/scripts/shutdown.py"`.

Exception: if the text after `/shutdown-pc` is a question about the skill (what it does, how it works) or says not to shut down, answer without running anything.

Do not retry a failed shutdown without reporting the failure.
