# ideas.md

Write the text in the user's language. The words before a colon (`Source:`, `New:`…) stay in English: the board translates them. The board has buttons in English and Spanish.

````text
---
title: What else could the recipe app do?
about: Pantry Post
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

- `title` is the question of the session. `about` is the product, the problem or the thing it is for.
- `# ` is the short name of a starting point: a situation, a cause, or what a design could lead with. Below it, one or two sentences that make it concrete.
- `Source:` is the place that shows it: a file, a measure, the user's words. `Guess:` is what you suppose. Use one or both.
- `## I001 Name` is an idea. The name says what it does, not a topic. Then one or two sentences: what a person can now do, which link it cuts, or what you see first.

| Line | Content |
|---|---|
| `New:` | What is different from today or from the usual answer, and the place you looked at |
| `Fails:` | When it stops helping |
| `Cost:` | What it takes or what it makes worse, when that could decide. Optional |
| `Ask:` | The one thing worth finding out by trying it |
| `Status:` | `open` (default), `try`, `keep`, `later` or `no`, then the user's reason |
| `Found:` | What the trial showed, with its number or its surprise |
| `From:` | The ideas it mixes, varies or needs first |
| `Demo:` | The stage of its demo, once `demos/I001.html` exists: see [demos.md](demos.md) |
| `Fake:` | What is not real in the demo or the look, separated with `;` |

## Sketches

Up to three moments, up to eight short lines each. Show the change, not the whole screen.

| You write | It draws |
|---|---|
| `--- Today` | A new moment with its caption |
| `# Title` | A heading |
| `- Name \| value` | A row |
| `[Save] [Cancel]` | Buttons |
| `> typed text` | A field |
| `~ photo of the dish` | A picture that is only context. If the picture is the idea, use `svg` |
| `60% Progress` | A bar |
| `Order -> x Email -> + Ticket` | A chain. `x ` crosses out the link that the idea cuts, `+ ` lights the one it adds |
| `$ tool run` | A command; the moment becomes a terminal |
| `+ ` before any of them | The new part, in colour |
| Anything else | Text |

Use a `svg` block instead when the idea is a drawing: a shape, an effect, a movement, a mark. It is one `<svg viewBox="0 0 320 200">` on a dark tile (`#1c1c1b`), in about ten elements. CSS animation inside it works; put it in `@media (prefers-reduced-motion:no-preference)`.

## Looks

An idea for a design is shown as a design. Write `looks/I001.html`, one complete page, and no sketch block. The board shows it at 1280 by 800; opened, it fills a wider or narrower space, so use units that scale with the window.

- Draw only the first screen, at full quality: real headline, real content, real proportions. No grey boxes, no "lorem ipsum" and no notes about the design inside it.
- Give each look its own structure, type, colour and movement. If you could turn one into another by changing its CSS, they are one idea.
- The thing leads. Show it working in the largest area, with its real results; words explain what the picture cannot.
- Movement is CSS only, inside `@media (prefers-reduced-motion:no-preference)`. The first frame and the still version already show the idea. Scripts do not run. Everything is offline: keep fonts and pictures beside it in `looks/`. A system font is fine for a look.
- If an example case is invented, name it in `Fake:`.
- Forty to a hundred lines are enough. Look at them together before you show them: if two look like the same site, replace one.
