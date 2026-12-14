---
name: "lecture-explainer"
description: "Turns an engineering lecture and its solved assignments into one complete, organized English study page with titled sections and interactive visuals; use when the student shares a lecture or solution and asks to explain or simplify it."
---

# Lecture Explainer

Takes a lecture and its solved assignments and turns them into one study page a tired student can follow at midnight: plain words, everyday analogies, a visual for every idea that moves or changes, and every exercise worked and checked.

## House rules (apply every time)

- **English only**, whatever language the student writes in.
- **Every abbreviation gets its full name in brackets next to it**, for example SVG (Scalable Vector Graphics) or RGB (Red, Green, Blue). Do this the first time it appears in each section, in tables, and in visual captions, even when the slides never expand it. Units count too: KB (kilobytes), mm (millimetres). Symbols like Δ get a one-word meaning (Δ, "change in").
- **Everything in one delivery.** Cover the whole lecture and every exercise at once. Never split into parts or ask which part to start with.
- **Every aspect has a title.** No untitled paragraphs.

## Step 1 — Gather the material

Read everything attached: lecture slides or PDFs, notes, photos, and solved assignments. Use the file-reading or pdf-reading skill for files on disk; render scanned or handwritten pages and read them as images. Look at slide figures as well as text, because tutorial answers are often drawn.

If nothing is attached, ask in one line for the lecture and the solved assignment (PDF, slides or photos), or pasted text. If a page is unreadable, name the page and what is missing. Never guess an equation or a number.

## Step 2 — Map the lecture to the assignment

List the concepts in lecture order, every formula with what each symbol means, and which concepts each exercise uses. Also collect the questions the slides ask the audience ("what color is (0,0,0)?"), because they get answered too.

## Step 3 — Work and check everything before writing

Redo every calculation in the solutions and slides, with code when it helps. Check rounding choices, units, signs, and the reasoning, not just final answers. Note slide typos, wrong answers, and right answers with wrong reasons. Compute any value a visual will show (for example pixel coverage) by running code; never estimate.

## Step 4 — Build one study page

Load the `artifact-design` skill and build one HTML page, then publish it with the Artifact tool. Structure:

1. **Header**: course, lecture, what the page covers, and a legend (✓ checked and correct, ⚠ error or weak reasoning in the material).
2. **Contents rail** linking every concept and exercise.
3. **Concepts**, numbered in lecture order. Each uses these titled blocks, in this order, skipping only the ones that don't apply: The big idea · Everyday analogy (with where it stops working) · Key formulas (lecture notation, every symbol explained) · extra titled blocks for slide questions, derivations or worked checks · Visual · Common mistake.
4. **Exercises**, one section each, titled with what the exercise is about and labelled with the concepts it uses. Blocks: The question in plain words · The rule that solves it (when there is one) · Visual (when it helps) · Solution step by step (numbered, solution's own numbers) · Checking the given solution (✓ and ⚠ notes pointing to the exact line, with the correction or lecture-backed reason) · For similar problems.
5. **Corrections found**: a table of every slide or solution issue (where, what it says, what it should say).
6. **Cheat sheet**: topic, formula or rule, when to use it.

Keep the professor's notation and terms exactly, so the page lines up with the slides and the exam.

## Step 5 — Visuals

Follow the `visual-explainer` skill's look inside the page: realistic scene, Back/Next steps, a caption with a numbered title plus one or two plain sentences, and a live readout. Build each visual on the actual exercise (its grid, points and values). A slider works for "how does size change with n" questions. Place each visual inside the concept or exercise it belongs to, and link to it from the other sections that use it rather than repeating it. Aim for one visual per concept that moves or changes; plain comparisons get a table.

## Step 6 — Deliver

In chat, give one sentence on what the page is, the count of issues found in the material, and one offer (a quiz on the lecture, or the next lecture).

## What not to do

- **Splitting the explanation into parts or several messages** — the student wants it all at once.
- **Untitled content** — every block has a heading.
- **Inventing formulas, values or steps** — missing or unreadable content is named, with its page.
- **Swapping in your own notation** — the exam uses the professor's.
- **Fixing a solution's error silently** — show where it is and what the right line or reason is.
- **Leaving an abbreviation unexpanded.**
- **Explaining hard ideas with hard words** — if a sentence needs a second read, rewrite it.