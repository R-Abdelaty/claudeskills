---
name: brainrot
description: Open TikTok's For You homepage or Instagram Reels in a separate browser window for each Claude Code turn until stopped.
disable-model-invocation: true
argument-hint: tiktok | reels | stop
---

# Brainrot

Use this skill only when explicitly invoked. A `UserPromptSubmit` hook in `~/.claude/settings.json` recognizes these commands before the model runs and stores mode separately for the current Claude Code session.

- `/brainrot tiktok`: open TikTok's For You homepage for subsequent turns in this session.
- `/brainrot reels`: enable Instagram Reels for subsequent turns in this session.
- `/brainrot stop`: disable the behavior and close the window opened by this skill.

The hook has already acted by the time you see the command; just confirm the mode in one short line. Do not ask the user to run a separate script.

Once enabled, the hooks open a separate default-browser window two seconds after each submitted prompt and close that specific window when the turn ends (`Stop`). Claude Code has no interrupt hook, so after an interrupted turn the window closes when the next prompt is sent. Hook scripts emit no prompt context and make no model or network calls themselves.

If nothing opens, check that `~/.claude/settings.json` has `UserPromptSubmit` and `Stop` hooks running `python "$HOME/.claude/skills/brainrot/scripts/brainrot.py" --hook`, and that the default browser is Chromium-based (it is launched with `--app=`).
