---
name: nspmail
description: Check whether the NspMail watcher (run.py --watch) is running on this PC, and start it if it isn't, when the user invokes /nspmail.
disable-model-invocation: true
---

# NspMail

The user typing `/nspmail` is the request to have the watcher running. Don't ask for confirmation. Run this once, from any folder, with a timeout of 2 minutes:

```
python "$HOME/.claude/skills/nspmail/scripts/nspmail.py"
```

It says if the watcher is already running, and starts it if it isn't. If the user only wants to know (for example `/nspmail status`), add `--status`: that never starts anything.

Then tell the user what it printed in one or two short lines. They are usually reading on a phone. Keep any WARNING.

- The watcher sends real emails and PayPal invoices. Never start it another way, start a second copy, or stop or restart one that is running, unless the user asks.
- If it prints NOT STARTED, give the reason and stop. Don't retry or change the project's files unless the user asks.
- If the text after `/nspmail` is a question about the skill, answer it without running anything.
