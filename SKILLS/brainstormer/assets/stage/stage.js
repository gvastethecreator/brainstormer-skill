// The one global a demo uses. See references/demos.md.
const stage = (() => {
  const host = document.querySelector("stage-frame"), root = host.shadowRoot, W = JSON.parse(host.dataset.words), $ = (q) => root.querySelector(q);
  const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
  const calm = matchMedia("(prefers-reduced-motion: reduce)"), resets = [], live = $("[role=status]");
  const inside = parent !== window;
  if (inside) host.setAttribute("mode", new URLSearchParams(location.search).get("mode") || "poster");
  addEventListener("message", (e) => { if (e.source === parent && e.data?.stage) host.setAttribute("mode", e.data.stage); });
  addEventListener("keydown", (e) => { if (inside && e.key === "Escape" && !e.defaultPrevented) parent.postMessage({ stage: "close" }, "*"); });
  $(".reset").addEventListener("click", () => { resets.forEach((f) => f()); live.textContent = W.isReset; failing(false); });

  // where the idea stops helping: one button that puts the experiment in that state
  const crack = $(".break"), failing = (on) => { host.toggleAttribute("failing", on); crack.setAttribute("aria-pressed", on); if (inside) parent.postMessage({ stage: on ? "fails" : "holds" }, "*"); };
  const fail = (f) => { crack.hidden = false; crack.onclick = () => { f(); failing(true); live.textContent = W.fails; }; };

  // compare: one side at a time where two do not fit
  const which = [...root.querySelectorAll(".which button")], sides = [...root.querySelectorAll(".side")];
  const side = (n) => { which.forEach((b, i) => b.setAttribute("aria-pressed", i === n)); sides.forEach((s, i) => s.classList.toggle("on", i === n)); };
  which.forEach((b, i) => b.addEventListener("click", () => side(i)));
  if (which.length) { side(1); resets.push(() => side(1)); }

  // journey: named steps, one on screen
  const list = $(".steps"), steps = [], onStep = [];
  let at = 0;
  const go = (n) => {
    if (!steps[n] || steps[n].tab.disabled) return;
    at = n;
    steps.forEach((s, i) => { s.node.hidden = i !== n; i === n ? s.tab.setAttribute("aria-current", "step") : s.tab.removeAttribute("aria-current"); });
    if (!calm.matches) steps[n].node.animate([{ opacity: 0, translate: "0 10px" }, { opacity: 1, translate: "0 0" }], { duration: 260, easing: "cubic-bezier(.22,1,.36,1)" });
    onStep.forEach((f) => f(n, steps[n].name));
  };
  if (list) document.addEventListener("DOMContentLoaded", () => {
    host.querySelectorAll(":scope>[data-step]").forEach((node, i) => {
      const tab = el("button", { type: "button" }, el("b", { textContent: i + 1 }), node.dataset.step);
      tab.disabled = locked.has(i);
      tab.addEventListener("click", () => go(i));
      steps.push({ node, tab, name: node.dataset.step });
      list.append(el("li", {}, tab));
    });
    go(0);
  });
  const locked = new Set();
  const lock = (n, on = true) => { on ? locked.add(n) : locked.delete(n); if (steps[n]) steps[n].tab.disabled = on; };
  resets.push(() => list && go(0));

  // controls: {id: {label, min, max, step, value, unit} | {label, options, value} | {label, value: true} | {label, value: "text"}}
  function controls(spec, draw) {
    const values = {}, put = {}, dock = $("aside");
    const change = (id, v) => { values[id] = v; draw({ ...values }, id); };
    for (const [id, c] of Object.entries(spec)) {
      let first = c.value;
      if (c.options) {
        first ??= c.options[0];
        const set = el("span", { className: "set" });
        for (const o of c.options) {
          const input = el("input", { type: "radio", name: id, value: o });
          input.addEventListener("change", () => change(id, o));
          set.append(el("label", {}, input, el("span", { textContent: o })));
        }
        put[id] = (v) => set.querySelectorAll("input").forEach((i) => (i.checked = i.value === String(v)));
        dock.append(el("fieldset", { className: "control" }, el("legend", { textContent: c.label }), set));
      } else if (typeof first === "boolean") {
        const input = el("input", { type: "checkbox" });
        input.setAttribute("role", "switch");
        input.addEventListener("change", () => change(id, input.checked));
        put[id] = (v) => (input.checked = v);
        dock.append(el("label", { className: "switch" }, c.label, input));
      } else if (typeof first === "string") {
        const input = el("input", { type: "text", id });
        input.addEventListener("input", () => change(id, input.value));
        put[id] = (v) => (input.value = v);
        dock.append(el("div", { className: "control" }, el("label", { htmlFor: id, textContent: c.label }), input));
      } else {
        const input = el("input", { type: "range", id, min: c.min ?? 0, max: c.max ?? 100, step: c.step ?? 1 }), out = el("output", { htmlFor: id });
        first ??= +input.min;
        const text = (v) => (out.textContent = v + (c.unit ?? ""));
        input.addEventListener("input", () => { text(+input.value); change(id, +input.value); });
        put[id] = (v) => { input.value = v; text(v); };
        dock.append(el("div", { className: "control" }, el("label", { htmlFor: id }, c.label, out), input));
      }
      put[id]((values[id] = first));
    }
    const start = { ...values };
    resets.push(() => { for (const id in start) put[id]((values[id] = start[id])); draw({ ...values }, null); });
    draw({ ...values }, null);
    return { get values() { return { ...values }; }, set: (id, v) => { put[id](v); change(id, v); } };
  }

  // terminal: {commands: {"name": (args, state) => text | {text, state}}, state, start, draw}
  function terminal({ commands, state: first = {}, start = "", draw = () => {} }) {
    const log = $(".log"), input = $(".line input"), past = [];
    let state, back = 0;
    const print = (text, cls = "") => { if (text) log.append(el("div", { className: cls, textContent: text })); log.scrollTop = log.scrollHeight; };
    const names = Object.keys(commands).sort((a, b) => b.length - a.length);
    const run = (raw) => {
      const line = raw.trim();
      if (!line) return;
      past.push(line); back = past.length; print(line, "in");
      const name = names.find((n) => line === n || line.startsWith(n + " "));
      if (!name) return print(W.unknown + " " + Object.keys(commands).join(", "), "bad");
      const r = commands[name](line.slice(name.length).trim().split(/\s+/).filter(Boolean), structuredClone(state));
      if (typeof r === "string") print(r);
      else { print(r.text, r.bad ? "bad" : ""); if (r.state) draw((state = r.state)); }
    };
    const begin = () => { log.textContent = ""; state = structuredClone(first); print(start); draw(state); };
    $(".line").addEventListener("submit", (e) => { e.preventDefault(); run(input.value); input.value = ""; });
    input.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowUp" && e.key !== "ArrowDown") return;
      e.preventDefault(); back = Math.max(0, Math.min(past.length, back + (e.key === "ArrowUp" ? -1 : 1))); input.value = past[back] ?? "";
    });
    for (const n of Object.keys(commands)) { const b = el("button", { type: "button", textContent: n }); b.addEventListener("click", () => run(n)); $(".try").append(b); }
    resets.push(begin); begin();
    return { run };
  }
  return {
    controls, terminal, fail, go, lock, next: () => go(at + 1),
    onStep: (f) => onStep.push(f), onReset: (f) => resets.push(f),
    say: (text) => (live.textContent = text),
    get calm() { return calm.matches; },
  };
})();
