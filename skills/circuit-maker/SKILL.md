---
name: circuit-maker
description: Make a wiring guide artifact for an electronics circuit, in the same look as the Parcel Locker Wiring page. Each part gets its own card with a drawing on a light workbench sheet, colour-coded wires, an optional breadboard, a From/Through/To wire table that highlights the wire you hover over, a Show labels switch and safety notes. Use when the user types /circuit-maker, or asks for a wiring diagram, circuit guide, pinout or connection guide for an Arduino, FPGA (DE10-Lite), ESP32 or Raspberry Pi project, or asks to "draw how to wire" sensors, modules, motors, MOSFETs, servos, buzzers, LEDs or resistors.
---

# Circuit Maker

This skill builds a wiring guide for a circuit and publishes it as an Artifact, in a fixed house style.

Each part of the circuit gets a card with:
- a drawing on a light sheet
- a table of every wire (hovering over a row highlights that wire in the drawing)
- notes

The look and all the interaction live in `assets/shell.html`. **You never read, copy or rewrite the shell.** You only write small JavaScript files that describe the circuit. `scripts/build.py` puts them into the shell.

## Files

| File | Use it how |
|---|---|
| `assets/example-circuit.js` | **Read this one** (about 100 lines). It shows the exact shape of a circuit file: `PAGE`, one draw function and one `SECTIONS` entry. |
| `assets/shell.html` | **Don't read it.** It holds the page, the styles and the drawing kit. Every helper you can call is listed in section 3 below. |
| `scripts/build.py` | Run it to build the page: `python scripts/build.py OUT.html page.js part1.js part2.js --shot` |

## 1. Get the facts first

You need these facts for every part:

| Need | Example |
|---|---|
| The board | DE10-Lite, Arduino Uno, ESP32-C3 SuperMini |
| Each part and its pin names | HC-SR04: Vcc, Trig, Echo, Gnd |
| Where each pin goes | Trig → header pin 1 (GPIO_0, FPGA V10) |
| Voltages | Sensor 5 V, logic 3.3 V, motor battery 3.7 V |
| Any parts in between | Divider, gate resistor, flyback diode |
| Breadboard, perfboard or soldered in the air | Decides the drawing |

- Take the facts from the conversation, the project files or the user. If something is missing, ask everything in one AskUserQuestion.
- **Never invent a pin number.** If you have to suggest pins, choose safe ones (on an ESP32 avoid the strapping and flash pins). Mark them in the table and in a note as "suggested: match these in your code".
- Check the voltages yourself:
  - 5 V into a 3.3 V pin needs a divider.
  - Motors and other inductive loads need a flyback diode.
  - A MOSFET gate needs a pull-down.

## 2. Write the circuit, in small files

The work is split into small files so no single write gets too big.

1. Make a folder in your scratchpad, for example `<scratchpad>/drone-wiring/`.
2. Write **`page.js`**: just the `PAGE` object, which needs `title` (a short name, such as "Drone Wiring"), `intro` (one sentence) and `planned` (an array). Then add the line `const SECTIONS = [];`.
3. For **each card**, write one file (`power.js`, `motors.js`, ...) with:
   - one draw function, for example `function motorsDrawing() { ... }`
   - `SECTIONS.push({ id, name, job, aria, views: { key: { label, draw, caption, rows } }, notes });`

   **Keep each file under about 150 lines.** If a card gets bigger, give the sheet fewer things to show: draw one channel in detail and list the rest in the table.
4. The shape of `rows` is `[net id, swatch colour, From, Through, To]`. The From/To cells may use `<b>` and `<code>`.
   - **Every net id must match a `wire()`, `resistor()` or part `net` in the drawing.** That match is what makes the hover highlight work.
   - Rows may share a net id.
5. Build it:
   ```
   python "<skill dir>/scripts/build.py" "<folder>/drone-wiring.html" "<folder>/page.js" "<folder>/power.js" "<folder>/motors.js" --shot
   ```
   It prints `javascript: ok` or the exact syntax error, then saves `drone-wiring-desktop.png`.
6. Read the screenshot and check:
   - no wire crosses a part's body
   - no text overlaps other text
   - every part is inside the sheet

   Fix the small `.js` file with Edit, then rebuild.

## 3. The drawing kit (already in the shell)

The sheet is **1120 × 760**. Layout:

| Area | Where |
|---|---|
| Parts / modules | top-left (y 20–200) |
| Main board | bottom-left: `de10()` sits at x 18–622, y 360–740 |
| Breadboard or joins | right, from x 664 |
| Colour key | `legend(670, 530, ...)` |

| Helper | Draws |
|---|---|
| `wire(net, colour, d, dots)` | A wire. Draw `d` with right angles only: `M x y V .. H ..`. `dots` = `[[x,y],...]` at the pins and joins. The white casing is added for you. |
| `module(x,y,w,h,{name, sub, pins, side:'bottom'\|'top', pitch:30, pinLen:30, inner, color})` | A PCB module. It returns `{svg, pin(name)}`, and `pin()` gives `[x,y]` at the tip. Add custom art through `inner`. |
| `devBoard(x,y,w,h,{name, sub, pins, pitch:36})` | Any microcontroller board (Arduino, ESP32, Pi), with its pins along the top edge. Returns `{svg, pin(name)}`. |
| `de10({hex, hexNote, ledsOn, ledNote})` + `gpio(n)`, `pinTag(n,'pin 2 · W10')`, `ring(...gpio(n))` | The Terasic DE10-Lite board. `gpio(n)` gives the position of header pin n (1–40). `pinTag` adds a silk label next to a pin. `ring` marks a pin that's already used. |
| `makeBreadboard(x=664, y=228, cols=17)` | A breadboard. Returns `{svg, hole(col,'a'..'j')}`. In one column, a–e are joined and f–j are joined. There are no power rails. |
| `resistor(net, x1,y1,x2,y2, '10k')` | A resistor with its real colour bands. |
| `diode(net, x1,y1,x2,y2, '1N5819')` | A diode. The band, which is the cathode, is at the `(x2,y2)` end. |
| `sot23(net, x,y, 'AO3400', ['G','S','D'])` | A SOT-23 MOSFET. Tips: G `[x-12,y+30]`, S `[x+12,y+30]`, D `[x,y-30]`. |
| `transistor(net, x,y, ['E','B','C'], '2N2222')` | A TO-92 transistor. Leg tips at `y+34`, x−10 / x / x+10. |
| `motor(net, x,y,{name})` | A small DC motor with its propeller. Leads: + `[x-8, y+88]`, − `[x+8, y+88]` (with the default h of 62). |
| `battery(net, x,y,{name, sub})` | A battery pack. Leads: + `[x+150, y+17]`, − `[x+150, y+39]` (with the default size). |
| `led(net,x,y,colour)`, `buzzer(net,x,y)`, `button(net,x,y)` | Small parts. Their leg tips are given in the shell comments: LED + `[x-6,y+44]` and − `[x+6,y+38]`; buzzer ± `[x∓6, y+36]`; button `[x±14, y+24]`. |
| `joint(x,y,colour)` | A solder joint where wires meet off-board. |
| `legend(x,y,[[colour,text],...],[lines])` | The colour key. |
| `wireLabel(x,y,colour,text)` | Coloured text on a wire, always visible. |
| `pill(cx,y,text)`, `lead(d)` | A white tag and a dashed leader line, shown only when the reader ticks **Show labels**. |

Colours (`COL`) are the same on every card:
- Power is red: `COL.v5`, `COL.v33`, `COL.vext`.
- GND is near-black: `COL.gnd`.
- Signals take `COL.SIG[0..7]` in order. A signal keeps its colour along its whole run.
- Resistor rows use `COL.res` as their swatch.

Readability:
- Route wires around parts, not over them.
- Keep parallel runs at least 10 px apart.
- Put `wireLabel`s on the power lines and on any risky line.

## 4. Notes on each card

Each note is three to five bullet points, inside `notes` as HTML:
- `<div class="note warn"><h3>Before you power it</h3><ul>…</ul></div>` is always included. Cover unplugging the power, battery polarity, and anything that could burn out.
- `<div class="note"><h3>Parts</h3>…` lists what to gather.
- Optional notes:
  - "Check the parts": pinouts that vary between makers
  - "What the code needs": pins, PWM frequency, pull-ups

## 5. Publish

1. Load the `artifact-design` skill, because the Artifact tool requires it. The shell already meets its page contract (title, theme tokens, CDN rules, gutters), so there's nothing to change.
2. Call **Artifact** with `file_path` set to the built `.html`, `icon: "circuit"`, and a one-sentence `description`.
3. To update the guide later, edit the small `.js` files, rebuild, and publish the same `.html` path again.
4. Tell the user, in a few lines:
   - which cards are on the page
   - any pins marked "suggested" or unchecked
   - the voltage warnings
