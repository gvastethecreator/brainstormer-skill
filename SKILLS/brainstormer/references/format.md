# ideas.md

Write the text in the user's language. The words before a colon (`Source:`, `New:`…) stay in English: the board translates them. The board has buttons in English and Spanish.

````text
---
title: What else could the recipe app do?
product: Pantry Post
lang: en
date: 2026-12-31
---

# Two people, one dinner, no agreement
Ana and Luis open the app at seven. Each one likes something else, and they scroll until they order pizza.
Source: README.md, "cook for two"

## I001 Vote in turns without seeing
Each one marks what they would eat on the same phone, in secret, and the app shows only what both accepted.
New: today there is one search box and no way to mark a recipe (`search.js`)
Fails: they share no recipe; then it needs a second round with the closest ones
Ask: is it less trouble than talking?
```sketch
--- Ana
- Egg toast | yes
- Lentils | no
--- Luis
- Egg toast | yes
- Lentils | yes
--- Both
+ # Egg toast
+ [Cook it]
```
````

- `# ` is the short name of a situation. Below it, one or two sentences: who, when, what they do today and where it gets stuck.
- `Source:` is the place that shows the limit. `Guess:` is what you suppose about the person. Use one or both.
- `## I001 Name` is an idea. The name says what it does, not a topic. Then one sentence with what a person can now do.

| Line | Content |
|---|---|
| `New:` | What changes from today, and the place you looked at |
| `Fails:` | When it stops helping |
| `Ask:` | The one thing worth finding out by trying it |
| `Status:` | `open` (default), `try`, `keep`, `later` or `no`, then the user's reason |
| `From:` | The ideas it comes from |
| `Demo:` | The stage of its demo, once `demos/I001.html` exists: see [demos.md](demos.md) |
| `Fake:` | What is not real in the demo, separated with `;` |

## Sketches

Up to three moments, up to eight short lines each. Show the change, not the whole screen.

| You write | It draws |
|---|---|
| `--- Today` | A new moment with its caption |
| `# Title` | A heading |
| `- Name \| value` | A row |
| `[Save] [Cancel]` | Buttons |
| `> typed text` | A field |
| `~ photo of the dish` | A picture |
| `60% Progress` | A bar |
| `$ tool run` | A command; the moment becomes a terminal |
| `+ ` before any of them | The new part, in colour |
| Anything else | Text |

Use a `svg` block instead when the idea is visual: a shape, an effect, a movement. It is one `<svg viewBox="0 0 320 200">` on a dark tile (`#1c1c1b`), in about ten elements. CSS animation inside it works; put it in `@media (prefers-reduced-motion:no-preference)`.
