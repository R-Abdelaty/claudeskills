---
name: "polish"
description: "Apply Ramy's simplicity standard to a design or build. Use when the user types /polish or says \"polish it\", \"polish this\" or \"make it Linear-level\"."
---

# Polish

Apply this standard to whatever is being built or reviewed in the current conversation (UI, code, docs, architecture). If nothing is specified, apply it to the most recent piece of work.

## The standard

Make it as polished as Linear's website or Apple Notes: simple purpose, simple architecture, simple design, simple implementation.

- Cut taglines, helper text and secondary labels. If a screen needs them to make sense, fix the layout instead.
- Every decision should improve user experience (UX), developer experience (DX) and agent experience (AX) at once.
- Don't break anything: keep existing behavior working, and verify after changes.

## How to apply it

1. Name the single purpose of the thing in one sentence. Remove anything that doesn't serve it.
2. Simplify structure before styling: fewer components, fewer layers, fewer options.
3. Strip copy to the minimum; let layout, hierarchy and spacing carry meaning.
4. Check each change against UX, DX and AX. If it helps one and hurts another, find a different option.
5. Test that everything still works, then show the result with a short note on what was cut and why.