---
name: lecture-summarizer
description: Turn attached lecture slides (PDF, or PPTX via LibreOffice) into one self-contained HTML revision deck, with a look designed from scratch for that subject, uncluttered slides, and diagrams the student can play with to build intuition. Includes every critical definition, formula and method, model exam answers, a one-page summary, common traps and practice questions. Use when the user attaches lectures and asks for a revision, summary, recap, cheat sheet or study deck, mentions an upcoming quiz or exam on them, or invokes /lecture-summarizer.
---

# Lecture summarizer

Make **one local `.html` file**: a slide-style revision deck for someone who has already seen the material and has an exam soon, and who may still not understand it. Four things make it good:

1. **It is one explanation, told in order.** Read front to back, it sounds like a good tutor taking a confused student through the topic: each slide picks up where the last one stopped, and the titles alone read as the outline of that explanation. It is not a stack of separate slides with clever headings.
2. **It teaches with pictures.** Each idea gets the one diagram that makes it click, and the student can poke it.
3. **It is uncluttered.** One idea, one picture and a few lines of text per slide.
4. **It looks like its subject.** There is no house style and no template. Each deck is designed around its own lecture, and `history.json` keeps past looks so you can see when they start to feel the same.

## Defaults

- **Scope:** exactly what the user said. "Slides 1 to 10" means nothing from slide 11 on, even if it is interesting. Say in the report what was left out. With no scope given, cover every attached lecture except admin slides.
- **Length follows what the student already knows.** "I have a general idea, make it brief": about 12 slides, only the points people get wrong. "Bite sized": one small step per slide. "I know nothing about this": a full deck that assumes no earlier lecture stuck. If they said nothing, assume they were lost in the lecture.
- **Output:** the folder the user names. Otherwise `uni bs/<course> <exam>/` if `uni bs/` exists in the working directory, otherwise the working directory. Name it `<Course or exam> <topic> revision.html`. Don't publish it unless asked.
- **Explicit requests win** over everything here: length, theme, "same style as last time", printable.

## Workflow

Keep the task list current. Work in the scratchpad (`WORK`). Run scripts with a Python that has PyMuPDF and Pillow, always with `-I` (on the laptop: `$HOME/AppData/Local/Programs/Python/Python311/python.exe`; elsewhere, whichever `python` has both).

### 1. Read the lecture properly

`python -I scripts/extract.py WORK L1="…/Lecture 1.pdf" L2="…"`

Read all of `WORK/text/`, and look at every contact sheet in `WORK/sheets/`, since drawings and tables often hold what the text misses. A short PDF can be read directly with the Read tool instead.

While reading, list:
- what the exam will actually ask for (definitions to state, methods to carry out, things to prove or calculate)
- **what the lecture leaves blank**: "describe…", "why?", exercises with no solution. Answer these; they are the likeliest exam questions
- **every letter, signal, abbreviation and keyword**, with what it is, who sets it and what it does. Students ask about these more than anything else
- the practice assignments and sample exams, if they are in the folder: which slide lets the student solve which exercise. A type of exercise no slide prepares them for is a gap
- mistakes in the slides. Recompute every number and check every claim
- where a student would go wrong, and the wrong belief behind it

### 2. Choose the diagrams

Read [references/diagrams.md](references/diagrams.md). For every slide, finish this sentence: *"Students think ___, but this picture shows ___."* If you can't, the slide needs a different picture or should merge with another.

Then **write the storyline before any HTML**: the slide titles in order, each with the one sentence that links it to the slide before ("Now that every set is a plain list, we can …"). Read the titles alone, top to bottom. They must read as the outline of one explanation a struggling student could follow. If a title only makes sense after looking at its diagram, or the jump from one slide to the next needs a missing step, fix the order or the wording now.

### 3. Design the look

Read [references/design.md](references/design.md) and `history.json`. Decide the look from the subject, then write it down in `WORK/design.json`. Do this after the diagrams, because the look has to serve them.

### 4. Write the deck

Write `WORK/deck.html`, a complete HTML document with your own CSS and layout. The only shared code is `assets/kit.js`: drawing helpers, slide routing, search and flashcards, with no styling. Include it with `<script src="kit.js"></script>`; the build inlines it. Read its header comment for the API.

Each slide is `<section id="…" data-t="Short name">`. Mark the three review slides with `data-role="sheet"`, `"traps"` and `"practice"`.

To use a figure from the lecture, crop it (`scripts/crop.py`, usage in its header) and write `src="img:name"`. Crop photos, real data and anything where the original matters. Redraw everything else, because a redrawn diagram matches the deck and can be interactive. Always look at the crop review sheet.

### 5. Build and check

`python -I scripts/build.py WORK "<output path>"`

It inlines everything and fails on missing figures or broken links. It also writes `WORK/preview.html`, the same deck with the checker added.

Then check it in the browser. A new deck always gets this check:
1. Serve `WORK` with a temporary `.claude/launch.json` entry (`python -m http.server`), and open `preview.html`. Keep other entries in that file.
2. Run `await deckCheck()` at about 1536×864, 1366×700 and 393×852. Fix what it reports. "Who is c9?" lists names in a diagram that the slide's text never mentions: explain each one, unless the drawing itself already makes it obvious, such as a state's name inside its circle.
3. **Read the titles in order** and check they still tell one connected story. **Look at every slide.** Then run every interactive one to its **end state, down both branches**, since the final frame is where labels collide and wrong verdicts show. Check that each verdict is actually correct.
4. **Read each slide cold**, as someone who opened the deck on that slide, and ask it the questions in "Answer the next question" below. Fix any slide that can't answer them by itself.
5. Check light and dark if the deck has both.
6. Fix, rebuild and look again at what changed. Then run the build once more with `--log` to record the look in `history.json`, stop the server and remove the launch entry.

### 6. Report

Give the file, what it covers and what was left out. Name the diagrams worth playing with. State plainly what did **not** come from the lecturer (filled-in answers, your own examples, practice questions) and any slide mistakes. If time is short, say which slides to do first.

## Changing a deck later

Students come back with "add z to this slide". Find the slide from their screenshot, then:

- Edit the **finished file**. The scratchpad source may be older or gone, so compare before trusting it. Keep a backup, and replace exact text that occurs once.
- Fix the cause, not just the request. "Show z here" means the slide hid its result; "put the table under the K-map" means the reader couldn't see where the values came from. Look for the same gap on the neighbouring slides, and mention it or fix it.
- Test that slide again at the three sizes and in every state, then remove the preview files.
- If the deck is also online as an artifact, check that its current version matches the file you started from, then update it too.

## Answer the next question

These are real questions students asked while reading finished decks. Every one means a slide left something out. Answer them on the slide **where they come up**, not a few slides earlier, because decks get opened in the middle.

- **"Who is w?"** Every letter, signal, abbreviation and unit visible on a slide, **including inside the diagram and the code**, is explained on that slide in a few words: what it is, and who sets it. "w: the start signal, 1 for one cycle, comes from outside". If the same letter meant something else earlier, say so.
- **"Where did those 1s come from?"** Anything worked out from something else (a K-map from a state table, equations from a K-map, gates from equations, a parse tree from rules) is shown **beside its source**, with the two linked so that pointing at one lights up the other.
- **"Why do we need this?"** Say what goes wrong **without** it before saying how it works: let go of the button and the counter starts again, so something has to remember. If you can, let the student remove the part and watch it fail.
- **"What turns it off?"** For anything that changes, say what causes it, whether it happens **now or at the next step**, and what ends it.
- **"Isn't 0 off?"** Point out every convention that goes against common sense, such as active-low signals, Z being different from 0, or an output written on an arrow, and give the reason.
- **"Why that one?"** A chosen number, split, string or case needs its reason. Turn units into something real: 100 Hz means one tick is 0.01 s, so a count of 18 is 0.18 s. Then show a second choice, so it doesn't look like magic.
- **"What's the difference between X and Y?"** Put lookalikes side by side with the one test that tells them apart: a register and a flip-flop, OUT and BUFFER, two muxes in one circuit.
- **"How do I know from the question?"** Match the wording in a question to the method, format or type it wants.
- **"What are we even trying to prove?"** Start a proof slide with three lines: what we are given, what we must produce, and why producing it settles the question. If a result is a tool for a later question, name that question.
- **"Give me all the syntax."** When the lecture has code, include one card with every line needed to write an answer from an empty page, in order: the imports, the declarations and the closing lines too. Mark what is optional, and say when each part is needed.
- **"Where is this in the deck?"** Link a code line to the slide with its diagram, and the diagram back to its code (`data-go`).

This does not mean more text. Put a name on the thing it names, let the picture show the cause, and cut a general sentence to make room for a specific one.

## Writing the slides

- **Budget:** about 80 words of text beside a diagram. If it runs over, split the slide or let the picture say it. Never repeat in text what the diagram already shows.
- **Titles carry the story.** Say plainly what this slide teaches and where it sits in the sequence, in the student's own words: "Step 1: write out every set in the box as a plain list", "Now combine two sets: complement, ⊕ and ×", "Putting it together: sample question 2". Not a topic label ("Emptiness"), and not a rhetorical or clever question ("Is the statement even well-formed?"): a student skimming the titles must know what each slide is about without looking at its diagram. The short name in the navigation can be the topic.
- **Each slide starts from the one before.** Its first sentence links back and says what this slide adds and why the student needs it now ("Most questions also say *calculate its cardinality*, so next: counting"). No slide may start cold.
- **The words explain; the diagram shows.** The text must make sense on its own, so the student never has to decode the picture to find out what the slide is about. The diagram is where they see it happen and try it.
- **Order on the slide:** the link from the previous slide, then the definition in the lecturer's wording (it gets marked against that), then the idea in one plain sentence, then the method.
- **One highlighted phrase** per slide: the one to remember if everything else is forgotten.
- **Methods are written as the exam answer**, in the exact form the student should reproduce, including the sentence that earns the last mark (why it halts, units, the conclusion).
- **Say what the student would say.** Plain words, short sentences, no motivation paragraphs, no slogans.
- **Don't overclaim.** "Always", "only" and "exactly" must be true. Re-read each one.
- **Label additions** quietly on the slide ("The perfect-square example is added"), along with the source ("Lecture slide 4").

## What every deck contains

How they look and where they sit is up to the design.

- **An opening** that shows the central idea of the whole topic working and says, in a sentence, the route the deck will take. Not a title card or a table of contents.
- **The lecture's ideas**, one per slide, in an order that builds: each slide uses what the earlier ones taught, and later slides refer back to them by name. Use as many as the material needs: about 18 for a short quiz, 8 to 14 per lecture for a midterm.
- **A recipe slide** when several questions share one method: the shape of the answer, before the specific cases.
- **Summary sheet:** one compact view of everything, plus how to tell which method a question wants.
- **Traps:** the wrong belief beside the correction, both easy to read. No strikethrough.
- **Practice:** one question at a time with a hidden answer. Include quick checks with **new** numbers, and full exam-style questions that are **variations** the lecture didn't solve but its methods can.
