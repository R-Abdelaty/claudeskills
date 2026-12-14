# Diagrams that build intuition

A diagram earns its place if it **changes what the student believes**. A box with the definition written in it doesn't, and neither does a flowchart of the bullet points.

## Find the picture

Start from the misconception, or from the question "but why?".

| The student thinks | The picture |
|---|---|
| "I couldn't find an algorithm, so there is none" | a huge field of dots with one small circled patch marked as tried |
| "It loops, but it's basically an algorithm" | bars climbing past a target line: 49 gets hit, 50 is passed and the bars keep going, until you add a stop rule |
| "To check if two machines are equal, compare them somehow" | two overlapping circles you slide together, with the disagreement shaded. Equal is when the shading disappears |
| "To see if a DFA accepts anything, try strings" | marking that spreads along the arrows from the start state and either reaches the accept state or runs dry |
| "Why exactly 2n − 1 steps?" | a tree that grows with n, with its splits and letters counted separately |

What these have in common:
- **The answer can be seen, not read.** Cover the labels, and the point should still come across.
- **The smallest change flips the answer.** One button adds one arrow, and accept becomes reject. Contrast teaches more than another example.
- **It runs the real method** with a real small case, so the student can do the same by hand.
- **It opens mid-story**, already showing something worth looking at.
- **Labels sit on the thing they name.** No legend.

## Kinds worth reaching for

- **Step through:** a procedure one step at a time, with a verdict at the end. Include the "nothing changed, so stop" step.
- **Slide a value:** one parameter with a visible consequence, such as a limit crossed or an area vanishing.
- **Flip a piece:** tap an edge, bit or cell, and see the result and the notation change together.
- **Two cases side by side:** same question, different instance.
- **Nesting and reuse:** a machine inside a machine, or a method feeding another.
- **A still picture** when motion adds nothing. Not every slide needs a button.

One lesson per diagram. If it needs instructions, it is too complicated. Default to the lecture's own example when it has one.

By subject, as a nudge only:
- **Theory:** tape and state steppers, parse trees, marking, splitting a string for pumping
- **Digital design:** K-map cells that group themselves, carry rippling through adders, a timing diagram you scrub, a number wheel for overflow
- **Databases:** rows flowing through a join, a table splitting under a dependency, closure growing one attribute at a time
- **Networks:** packets on a time axis with loss you can cause, a window sliding, delay built from its parts
- **Media and graphics:** samples on a moving wave, a kernel dragged over a cropped image, draggable control points and matrices
- **Maths and algorithms:** comparisons counted while sorting, a recursion tree, areas for probability, Venn regions

## Building them

Use inline SVG with `assets/kit.js`. Use canvas only for pixels and dense plots.

- Draw in a viewBox about 720 units wide with text at 24 or more, so it stays readable on a phone.
- Keep state in plain variables with one `draw()` that rebuilds the SVG from them. Every control changes state and calls `draw()`.
- Give `Kit.hit` areas generous transparent padding so they can be tapped.
- A worked figure from the lecture can be computed on live: load the crop into a canvas and edit its pixels (data URIs allow `getImageData`).
- Animate only when the movement is the point, and respect `prefers-reduced-motion`.

## Mistakes that have happened

- A label sat on an arrow, or only collided in the final state.
- A drawing spilled out of its area into the text.
- The diagram was cropped to a third of its height on a phone, because its row was allowed to shrink. Give it `aspect-ratio` and `max-content` rows on small screens.
- Crossed-out text on the traps slide couldn't be read.
- A caption said "always one of three things" when the next slides showed a fourth.
