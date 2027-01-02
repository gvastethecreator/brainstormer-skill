#!/usr/bin/env python3
"""Builds the idea board from one text file. Python 3.10+, standard library only.

    python board.py <session folder>        reads ideas.md, looks/ and demos/, writes index.html and pages/

`error:` means that nothing was written. `check:` names something to correct.
"""
from __future__ import annotations

import base64
import html
import json
from pathlib import Path
import re
import sys
import zlib

ASSETS = Path(__file__).resolve().parent.parent / "assets"
STAGES = ("play", "compare", "journey", "terminal", "page")
STATUSES = ("open", "try", "keep", "later", "no")
FIELDS = ("New", "Fails", "Cost", "Ask", "Found", "Fake", "From", "Demo", "Status")
WORDS = {
    "en": {"today": "Today", "idea": "With this idea", "reset": "Start over", "isReset": "Started over", "break": "See it fail", "unknown": "Unknown command. Try:", "command": "Command", "steps": "Steps", "sketch": "Sketch",
           "New": "What is different", "Fails": "Where it fails", "Cost": "What it costs", "Ask": "Still open", "Found": "What the trial showed", "Fake": "Not real here", "From": "Comes from", "why": "Your decision", "guess": "A guess", "away": "Set aside",
           "your": "Your call", "try": "Let me try it", "more": "Go deeper", "keep": "Keep", "later": "Not now", "no": "Discard", "kept": "Kept", "asked": "Demo asked for",
           "close": "Back to the board", "prev": "Previous idea", "next": "Next idea", "alone": "Open the demo alone", "copy": "Copy % for the agent", "copied": "Copied. Paste it in the chat.", "intro": "My calls on the ideas:"},
    "es": {"today": "Hoy", "idea": "Con esta idea", "reset": "Empezar de nuevo", "isReset": "Empezó de nuevo", "break": "Ver dónde falla", "unknown": "Comando desconocido. Probá:", "command": "Comando", "steps": "Pasos", "sketch": "Boceto",
           "New": "Qué tiene de distinto", "Fails": "Dónde falla", "Cost": "Qué cuesta", "Ask": "Queda abierto", "Found": "Qué mostró la prueba", "Fake": "Qué no es real acá", "From": "Sale de", "why": "Tu decisión", "guess": "Es una suposición", "away": "Apartadas",
           "your": "Qué hacemos", "try": "Quiero probarla", "more": "Profundizar", "keep": "Guardar", "later": "Ahora no", "no": "Descartar", "kept": "Guardada", "asked": "Pediste la demo",
           "close": "Volver al tablero", "prev": "Idea anterior", "next": "Idea siguiente", "alone": "Abrir la demo sola", "copy": "Copiar % para el agente", "copied": "Copiado. Pegalo en el chat.", "intro": "Mis decisiones sobre las ideas:"},
}


class Stop(Exception):
    pass


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def inline(value: str) -> str:
    """Escaped text with `code` and **bold**."""
    value = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(value))
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", value)


def upper(value: str) -> str:
    """The text after a label starts with a capital, unless it starts with code."""
    return re.sub(r"^([¿¡«“\"(]*)([^\W\d_])", lambda m: m[1] + m[2].upper(), value.strip())


# ---- ideas.md -------------------------------------------------------------

def read(source: str) -> tuple[dict, list[dict], list[str]]:
    """The head, the starting points with their ideas, and what to correct."""
    checks: list[str] = []
    m = re.match(r"\s*---\s*\n(.*?)\n---\s*\n", source, re.S)
    if not m:
        raise Stop("ideas.md must start with a head between two --- lines: title, about, lang, date")
    head = {k.strip(): v.strip() for k, _, v in (line.partition(":") for line in m[1].splitlines() if line.strip())}
    head.setdefault("about", head.get("product", ""))
    for key in ("title", "about"):
        if not head.get(key):
            raise Stop(f"the head has no {key}")
    situations: list[dict] = []
    idea = fence = None
    for number, line in enumerate(source[m.end():].splitlines(), source[:m.end()].count("\n") + 1):
        if fence is not None:
            if line.strip() == "```":
                idea["art"], fence = fence, None
            else:
                fence[1].append(line)
            continue
        if mark := re.match(r"```\s*(\w*)\s*$", line):
            if not idea or mark[1] not in ("sketch", "svg"):
                raise Stop(f"line {number}: only ```sketch and ```svg blocks are read, inside an idea")
            fence = (mark[1], [])
        elif line.startswith("## "):
            title = re.match(r"## (I\d{3,})\s+(.+)", line)
            if not title:
                raise Stop(f"line {number}: an idea starts with its number: ## I001 Name")
            if not situations:
                raise Stop(f"line {number}: {title[1]} comes before any starting point (# …)")
            if any(i["id"] == title[1] for s in situations for i in s["ideas"]):
                raise Stop(f"line {number}: {title[1]} is used twice; numbers are never reused")
            idea = {"id": title[1], "title": title[2].strip(), "pitch": "", "art": None}
            situations[-1]["ideas"].append(idea)
        elif line.startswith("# "):
            idea = None
            situations.append({"title": line[2:].strip(), "text": "", "source": "", "guess": "", "ideas": []})
        elif idea is not None:
            field = re.match(r"(\w+):\s*(.*)", line)
            if field and field[1] in FIELDS:
                idea[field[1]] = field[2].strip() if field[1] in ("Demo", "Status", "From") else upper(field[2])
            elif line.strip():
                idea["pitch"] = f'{idea["pitch"]} {line.strip()}'.strip()
        elif line.strip():
            if not situations:
                raise Stop(f"line {number}: text before the first starting point (# …)")
            now, field = situations[-1], re.match(r"(Source|Guess):\s*(.*)", line)
            if field:
                value = field[2].strip()  # a path or a name keeps its own first letter
                now[field[1].lower()] = upper(value) if field[1] == "Source" and value.split(" ")[0].isalpha() else value
            else:
                now["text"] = f'{now["text"]} {line.strip()}'.strip()
    if fence is not None:
        raise Stop("a ``` block is not closed")
    if not any(s["ideas"] for s in situations):
        raise Stop("there are no ideas (## I001 Name)")

    known = {i["id"] for s in situations for i in s["ideas"]}
    if head.get("lang", "en")[:2] not in WORDS:
        checks.append(f'the board has no words in "{head["lang"]}": buttons and labels stay in English')
    for s in situations:
        if len(s["title"]) > 90:
            checks.append(f'"{s["title"][:40]}…": the name is a short line; put the rest in the sentence below it')
        if not s["source"] and not s["guess"]:
            checks.append(f'"{s["title"]}": add Source: with the place that shows it, or Guess:')
        for i in s["ideas"]:
            word, _, why = re.sub(r"^(\w+)[\s,.:;—–-]*", r"\1 ", i.get("Status", "open")).partition(" ")
            i["status"], i["why"] = word, upper(why)
            if word not in STATUSES:
                raise Stop(f'{i["id"]}: Status is one of {", ".join(STATUSES)}')
            if i.get("Demo") and i["Demo"] not in STAGES:
                raise Stop(f'{i["id"]}: Demo is one of {", ".join(STAGES)}')
            for parent in re.findall(r"I\d{3,}", i.get("From", "")):
                if parent not in known:
                    raise Stop(f'{i["id"]}: From names {parent}, which is not here')
            if not i["pitch"]:
                checks.append(f'{i["id"]}: say the idea in one sentence')
            elif len(i["pitch"]) > 240:
                checks.append(f'{i["id"]}: the idea takes {len(i["pitch"])} characters; keep one or two sentences')
            if i["status"] in ("open", "try", "keep"):
                for key, what in (("New", "what is different from today or from the usual answer"), ("Fails", "when it stops helping")):
                    if not i.get(key):
                        checks.append(f'{i["id"]}: {key}: is missing ({what})')
    return head, situations, checks


# ---- sketches -------------------------------------------------------------

def sketch(lines: list[str], iid: str, checks: list[str]) -> str:
    """One to three moments drawn from a few lines of text."""
    moments: list[tuple[str, list[str]]] = []
    for line in (l.strip() for l in lines):
        if line.startswith("---"):
            moments.append((line.strip("- "), []))
        elif line:
            if not moments:
                moments.append(("", []))
            moments[-1][1].append(line)
    if len(moments) > 3:
        checks.append(f"{iid}: the sketch has {len(moments)} moments; three at most")
    out = []
    for caption, body in moments:
        term = any(l.lstrip("+ ").startswith("$ ") for l in body)
        if len(body) > 8:
            checks.append(f"{iid}: a moment of the sketch has {len(body)} lines; eight at most")
        parts = []
        for line in body:
            new = line.startswith("+ ")
            line = line[2:].strip() if new else line
            if m := re.fullmatch(r"(\d{1,3})%\s*(.*)", line):
                tag, kind, inner = "div", "bar", f'<span>{inline(m[2])}</span><i style="--v:{min(100, int(m[1]))}%"></i>'
            elif " -> " in line and line[:2] not in ("# ", "- ", "$ ", "> ", "~ "):
                tag, kind, inner = "div", "chain", "".join(f'<span class="{"new" if c.startswith("+") else "cut" if c.startswith("x ") else ""}">{inline(re.sub("^([+]|x ) *", "", c))}</span>' for c in map(str.strip, line.split(" -> ")))
            elif re.fullmatch(r"(\[[^\]]+\]\s*)+", line):
                tag, kind, inner = "div", "keys", "".join(f"<span>{inline(b)}</span>" for b in re.findall(r"\[([^\]]+)\]", line))
            else:
                start, rest = line[:2], line[2:].strip()
                tag, kind, inner = {
                    "# ": ("b", "name", inline(rest)), "$ ": ("div", "cmd", inline(rest)), "> ": ("div", "field", inline(rest)), "~ ": ("div", "pic", inline(rest)),
                    "- ": ("div", "row", "".join(f"<span>{inline(c.strip())}</span>" for c in rest.split("|"))),
                }.get(start, ("div", "say", inline(line)))
            parts.append(f'<{tag} class="{kind}{" new" if new else ""}">{inner}</{tag}>')
        out.append(f'<div class="moment{" term" if term else ""}">{f"<em>{inline(caption)}</em>" if caption else ""}<div class="paper">{"".join(parts)}</div></div>')
    return f'<div class="sketch" data-n="{len(moments)}">{"".join(out)}</div>'


def picture(lines: list[str], title: str, iid: str) -> str:
    """An svg drawing, shown as an image: nothing inside it can run."""
    svg = "\n".join(lines).strip()
    if not re.match(r"<svg\b[^>]*\bviewBox=", svg):
        raise Stop(f"{iid}: the svg block must be one <svg viewBox=…> element")
    if "xmlns=" not in svg.split(">", 1)[0]:
        svg = svg.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1)
    return f'<img class="drawn" alt="{esc(title)}" src="data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}">'


# ---- demos ----------------------------------------------------------------

def asset(*parts: str) -> str:
    return ASSETS.joinpath(*parts).read_text(encoding="utf-8")


def fakes(i: dict) -> list[str]:
    return [upper(v) for v in i.get("Fake", "").split(";") if v.strip()]


def framed(i: dict, demo: str, w: dict, lang: str, checks: list[str]) -> str:
    """The page of a demo: the frame comes from here, the experiment from the agent."""
    iid, stage, plain = i["id"], i["Demo"], demo.replace("'", '"')
    if re.search(r"<(?:html|body|head)\b", demo, re.I):
        raise Stop(f"{iid}: a {stage} demo is a fragment, without <html>, <head> or <body> (or use Demo: page)")
    for need in {"play": ["stage.controls("], "compare": ['slot="today"', 'slot="idea"'], "journey": ["data-step="], "terminal": ["stage.terminal("]}[stage]:
        if need not in plain:
            raise Stop(f"{iid}: a {stage} demo needs {need} (see references/demos.md)")
    if "stage.fail(" not in demo:
        checks.append(f"{iid}: the demo never shows where the idea fails (stage.fail)")
    if not fakes(i):
        checks.append(f"{iid}: say in Fake: what is not real in the demo")
    scene = '<div class="scene"><slot></slot></div>'
    side = lambda name: f'<section class="side"><h2>{w[name]}</h2><div class="scene"><slot name="{name}"></slot></div></section>'
    main = {
        "play": scene,
        "compare": f'<div class="which"><button type="button">{w["today"]}</button><button type="button">{w["idea"]}</button></div><div class="sides">{side("today")}{side("idea")}</div>',
        "journey": f'<ol class="steps" aria-label="{w["steps"]}"></ol>{scene}',
        "terminal": f'<div class="term"><div class="log" role="log" tabindex="0"></div><form class="line"><input aria-label="{w["command"]}" autocomplete="off" autocapitalize="off" spellcheck="false"></form><div class="try"></div></div>{scene}',
    }[stage]
    foot = (f'<li class="why">{w["Fails"]}: {inline(i["Fails"])}</li>' if i.get("Fails") else "") + "".join(f"<li>{inline(v)}</li>" for v in fakes(i))
    words = {k: w[k] for k in ("isReset", "unknown")} | {"fails": i.get("Fails", "")}
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<title>{esc(i["title"])}</title>
<style>*{{box-sizing:border-box}}body{{margin:0;background:#111}}stage-frame>[data-step][hidden]{{display:none!important}}</style>
</head>
<body>
<stage-frame kind="{stage}" data-words="{esc(json.dumps(words, ensure_ascii=False))}">
<template shadowrootmode="open"><style>{asset("stage", "stage.css")}</style>
<header><div class="words"><h1>{esc(i["title"])}</h1><p>{inline(i.get("Ask", ""))}</p></div><div class="acts"><button type="button" class="break" hidden>{w["break"]}</button><button type="button" class="reset">{w["reset"]}</button></div></header>
<main>{main}</main><aside></aside><footer><ul>{foot}</ul></footer><p role="status" style="position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden"></p></template>
<script>{asset("stage", "stage.js")}</script>
{demo.strip()}
</stage-frame>
</body>
</html>
'''


def outside(demo: str, iid: str, checks: list[str], what: str = "demo") -> None:
    if re.search(r"<(?:script|link|img|iframe|video|audio|source)\b[^>]*\b(?:src|href)\s*=\s*['\"]?\s*(?:https?:)?//|\bsrcset\s*=\s*['\"]?[^'\">]*(?:https?:)?//|\burl\(\s*['\"]?\s*(?:https?:)?//|@import\b|\bfetch\s*\(", demo, re.I):
        checks.append(f"{iid}: the {what} loads something from the network; it must work offline")


# ---- the board --------------------------------------------------------------

def card(i: dict, w: dict, checks: list[str]) -> str:
    iid, path = i["id"], i["path"]
    if path:
        play = f'<iframe src="{path}?mode=poster" title="{esc(i["title"])}" loading="lazy" tabindex="-1"></iframe>'
    elif i["look"]:
        play = f'<iframe class="look" data-w="1280" src="{i["look"]}" sandbox="allow-same-origin" title="{esc(i["title"])}" loading="lazy" tabindex="-1"></iframe>'
    elif i["art"]:
        play = sketch(i["art"][1], iid, checks) if i["art"][0] == "sketch" else picture(i["art"][1], i["title"], iid)
    else:
        play = ""
    rows = [(k, inline(i[k])) for k in ("Found", "New", "Fails", "Cost", "Ask") if i.get(k)]
    if (path or i["look"]) and fakes(i):
        rows.append(("Fake", "<ul>" + "".join(f"<li>{inline(v)}</li>" for v in fakes(i)) + "</ul>"))
    if i.get("From"):
        rows.append(("From", ", ".join(f'<a href="#{p}">{p}</a>' for p in re.findall(r"I\d{3,}", i["From"]))))
    if i["why"]:
        rows.insert(0, ("why", inline(i["why"])))
    facts = "".join(f'<div data-row="{k}"><dt>{w[k]}</dt><dd>{v}</dd></div>' for k, v in rows)
    icon = lambda d: f'<svg viewBox="0 0 18 18" aria-hidden="true"><path d="{d}"/></svg>'
    nav = "".join(f'<button type="button" aria-label="{w[k]}">{icon(d)}</button>' for k, d in (("close", "M4 4l10 10M14 4L4 14"), ("prev", "M11 3L5 9l6 6"), ("next", "M7 3l6 6-6 6")))
    calls = "".join(f'<button type="button" value="{k}" aria-pressed="false">{w[k]}</button>' for k in ("more" if path else "try", "keep", "later", "no"))
    alone = f'<p><a href="{path}" target="_blank" rel="noopener">{w["alone"]}</a></p>' if path else ""
    said = {"keep": w["kept"], "try": "" if path else w["asked"]}.get(i["status"], "")
    return f'''<article class="idea{" kept" if i["status"] == "keep" else ""}" id="{iid}"><div class="play">{play}</div><h3><a href="{path or "#" + iid}">{esc(i["title"])}</a></h3><p class="line">{inline(i["why"] if i["status"] in ("later", "no") and i["why"] else i["pitch"])}</p>{f'<p class="said">{said}</p>' if said else ""}<p class="call" hidden></p>
<div class="tell" role="dialog" aria-modal="true" aria-label="{esc(i["title"])}" hidden><nav>{nav}</nav><h2 tabindex="-1">{esc(i["title"])}</h2><p class="pitch">{inline(i["pitch"])}</p><dl>{facts}</dl>{alone}<div class="your" role="group" aria-label="{w["your"]}"><h3>{w["your"]}</h3><div>{calls}</div></div></div></article>'''


def board(head: dict, situations: list[dict], session: str, w: dict, lang: str, checks: list[str]) -> str:
    aside = [i for s in situations for i in s["ideas"] if i["status"] in ("later", "no")]
    parts = []
    for s in situations:
        found = [i for i in s["ideas"] if i not in aside]
        if found:
            note = "".join(f'<p class="src">{v}</p>' for v in (inline(s["source"]), f'{w["guess"]}: {inline(s["guess"])}' if s["guess"] else "") if v)
            parts.append(f'<section class="group"><div class="told"><h2>{esc(s["title"])}</h2><p class="scene-text">{inline(s["text"])}</p>{note}</div><div class="wall" data-n="{len(found)}">{"".join(card(i, w, checks) for i in found)}</div></section>')
    if aside:
        parts.append(f'<section class="group away"><h2>{w["away"]}</h2><div class="wall">{"".join(card(i, w, checks) for i in aside)}</div></section>')
    font = base64.b64encode((ASSETS / "board" / "bricolage-grotesque-latin-wght-normal.woff2").read_bytes()).decode()
    words = {k: w[k] for k in ("try", "more", "keep", "later", "no", "copy", "copied", "intro")}
    # What the reader marked is kept until the agent records it: then the file changes and so does this key.
    state = zlib.crc32("".join(f'{i["id"]}{i["status"]}{bool(i["path"])}' for s in situations for i in s["ideas"]).encode())
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(head["title"])}</title>
<style>@font-face{{font-family:"Bricolage Grotesque";font-weight:200 800;src:url(data:font/woff2;base64,{font}) format("woff2")}}{asset("board", "board.css")}</style>
</head>
<body data-session="{esc(session)}-{state:08x}" data-words="{esc(json.dumps(words, ensure_ascii=False))}">
<header class="head"><h1>{esc(head["title"])}</h1><p>{esc(head["about"])}{f' <time>{esc(head["date"])}</time>' if head.get("date") else ""}</p></header>
<main>{"".join(parts)}</main>
<div class="send" hidden><textarea readonly hidden aria-label="{w["intro"]}"></textarea><button type="button" aria-live="polite"></button></div>
<script>{asset("board", "board.js")}</script>
</body>
</html>
'''


def build(folder: Path) -> tuple[list[str], int, int]:
    source = folder / "ideas.md"
    if not source.is_file():
        raise Stop(f"there is no ideas.md in {folder}")
    head, situations, checks = read(source.read_text(encoding="utf-8-sig"))
    lang = head.get("lang", "en")[:2] if re.fullmatch(r"[a-z]{2}(-\w+)?", head.get("lang", "en")) else "en"
    w = WORDS.get(lang, WORDS["en"])
    ideas = [i for s in situations for i in s["ideas"]]
    pages: dict[str, str] = {}
    for i in ideas:
        i["path"] = i["look"] = ""
        look = folder / "looks" / f'{i["id"]}.html'
        if look.is_file():
            i["look"] = f"looks/{look.name}"
            content = look.read_text(encoding="utf-8-sig")
            outside(content, i["id"], checks, "look")
            if re.search(r"<script\b", content, re.I):
                checks.append(f'{i["id"]}: scripts do not run in a look; use CSS, or a demo')
        elif not i["art"] and not i.get("Demo") and i["status"] in ("open", "try", "keep"):
            checks.append(f'{i["id"]}: it has no sketch and no looks/{look.name}')
        demo = folder / "demos" / f'{i["id"]}.html'
        if not i.get("Demo"):
            if demo.is_file():
                checks.append(f'{i["id"]}: demos/{demo.name} exists; add Demo: with its stage')
            continue
        if not demo.is_file():
            checks.append(f'{i["id"]}: demos/{demo.name} is missing, so the board shows its sketch')
            continue
        content = demo.read_text(encoding="utf-8-sig")
        outside(content, i["id"], checks)
        if i["Demo"] == "page":
            if "<html" not in content.lower():
                raise Stop(f'{i["id"]}: Demo: page needs a complete HTML file')
            i["path"] = f"demos/{demo.name}"
        else:
            i["path"] = f"pages/{demo.name}"
            pages[demo.name] = framed(i, content, w, lang, checks)
    index = board(head, situations, folder.name, w, lang, checks)
    if pages:
        (folder / "pages").mkdir(exist_ok=True)
    for name, content in pages.items():
        (folder / "pages" / name).write_text(content, encoding="utf-8", newline="\n")
    (folder / "index.html").write_text(index, encoding="utf-8", newline="\n")
    return checks, len(ideas), sum(bool(i["path"]) for i in ideas)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        print(__doc__.strip())
        return 0 if sys.argv[1:] in (["-h"], ["--help"]) else 2
    folder = Path(sys.argv[1]).resolve()
    folder = folder.parent if folder.name == "ideas.md" else folder
    try:
        checks, ideas, demos = build(folder)
    except (Stop, OSError, UnicodeDecodeError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    print(f"{folder / 'index.html'}  {ideas} ideas, {demos} with a demo")
    for line in checks:
        print("check: " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
