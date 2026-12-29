# claudeskills

This repo syncs my custom Claude skills between my laptop and my home PC.

**Custom skills only.** If I didn't make it, it doesn't go in here. Public skills, plugins and Anthropic's built-in skills get installed from their own source on each machine.

## Skills

| Skill | What it does |
|---|---|
| [brainrot](skills/brainrot/SKILL.md) | Opens TikTok or Reels while Claude works and closes it when the turn ends |
| [circuit-maker](skills/circuit-maker/SKILL.md) | Makes a wiring guide page for an electronics circuit |
| [justbuild](skills/justbuild/SKILL.md) | Makes a 3D model with only Try it and manufacturing checks, no other extras |
| [lazy](skills/lazy/SKILL.md) | Makes code look hand-written by a slightly lazy human |
| [lecture-explainer](skills/lecture-explainer/SKILL.md) | Turns a lecture and its solved assignments into one study page |
| [lecture-summarizer](skills/lecture-summarizer/SKILL.md) | Turns lecture slides into an interactive HTML revision deck |
| [nspmail](skills/nspmail/SKILL.md) | Tells me if the NspMail watcher is running and starts it if it isn't |
| [polish](skills/polish/SKILL.md) | Applies my simplicity standard to a design or build |
| [print](skills/print/SKILL.md) | Makes printable PDFs of exams and worksheets with room to write answers |
| [shutdown-pc](skills/shutdown-pc/SKILL.md) | Shuts down the PC after 10 seconds |

## First time on a machine

In PowerShell:

```powershell
git clone https://github.com/R-Abdelaty/claudeskills.git "$HOME\claudeskills"
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force "$HOME\claudeskills\skills\*" "$HOME\.claude\skills\"
```

Then start a new Claude session so it picks up the skills.

Extra setup:

- **print** and **lecture-summarizer** need Python packages: `python -m pip install pymupdf pillow`
- **brainrot** needs two hooks in `~/.claude/settings.json`, one under `UserPromptSubmit` and one under `Stop`. Both run this command, with the machine's own username in the path:

  ```
  python "C:/Users/<username>/.claude/skills/brainrot/scripts/brainrot.py" --hook
  ```
- **nspmail** only works on the PC that has the NspMail project set up. If the project is in another folder, set `NSPMAIL_DIR` to it. Run the watcher on one PC only, or authors could get everything twice.

## Get the latest skills

```powershell
git -C "$HOME\claudeskills" pull
Copy-Item -Recurse -Force "$HOME\claudeskills\skills\*" "$HOME\.claude\skills\"
```

This overwrites the installed copies of these skills, so push any local changes first. Other installed skills aren't touched.

## Send a new or changed skill

Pull first, then copy that one skill into the repo and push. For example, for `lazy`:

```powershell
git -C "$HOME\claudeskills" pull
Copy-Item -Recurse -Force "$HOME\.claude\skills\lazy" "$HOME\claudeskills\skills\"
git -C "$HOME\claudeskills" add -A
git -C "$HOME\claudeskills" commit -m "Update lazy"
git -C "$HOME\claudeskills" push
```

## Rules

- Copy skills in one at a time. Never copy the whole `~/.claude/skills` folder, because it also holds skills I didn't make.
- Inside a skill, write paths as `$HOME/.claude/skills/...` and not `C:/Users/<username>/...`, so they work on both machines.
- No passwords, API keys or tokens.
- When adding a skill, add it to the table above.
