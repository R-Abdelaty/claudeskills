# Designing the look

The old version of this skill had a fixed template, and every deck came out the same. So there is no template, and no example deck to imitate. What carries over is the way of deciding.

## Find the subject's own world

Ask: **what object, machine, document or place does this subject already have?** Then let that one object decide the navigation, the colours, the shapes and the lettering together. The test is whether the look would be wrong for a different lecture. If it would suit any course, it isn't designed yet.

The best sign is navigation that means something. In a deck on decidability, the slides were cells on a Turing machine's tape and the read head pointed at the current one. The deck explained its subject before anyone read a word.

To decide:
1. Write three different worlds for this lecture, each from something concrete in it.
2. Cross out the first if it is what anyone would think of.
3. Take the one whose shapes are also **useful in the diagrams**. A world that is only decoration is clutter.
4. Keep it restrained: one strong idea carried through, not a costume on every element.

Then glance at `history.json`. Reusing a font, a colour, a layout or a whole idea is fine when it suits the lecture. What to avoid is a run of decks with the same predictable result, so if the last few already look like this one, change something that matters. Never pick a worse design just to be different.

How the reasoning goes, not a menu to pick from:

| Lecture | Something real in it | What it could decide |
|---|---|---|
| Sampling and quantization | oscilloscope trace on graph paper | one continuous signal runs through the whole deck; slides are sample points on it |
| Two's complement | a car's odometer rolling over | a number wheel you turn; overflow is the place where it wraps |
| TCP | two people's message log | two columns with time running down; you move by scrolling through the exchange |
| Normalization | a badly kept paper ledger | one table is on screen throughout and gets cut apart slide by slide |
| Probability | a betting slip, a tray of marbles | areas you can fill and compare |

## Decide the structure too

Changing the colours on the same layout still looks like the same deck. Vary the structure: a full-bleed diagram with a caption strip, one picture that transforms from slide to slide, a map you move around, a vertical scroll that follows a process, facing pages, a split of diagram and text. Within a deck, let two or three layouts recur so it feels like one piece, and give the diagram more than half of the space.

Navigation is open as well, but must always show where you are, work with the arrow keys and reach any slide in one click. Beyond about 20 slides, group them and offer search (`Kit.slides` gives you Ctrl K).

## Colour

- Large flat areas of a few real colours from the subject, reaching the edges. Not a pale page with bordered cards on it.
- Colour means something. Give each **section** its own colour, used in its slides, its navigation and its rows in the summary sheet.
- Keep green and red for right and wrong, accept and reject, and use them for nothing else.
- Dark theme: change the page and the text, but keep the diagram areas and their drawings the same colours. Then every drawing only has to be right once.

## Type

- A display face with some character that fits the world, a plain readable one for text, and a serif italic for maths. Choose them for this deck, not out of habit.
- Load from Google Fonts with good system fallbacks, so it still works offline.
- Body text 17 to 19px on a laptop. Nothing under 13px, including text inside diagrams on a phone.

## Leave out

Anything that doesn't help someone revise: cards inside cards, pills, dotted backgrounds, gradients, drop shadows, progress bars, icons, taglines, small capital labels above titles, numbered section tags, hints that explain the interface. If a slide looks empty, make the diagram bigger instead of adding something.

## design.json

Write this before any CSS. Building with `--log` saves it to `history.json` for reference.

```json
{
  "course": "Theory of computation", "topic": "Decidability, quiz 9",
  "world": "a Turing machine and its tape",
  "why": "the machine is what decides, so moving the head is moving through the deck",
  "nav": "strip", "layout": "split",
  "ground": "#ffd54a", "fonts": ["Gabarito", "Figtree", "STIX Two Text"]
}
```

- `nav` and `layout`: one or two words for the family (strip, sidebar, map, dial, index, scroll; split, full-bleed, morph, spread).
- `ground`: the colour that covers the most area. `fonts`: the display face first.
- `"skip": ["traps"]` drops a review slide the user didn't want.
