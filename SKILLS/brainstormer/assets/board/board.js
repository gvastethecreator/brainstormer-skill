(() => {
  const W = JSON.parse(document.body.dataset.words), key = "brainstormer:" + document.body.dataset.session, calm = matchMedia("(prefers-reduced-motion: reduce)");
  const ideas = [...document.querySelectorAll(".idea")], ease = "cubic-bezier(.22,1,.36,1)";
  const wide = (p) => +(p.querySelector("iframe")?.dataset.w || 960);
  const fit = new ResizeObserver((all) => all.forEach(({ target, contentRect: r }) => target.closest(".on") || target.style.setProperty("--s", r.width / wide(target))));
  ideas.forEach((i) => i.querySelector("iframe") && fit.observe(i.querySelector(".play")));

  // ---- open and close: the running demo travels between its place on the wall and the full view ----
  let open = null;
  const mark = (hash) => { try { history.replaceState(null, "", location.href.split("#")[0] + hash); } catch { /* inside another page there is no address to change */ } };
  const play = (i) => i.querySelector(".play"), tell = (i) => i.querySelector(".tell"), say = (i, stage) => i.querySelector("iframe")?.contentWindow?.postMessage({ stage }, "*");
  function travel(node, change, done) {
    const a = node.getBoundingClientRect();
    node.getAnimations().forEach((x) => x.id === "travel" && x.cancel());
    change();
    const b = node.getBoundingClientRect();
    if (calm.matches || !b.width) return done?.();
    const move = node.animate([{ transform: `translate(${a.left - b.left}px,${a.top - b.top}px) scale(${a.width / b.width},${a.height / b.height})` }, { transform: "none" }], { id: "travel", duration: 420, easing: ease });
    move.onfinish = () => done?.();
  }
  function close(i, focus = true) {
    if (!i) return;
    const back = () => {
      i.classList.remove("on"); i.classList.add("back"); i.querySelector(".hold")?.remove(); tell(i).hidden = true;
      play(i).style.setProperty("--s", play(i).getBoundingClientRect().width / wide(play(i)) || 0.3);
    };
    travel(play(i), back, () => i.classList.remove("back"));
    say(i, "poster");
    if (focus) { open = null; document.body.classList.remove("busy"); rest(false); i.querySelector("h3 a").focus({ preventScroll: true }); mark(""); }
  }
  const rest = (on) => { for (const n of [...ideas, ...document.querySelectorAll(".head,.foot")]) n.inert = on && n !== open; };
  function show(i) {
    if (!i || i === open) return;
    if (open) close(open, false);
    open = i;
    travel(play(i), () => {
      const hold = document.createElement("div"); hold.className = "hold"; play(i).before(hold);
      i.classList.remove("back"); i.classList.add("on"); tell(i).hidden = false;
    });
    if (!calm.matches) tell(i).animate([{ translate: innerWidth > 832 ? "-100% 0" : "0 100%" }, { translate: "0 0" }], { duration: 420, easing: ease });
    say(i, "bare"); document.body.classList.add("busy"); rest(true);
    tell(i).querySelector("h2").focus({ preventScroll: true });
    mark("#" + i.id);
  }
  const step = (n) => show(ideas[(ideas.indexOf(open) + n + ideas.length) % ideas.length]);
  document.querySelectorAll('.tell [data-row=From] a').forEach((a) => a.addEventListener("click", (e) => { e.preventDefault(); show(document.querySelector(a.getAttribute("href"))); }));
  for (const i of ideas) {
    i.querySelector("h3 a").addEventListener("click", (e) => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); show(i); });
    i.querySelector("iframe")?.addEventListener("load", () => say(i, i === open ? "bare" : "poster"));
    const [shut, prev, next] = tell(i).querySelectorAll("nav button");
    shut.addEventListener("click", () => close(i)); prev.addEventListener("click", () => step(-1)); next.addEventListener("click", () => step(1));
  }
  addEventListener("message", (e) => { if (!open || e.source !== open.querySelector("iframe")?.contentWindow) return; if (e.data?.stage === "close") close(open); else if (e.data?.stage === "fails" || e.data?.stage === "holds") open.classList.toggle("failing", e.data.stage === "fails"); });
  addEventListener("keydown", (e) => {
    if (!open || e.defaultPrevented) return;
    if (e.key === "Escape") close(open);
    else if ((e.key === "ArrowRight" || e.key === "ArrowLeft") && !e.altKey && !e.ctrlKey && !e.metaKey) step(e.key === "ArrowRight" ? 1 : -1);
  });

  // ---- reactions: kept in this browser and copied as a message ----
  let calls = {};
  try { calls = JSON.parse(localStorage.getItem(key)) || {}; } catch { /* the page still works without memory */ }
  const send = document.querySelector(".send"), copy = send.querySelector("button"), field = send.querySelector("textarea");
  const text = () => W.intro + "\n" + Object.entries(calls).map(([id, c]) => `${id}: ${W[c]}`).join("\n");
  function paint() {
    for (const i of ideas) {
      const c = calls[i.id];
      i.querySelectorAll(".your button").forEach((b) => b.setAttribute("aria-pressed", b.value === c));
      const mark = i.querySelector(".call"); mark.hidden = !c; mark.textContent = c ? W[c] : "";
    }
    const n = Object.keys(calls).length;
    send.hidden = !n; field.hidden = true; copy.textContent = W.copy.replace("%", n);
    try { localStorage.setItem(key, JSON.stringify(calls)); } catch { /* optional */ }
  }
  for (const i of ideas) i.querySelectorAll(".your button").forEach((b) => b.addEventListener("click", () => { calls[i.id] === b.value ? delete calls[i.id] : (calls[i.id] = b.value); paint(); }));
  copy.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(text()); copy.textContent = W.copied; }
    catch { field.hidden = false; field.value = text(); field.focus(); field.select(); }
  });
  paint();
  show(ideas.find((i) => "#" + i.id === location.hash));
})();
