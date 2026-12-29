---
name: justbuild
description: Make or change a 3D model with the 3D Builds artifact and stop there. Keeps only the modelling, the Try it tab and the manufacturing checks, and leaves out stress tests, simulations, build steps, cut lists, safety check runs, custom tabs and suggestions unless asked for. Use when the user types /justbuild, or asks for a 3D model, CAD part or 3D print and says to just build it, just model it, or skip the extras.
---

# Just build

Build the design with the **3D Builds** artifact type, but do only the three things below. This is the user's standing choice, so don't ask them to confirm it.

Follow the type's own instructions for how to do the work (`list_types` with "3D", then `create_from_type` or `describe_type`). Where they say to add something extra unasked, this skill wins and you skip it.

## Do these

1. **The 3D model.** Give it full effort: real shape, right sizes, sensible materials, named parts and adjustable main sizes. Skipping the extras is not a reason for a plainer or rougher model. Still fix build errors and overlapping parts.
2. **Try it.** Every new design gets one Try it tab that shows it doing its job. When a change affects it, update it.
3. **Manufacturing checks.** Check the model against how it will be made, then fix what fails:
   - 3D printing: does it fit the bed, print without trouble, and have walls thick enough?
   - Parts that grip, snap, slide or turn: are the clearances right?
   - Other processes: can that process actually make this shape?

If you don't know how it will be made, or a size it must fit, ask once, in one question card. If they've already told you, or it's in memory, don't ask.

## Skip these unless the user asks

- Stress tests and other simulations
- Written Build it steps, cut lists, shopping lists, wiring and sewing steps
- The separate safety check, and the offer to run one
- Custom tabs with sliders or figures
- Extra scenarios, design variants and saved views
- Ideas for the + menu: leave `suggest` in `design.json` empty. If the tools refuse that, list only Try it
- Closing offers, such as help getting it made, and lists of next steps

If you use background agents, don't start a build agent or a simulation agent, and tell the others to follow this skill.

If the user asks for one of these, do that one only. It doesn't switch the rest back on.

The page has its own buttons for Build it, export and tests. Leave them alone, and don't explain them unless asked.

## Always keep

- The type's rules on what not to design.
- Honest `risks` and `couldInjure` values in `design.json`.
- Your own judgement about hazards. Design out any you caused. If a real one is left, say so in one sentence.
- Honesty about strength. Nothing was stress tested, so never say it will hold a load. If it carries real weight or force, say in one sentence that its strength is untested.

## Finish

Reply in two or three sentences: what you built, what the manufacturing checks found or changed, and any warning from above. Then stop.
