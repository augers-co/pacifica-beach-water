/* The About page. The words and figures are in the page; this adds the sliders, the number of
   tests behind each bar, the newest survey figures, and the list that follows the reader. */
(function () {
  "use strict";
  const { $, esc, U, in10 } = LM;
  LM.arrange($("flow"), [{ cls: "pair", items: ["short", "cannot"] }, "works", "patterns", "well",
    { cls: "pair", items: ["odds", "north"] }, { cls: "pair", items: ["source", "dna"] }, "health", { cls: "pair p57", items: ["paper", "who"] }]);
  if (U.metric) document.querySelectorAll("[data-mm]").forEach(e => { e.textContent = e.dataset.mm; });

  /* ---- Try it: the paper's equation, on the reader's own rain and ground ---- */
  const WET = 300, DRY = 1.5, L = Math.log10;          // the ends of the ground slider, on a log scale
  const toIdx = v => Math.pow(10, L(WET) - v / 100 * (L(WET) - L(DRY)));
  const toPos = g => Math.max(0, Math.min(100, (L(WET) - L(Math.max(g, 1))) / (L(WET) - L(DRY)) * 100));
  const r = $("s-rain"), g = $("s-ground"); let now = null;
  function show(atToday) {
    const mm = atToday ? now.mm : +r.value, idx = atToday ? now.g : toIdx(+g.value), p = LM.chance(mm, idx), k = LM.levelOf(p);
    $("v-rain").textContent = U.rain(mm).replace(/ in$/, " inches"); $("v-ground").textContent = LM.ground(idx);
    r.style.setProperty("--f", mm / +r.max * 100 + "%"); g.style.setProperty("--f", g.value + "%");
    r.setAttribute("aria-valuetext", $("v-rain").textContent); g.setAttribute("aria-valuetext", LM.ground(idx) + ", index " + Math.round(idx));
    $("t-level").textContent = `About ${in10(k)} in 10`; $("t-bar").style.width = (p * 100).toFixed(0) + "%";
    $("t-note").textContent = `The equation gives a chance of ${Math.round(p * 100)} in 100.` + (atToday ? " The sliders are set to today." : now ? ` With today's rain and ground it gives ${Math.round(LM.chance(now.mm, now.g) * 100)}.` : "");
  }
  [r, g].forEach(x => x.addEventListener("input", () => show(false)));

  /* ---- how many tests are behind a bar ---- */
  document.querySelectorAll(".hb").forEach(box => { const tip = box.querySelector(".tip"); if (!tip) return;
    const on = row => { tip.textContent = row.dataset.n; tip.hidden = false; tip.style.left = row.children[1].offsetLeft + 8 + "px"; tip.style.top = row.offsetTop - tip.offsetHeight - 3 + "px"; }, off = () => { tip.hidden = true; };
    box.querySelectorAll(".row").forEach(row => { row.addEventListener("pointerenter", () => on(row)); row.addEventListener("focus", () => on(row)); row.addEventListener("click", () => on(row)); row.addEventListener("blur", off); });
    box.addEventListener("pointerleave", e => { if (e.pointerType === "mouse") off(); });
    document.addEventListener("pointerdown", e => { if (!box.contains(e.target)) off(); }); });

  /* ---- the list at the left follows the reader ---- */
  const links = [...document.querySelectorAll(".toc a")];
  const follow = () => { let best = links[0], top = -Infinity;
    links.forEach(a => { const y = $(a.hash.slice(1)).getBoundingClientRect().top; if (y <= 120 && y > top) { top = y; best = a; } });
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) best = links[links.length - 1];
    links.forEach(a => a === best ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current")); };
  addEventListener("scroll", follow, { passive: true }); follow();

  (async () => {
    const [f, h] = await Promise.all([LM.tryGet("forecast"), LM.tryGet("health_survey")]);
    const d = f && f.days.find(x => x.date === LM.today());
    if (d) { now = { mm: d.inputs.rain3_mm, g: d.inputs.ground_idx }; r.value = now.mm; g.value = toPos(now.g); show(true); } else show(false);
    if (h) { $("h-pct").textContent = h.headline_pct + "%"; $("h-rep").textContent = h.headline_repeat; $("h-n").textContent = `${LM.num(h.responses)} responses as of ${LM.fmt.dmy(h.as_of)}.`;
      $("h-live").querySelector("a").href = h.links.live_results; $("h-take").querySelector("a").href = h.links.take_survey;
      h.symptoms.forEach(s => { const row = document.querySelector(`#h-sym [data-key="${CSS.escape(s.key)}"]`); if (row) { row.querySelector("i").style.width = s.pct + "%"; row.querySelector("strong").textContent = s.pct + "%"; } }); }
    document.body.dataset.ready = "1";
    if (location.hash) { const t = $(location.hash.slice(1)); if (t) t.scrollIntoView({ behavior: "instant" }); }
  })();
})();
