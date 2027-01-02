# Demos

Write `demos/I001.html` in the session folder, set `Demo:` in the idea to one of these stages and build again. The stage is the frame: title, question, controls, reset, limits, keyboard, phone and reduced motion. You write only the experiment, as a fragment: `<style>`, markup and `<script>`, without `<html>`, `<head>` or `<body>`.

| Stage | Use it when the idea | You write |
|---|---|---|
| `play` | Changes a result with a few settings: effects, generators, layouts, sound | The result, and `stage.controls` |
| `compare` | Improves something that exists | The same thing twice: `slot="today"` and `slot="idea"` |
| `journey` | Is a flow with moments | One element per moment, with `data-step="Name"` |
| `terminal` | Belongs to a command line, an API or an agent | The commands, and what each one changes on screen |

Use `Demo: page` only when the idea needs the whole screen, such as a landing, a game or a full editor. For a design, start from its look and make it respond: the first screen complete, on a phone too. Then write one complete HTML file with its own reset and limits.

## When there is nothing to look at

A solution may need a check and not a demo: measure the link it cuts, run a script on a copy, search how often the case happens. Keep the script in `checks/I001.*`, leave `Demo:` out and write `Found:` with what you ran and the number it gave. A check that could not say "no" proves nothing.

## Where it fails

Every demo has one more action, which puts the experiment in the case that `Fails:` describes. The frame adds the button and marks the text:

```html
<script>stage.fail(() => { /* two people with nothing in common, an empty list, a value too large */ });</script>
```

Let the real logic of the demo produce the bad result. Do not write a message that says it failed.

## play

```html
<style>.out{width:320px;height:320px;background:#c9b6e4}</style>
<div class="out" role="img" aria-label="Preview"></div>
<script>
  const out = document.querySelector(".out");
  stage.controls({
    round: { label: "Roundness", min: 0, max: 160, value: 40, unit: "px" },
    tone: { label: "Tone", options: ["Warm", "Cold"] },
    turn: { label: "Rotate", value: false },
    name: { label: "Name", value: "Sample" },
  }, (v, changed) => {
    out.style.borderRadius = v.round + "px";
    out.style.rotate = v.turn ? "12deg" : "0deg";
  });
</script>
```

Numbers make a slider, `options` a choice, `true`/`false` a switch, text a field. The function runs at the start, on each change and on reset. Two to five controls.

## compare

```html
<div slot="today">…what people do now…</div>
<div slot="idea">…the same content with the idea…</div>
<script>stage.onReset(() => { /* back to the first state */ });</script>
```

Keep `<style>` and `<script>` outside the two slots. Use the same content on both sides. When one side is used, move the other too, so the difference is felt and not read. A phone shows one side at a time.

## journey

```html
<section data-step="Draft">…<button type="button" id="save">Save</button></section>
<section data-step="Saved">…</section>
<script>
  stage.lock(1);
  save.onclick = () => { stage.lock(1, false); stage.go(1); };
  stage.onReset(() => stage.lock(1));
</script>
```

`stage.go(n)`, `stage.next()`, `stage.lock(n, true|false)`, `stage.onStep((n, name) => …)`. Steps count from 0. Reset returns to the first one.

## terminal

```html
<ul id="files"></ul>
<script>
  stage.terminal({
    state: { files: ["a.txt"] },
    commands: {
      "add": (args, s) => args[0] ? { text: "Added " + args[0], state: { files: [...s.files, args[0]] } } : { text: "add needs a name", bad: true },
      "list": (args, s) => s.files.join("\n"),
    },
    draw: (s) => files.replaceChildren(...s.files.map((f) => Object.assign(document.createElement("li"), { textContent: f }))),
  });
</script>
```

Two to five commands. Each one becomes a button too. `const term = stage.terminal(…)` gives `term.run("add")`, which types a command: use it to show the failure. Nothing runs outside the page.

## In every stage

- `stage.controls` works in all four stages and stays visible in every step. In `compare`, use it for settings that move both sides.
- `stage.onReset(f)` restores what your script changed. Controls, steps and terminal state restore themselves.
- `stage.say("…")` tells screen readers about a change that is only visual. `stage.calm` is true when the person asked for less motion.
- The page behind the experiment is dark grey (`#1b1b1a`). Give the experiment the look of the product, not of the frame.
- Do not write the title, the question or the limits inside the demo: the frame shows them.
- It must work offline: no network, imports or packages. Use `textContent` for typed text.
- Sample data only. Never present an export, payment, account or result as real: name it in `Fake:`, in a few words each.
