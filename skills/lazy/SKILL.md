---
name: lazy
description: Make code look hand-written by a slightly lazy human. Mixes camelCase and snake_case, shortens names the way someone tired of typing would (btn, cnt, usr, tmp), and sprinkles extra spaces and blank lines where they are harmless, without breaking the code. Use when the user types /lazy, optionally followed by files or folders, or asks to make code "look less perfect", "less AI-written", or "lazy".
---

# /lazy

Rewrite code so its naming and spacing look like a real, slightly lazy person wrote it. The code must still behave exactly the same afterwards.

## What to work on

- `/lazy <files or folders>`: apply to those files.
- `/lazy` with nothing after it: apply to the files changed or created in this conversation. If there are none, apply to the uncommitted changes (`git diff --name-only` plus untracked source files). If there is still nothing, ask which files.
- If the user asks for new code "lazy style", write it this way from the start.

Only touch source files (code, scripts, styles). Leave lockfiles, generated files, binaries, `node_modules`, build output and vendored code alone.

## 1. Messy naming

Pick roughly 40-60% of the names you're allowed to rename (see the safety list) and change them. Leave the rest alone so it looks inconsistent, not systematically restyled.

**Mix casing styles.** In a snake_case language (Python, Ruby, C), switch some names to camelCase: `user_count` -> `userCount`. In a camelCase language (JS, TS, Java, C#, Go), switch some to snake_case: `totalPrice` -> `total_price`. Now and then use an odd mix like `getUser_data` or `max_Len`. Don't do this to every name.

**Shorten like you couldn't be bothered.** Examples:
- `button` -> `btn`, `count` -> `cnt`, `number` -> `num`, `index` -> `idx` or `i`
- `user` -> `usr`, `message` -> `msg`, `response` -> `res` or `resp`, `request` -> `req`
- `temporary` -> `tmp`, `value` -> `val`, `result` -> `res`, `element` -> `el`
- `configuration` -> `cfg` or `conf`, `password` -> `pw` or `pass`, `database` -> `db`
- `calculate_total_price` -> `calcTotal` or `calc_tot`, `handleSubmitButtonClick` -> `onSubmit` or `handleClk`
- loop variables -> `i`, `j`, `x`, `item` -> `it`

Keep the shortened names readable enough to guess. Don't shorten two different names to the same thing in the same scope (no collisions, no shadowing).

**Rename consistently.** Every rename must be applied to every reference in every file that uses it: definitions, calls, imports, destructuring, keyword arguments, docstrings/comments that mention it. Search the whole project for each name before renaming it.

## 2. Messy spacing

Add a little randomness, sparingly (a handful per file, not every line):
- an extra space before or after `=`, `+`, `,`, `:` or inside brackets: `x  = 5`, `foo( a, b)`, `[1,2 , 3]`
- a missing space where style guides want one: `a=b+1`, `if(x)`
- a double blank line between some statements, or no blank line where one would usually be
- a trailing space at the end of a few lines
- an extra blank line at the end of a block

## Safety rules (never break the code)

Do NOT rename:
- anything exported or used outside the files you were given (public API, module exports, CLI flags, HTTP routes, env var names), unless the user pointed you at the whole project and you update every use
- names a framework or language requires: React components (must stay PascalCase), hooks (must start with `use`), `__init__`, `main`, `setUp`, `toString`, lifecycle methods, test functions that must start with `test_`, Django/ORM model fields, DB column names, serializer keys
- keys of objects/dicts that become JSON, form field names, HTML ids/classes referenced in CSS or JS, CSS custom properties, anything read by string (`getattr`, `obj["name"]`, reflection)
- names from libraries, the standard library, or overridden methods
- anything inside string literals, regexes, SQL strings, or templates

Do NOT add spaces:
- inside string literals, template strings, regexes, or comments that are parsed (shebangs, `# type:`, `// eslint-`, pragmas)
- in a way that changes indentation in indentation-sensitive files (Python, YAML, Makefiles, Haskell); only add spaces mid-line or add blank lines there
- inside Markdown code fences that are executed, or in heredocs
- where a space changes meaning (`a ++b`, `x - -y` in some cases, Go's `:=`, C macros, shell `VAR=val`, shell `[ ]` tests)

## After editing

1. Run whatever check the project has: tests, a build, a linter in non-fix mode, or at least a syntax check (`python -m py_compile`, `node --check`, `tsc --noEmit`, `go build`). Do not run an auto-formatter, since it would undo the mess.
2. If something broke, fix the rename or spacing that caused it and check again.
3. Tell the user, briefly, which files changed, a few example renames (`calculateTotal` -> `calc_tot`), and whether the check passed.
