/* The Forecast page. Everything shown is read from docs/api/v1/. */
(function () {
  "use strict";
  const { $, esc, fmt, add, between, num, in10, U, ground, out, bar } = LM;
  const COUNTY = "https://smchealth.org/division/divisions/environmental-health-services/permits-business-services/water-protection-and-land-use/beach-creek-monitoring-program/";
  const SURF = "https://bwtf.surfrider.org/";
  const NONE = 0.25;                       // mm: less than a hundredth of an inch counts as no rain
  const now = LM.today();
  const tenths = key => in10(key) + " in 10";

  LM.arrange($("flow"), [{ cls: "two", items: [
    { cls: "stack", items: ["today", "week", "why", "work"] }, { cls: "stack", items: ["results", "read", "who"] }] }]);

  /* ---- today's level ---- */
  function monthOfRain(year) {              // the month most of the last 60 days' rain fell in
    if (!year) return null;
    const t = between(year.from, now), by = {};
    for (let i = Math.max(0, t - 60); i <= t && i < year.rain_mm.length; i++) { const m = fmt.month(add(year.from, i)); by[m] = (by[m] || 0) + year.rain_mm[i]; }
    const top = Object.entries(by).sort((a, b) => b[1] - a[1])[0];
    return top && top[1] > 10 ? top[0] : null;
  }
  const dirOf = (d, which) => which === "rain"
    ? (d.inputs.rain3_mm >= NONE && d.push && d.push.rain3.direction === "up" ? "up" : "none")
    : (d.push ? d.push.ground.direction : "none");
  function whySentence(d, year) {
    const r = d.inputs.rain3_mm, g = d.inputs.ground_idx, w = ground(g), m = monthOfRain(year);
    const rain = r < NONE ? "No rain in the last three days" : U.rain(r).replace(/ in$/, " inches") + " of rain over three days";
    const soil = g >= 40 && m && m !== fmt.month(now) ? `the ground is still ${w} from ${m}` : w === "medium" ? "the ground is neither wet nor dry" : `the ground is ${w}`;
    const R = dirOf(d, "rain"), G = dirOf(d, "ground"), dry = g < 15 ? "Dry" : "Drier";
    const wet = /wet$/.test(w) ? "Wet ground" : "The ground", little = r < NONE ? "" : "The rain makes little difference. ";
    const odds = R === "up" ? (G === "up" ? "Both raise the odds." : G === "down" ? "The rain raises the odds, and the wet ground lowers them." : "The rain raises the odds.")
      : G === "up" ? (r < NONE ? `${dry} ground raises the odds, even without rain.` : `${little}${dry} ground raises the odds.`)
      : G === "down" ? `${little}${wet} lowers the odds.` : r < NONE ? "The ground makes little difference today." : "Neither moves the odds much.";
    return `${rain}, and ${soil}. ${odds}`;
  }
  function today(f, year) {
    const el = $("today"), head = `<p class="when">Today · ${esc(fmt.long(now))}</p>`;
    const days = f ? f.days.filter(d => d.date >= now) : [];
    if (!days.length || between(f.issue_date, now) > 1) {
      el.innerHTML = head + `<p class="level"><strong>No current forecast</strong></p><p class="why">The newest forecast has not arrived yet. The latest test results are on this page.</p><p class="safe">No level means the water is safe.</p>`;
      return null;
    }
    const d = days[0], late = f.issue_date !== now;
    el.innerHTML = head +
      `<p class="level"><strong>About ${tenths(d.level_key)}</strong> tests fail on days like today</p>${bar(in10(d.level_key) / 10, tenths(d.level_key))}` +
      `<p class="why">${esc(whySentence(d, year))}</p>` +
      (d.beyond_experience ? `<p class="why">${/ground/i.test(d.beyond_reason || "") && !/rain over/i.test(d.beyond_reason || "") ? "Ground this wet" : "This much rain"} is beyond what the forecast was built on, so treat this level as a rough guide.</p>` : "") +
      `<p class="safe">No level means the water is safe.</p>` +
      `<p class="issued">Issued ${late ? "yesterday, " : ""}${esc(LM.clock(f.issued_at_utc))}. Experimental. Not an official advisory.</p>`;
    return days;
  }

  /* ---- next 5 days: today, then four days that lean more and more on the rain forecast ---- */
  function week(days) {
    days = days.slice(0, 5);
    const wet = days.find(d => (d.weather && d.weather.rain_day0_mm || 0) >= NONE);
    const rain = !wet ? "No rain is forecast in these days." : wet.date === now ? "Rain is forecast today." : `Rain is forecast from ${fmt.weekday(wet.date)}.`;
    $("days").innerHTML = days.map((d, i) => { const x = fmt.wd(d.date).split(" ");
      return `<div class="day" role="listitem"><span class="d">${x[0]} <span>${x[1]}</span></span>${bar(in10(d.level_key) / 10, tenths(d.level_key) + (i ? ", depends on the rain forecast" : ""), i ? "est e" + Math.min(i, 4) : "")}<span class="o" aria-hidden="true">${tenths(d.level_key)}</span></div>`; }).join("");
    $("weeknote").textContent = rain + " Striped days are further ahead, so they depend more on the rain forecast. How well that works has not been measured yet.";
  }

  /* ---- beach test results ---- */
  function results(lr) {
    const get = s => lr.results.find(r => r.series === s);
    const rows = [["surfrider_creek_mouth_enterococcus", "Creek mouth", "Surfrider", SURF, ""],
      ["lm5_enterococcus", "Creek mouth", "San Mateo County", COUNTY, ", Linda Mar #5"],
      ["lm7_enterococcus", "Pump station", "San Mateo County", COUNTY, ", Linda Mar #7"]]
      .map(([s, place, who, url, extra]) => { const r = get(s); return r && { ...r, place, who, url, extra }; })
      .filter(Boolean).sort((a, b) => b.date.localeCompare(a.date));
    const over = r => r.compared_to_standard === "over";
    const line = r => { const mean = r.mean_30d != null && r.mean_30d_limit != null;
      if (over(r)) return "over the limit" + (mean && r.mean_30d > r.mean_30d_limit ? `, and its 30-day average is ${num(r.mean_30d)}, over the limit of ${r.mean_30d_limit}` : "");
      return mean ? `its 30-day average is ${num(r.mean_30d)}, and the limit for that is ${r.mean_30d_limit}` : "under the limit for one sample"; };
    $("reslist").innerHTML = rows.map(r => `<div class="res"><div class="r1"><strong>${r.place}</strong><span><span class="fig">${num(r.result_mpn)}</span> <strong>${over(r) ? "Failed" : "Passed"}</strong></span></div>` +
      `<p class="small">${out(r.url, r.who)}${r.extra} · ${esc(fmt.long(r.date))} · ${esc(LM.ago(r.date, now))}</p><p class="small">${esc(line(r))}</p></div>`).join("");

    /* the date strip: the latest sampling days, and today */
    const marks = []; rows.forEach(r => { const who = r.who === "Surfrider" ? "Surfrider" : "County", m = marks.find(x => x.date === r.date);
      if (!m) marks.push({ date: r.date, who: [who] }); else if (!m.who.includes(who)) m.who.push(who); });
    marks.sort((a, b) => a.date.localeCompare(b.date));
    const first = marks[0].date, n = Math.min(between(first, now), 27), from = add(now, -n);
    const named = marks.map(m => [m.who.sort().join(" and "), m.date]);
    let dots = ""; for (let i = 0; i <= n; i++) { const d = add(from, i), on = marks.some(m => m.date === d), is = d === now;
      dots += `<span class="${is ? "now on" : on ? "on" : ""}"><i></i>${n <= 13 || on || is ? fmt.weekday(d)[0] : ""}</span>`; }
    const labs = named.filter(x => x[1] !== now).map(x => `<span>${x[0]}, ${fmt.wd(x[1])}</span>`).concat("<span>Today</span>");
    $("strip").setAttribute("aria-label", named.map(x => `${x[0]} sampled on ${fmt.long(x[1])}, ${LM.ago(x[1], now)}.`).join(" "));
    $("strip").innerHTML = `<div class="lab">${labs.join("")}</div><div class="dots">${dots}</div>`;

    const lm7 = get("lm7_enterococcus"), posted = lm7 && lm7.posted && !over(lm7) && lm7.mean_30d > lm7.mean_30d_limit && between(lm7.date, now) <= 8;
    $("posted").textContent = posted ? ", as it has this week" : "";
  }

  /* ---- does the forecast work? ---- */
  function surfriderTests(f, lr, rec) {     // each of their tests since the forecast began, beside the forecast issued that morning
    const issued = new Map(((f && f.issued_so_far) || []).map(x => [x.date, x.level_key])), found = new Map();
    ((rec && rec.bwtf) || []).forEach(q => { if (issued.has(q.d)) found.set(q.d, Math.max(q.v, found.get(q.d) || 0)); });
    const r = lr && lr.results.find(x => x.series === "surfrider_creek_mouth_enterococcus");
    if (r && issued.has(r.date)) found.set(r.date, r.result_mpn);
    return [...found].map(([date, v]) => ({ date, result_mpn: v, compared_to_standard: v > 104 ? "over" : "under", who: "Surfrider", forecasts: { lead0: { level_key: issued.get(date) } } }));
  }
  function work(tr, surfrider) {
    const all = tr.tests.map(t => ({ ...t, who: "County" })).concat(surfrider)
      .filter(t => t.forecasts.lead0).sort((a, b) => b.date.localeCompare(a.date));
    if (!all.length) { $("score").textContent = "No test has come in since the forecast began."; return; }
    const bad = t => t.compared_to_standard === "over", by = {};
    all.forEach(t => { const k = t.forecasts.lead0.level_key; (by[k] = by[k] || []).push(t); });
    $("score").innerHTML = Object.keys(by).sort((a, b) => in10(a) - in10(b)).map((k, i) =>
      `${i ? "at" : "On days forecast at"} about ${tenths(k)}, <strong>${by[k].filter(bad).length}&nbsp;of&nbsp;${by[k].length}</strong>${i ? "" : by[k].length === 1 ? " test failed" : " tests failed"}`).join("; ") + ".";
    $("cards").innerHTML = all.map(t => { const k = t.forecasts.lead0.level_key;
      return `<article><p class="when">${esc(fmt.short(t.date))}</p><div class="said"><p class="kicker">The forecast said</p><p><strong>About ${tenths(k)}</strong> tests fail</p>${bar(in10(k) / 10, tenths(k))}</div>` +
        `<div class="found"><p class="kicker">The test found</p><p><strong>${bad(t) ? "Failed" : "Passed"}</strong></p><p class="tiny">${num(t.result_mpn)} bacteria, limit 104 · ${t.who}</p></div></article>`; }).join("");
  }

  /* ---- why today is at this level ---- */
  function whyText(d, year) {
    const r = d.inputs.rain3_mm, g = d.inputs.ground_idx, w = ground(g), m = monthOfRain(year), R = d.push && d.push.rain3.direction, G = dirOf(d, "ground");
    $("w-rain").innerHTML = "<strong>Rain:</strong> " + esc(r < NONE ? "none in the last three days, so no push either way."
      : R === "up" ? `${U.rain(r)} over the last three days. Tests fail more often after rain, so this raises the odds.` : `${U.rain(r)} over the last three days, too little to push either way.`);
    const state = g >= 40 && m ? `${w} since ${m}'s storms` : w === "medium" ? "neither wet nor dry" : w;
    $("w-ground").innerHTML = "<strong>Ground:</strong> " + esc(state + (G === "none" ? ", so it makes little difference today." : `. Tests fail more often when the ground is dry, so this ${G === "down" ? "lowers" : "raises"} the odds.`));
  }
  function chart(year) {
    const box = $("chart"), N = year.rain_mm.length, T = between(year.from, now), day = i => add(year.from, i);
    const SPAN = { "2w": [T - 14, N - 1], "2m": [Math.max(0, between(year.from, LM.addMonths(now, -2))), N - 1], "1y": [0, N - 1] };
    let a = SPAN["2m"][0], b = SPAN["2m"][1], sel = null, W = 0;
    const gMax = Math.max(100, ...year.ground_idx);
    function draw() {
      W = Math.max(260, box.clientWidth); const wide = W > 480, H = wide ? 268 : 168, top = 12, base = H - 42, h = base - top, n = b - a + 1, s = W / n, fs = wide ? 12 : 11;
      const x = i => (i - a + .5) * s, yg = v => base - v / (gMax * 1.1) * h;
      let rMax = 25.4; for (let i = a; i <= b; i++) rMax = Math.max(rMax, year.rain_mm[i]);
      const yr = v => v / rMax * h * .54, pt = i => x(i).toFixed(1) + "," + yg(year.ground_idx[i]).toFixed(1);
      const line = (p, q) => { const o = []; for (let i = p; i <= q; i++) o.push(pt(i)); return o.join(" "); };
      const area = (p, q) => `M${x(p).toFixed(1)},${base} L${line(p, q).replace(/ /g, " L")} L${x(q).toFixed(1)},${base} Z`;
      const tx = (X, Y, t, w, an, c) => `<text x="${X.toFixed(1)}" y="${Y.toFixed(1)}" font-size="${fs}" font-weight="${w}" fill="${c || "#10222E"}" text-anchor="${an}">${t}</text>`;
      const past = Math.min(T, b); let o = "";
      if (b > T) { const X = Math.max(0, (T + 1 - a) * s); o += `<rect x="${X.toFixed(1)}" y="${top}" width="${(W - X).toFixed(1)}" height="${h}" fill="#C5D2DB" opacity=".3"/>`; }
      if (past >= a) o += `<path d="${area(a, past)}" fill="#8DB6D6" opacity=".38"/>`;
      if (b > T) o += `<path d="${area(Math.max(a, T), b)}" fill="#8DB6D6" opacity=".19"/>`;
      const bw = Math.max(1, Math.min(s * .76, 18));
      for (let i = a; i <= b; i++) if (year.rain_mm[i] > 0) { const q = Math.max(1, yr(year.rain_mm[i])); o += `<rect x="${(x(i) - bw / 2).toFixed(1)}" y="${(base - q).toFixed(1)}" width="${bw.toFixed(1)}" height="${q.toFixed(1)}" fill="#1F5F8B"${i > T ? ' opacity=".45"' : ""}/>`; }
      if (past > a) o += `<polyline points="${line(a, past)}" fill="none" stroke="#10222E" stroke-width="${wide ? 2.5 : 2}" stroke-linejoin="round"/>`;
      if (b > T) o += `<polyline points="${line(Math.max(a, T), b)}" fill="none" stroke="#10222E" stroke-width="${wide ? 2.5 : 2}" stroke-dasharray="5 5"/>`;
      o += `<line x1="0" x2="${W}" y1="${base}" y2="${base}" stroke="#C5D2DB"/>`;
      if (T >= a && T <= b) { const X = x(T), end = X > 60; o += `<line x1="${X.toFixed(1)}" x2="${X.toFixed(1)}" y1="${top}" y2="${base}" stroke="#10222E" stroke-dasharray="2 3"/>` + tx(X + (end ? -6 : 6), top + 10, "today", 600, end ? "end" : "start");
        const l = Math.max(0, x(T - 2) - Math.min(s * .4, 8)), r = X + Math.min(s * .4, 8), room = l > 190;
        o += `<line x1="${l.toFixed(1)}" x2="${Math.max(r, l + 4).toFixed(1)}" y1="${base + 9}" y2="${base + 9}" stroke="#1F5F8B" stroke-width="4" stroke-linecap="round"/>` +
          (room ? tx(l - 10, base + 13, "rain counted: these 3 days", 600, "end", "#1F5F8B") : tx(Math.min(r + 10, W - 4), base + 13, r < W - 180 ? "rain counted: these 3 days" : "", 600, "start", "#1F5F8B")); }
      /* label the driest and wettest stretch in view */
      let lo = a, hi = a; for (let i = a; i <= past; i++) { if (year.ground_idx[i] < year.ground_idx[lo]) lo = i; if (year.ground_idx[i] > year.ground_idx[hi]) hi = i; }
      if (year.ground_idx[lo] < 40) { const X = x(lo), an = X < 45 ? "start" : X > W - 45 ? "end" : "middle"; let clear = yg(year.ground_idx[lo]); const reach = 40 / s;
        for (let i = Math.max(a, Math.floor(lo - (an === "start" ? 0 : reach))); i <= Math.min(b, lo + reach * (an === "start" ? 2 : 1)); i++) clear = Math.min(clear, base - yr(year.rain_mm[i]), yg(year.ground_idx[i]));
        o += tx(an === "start" ? Math.max(4, X - 4) : an === "end" ? W - 4 : X, clear - 12, "dry ground", 600, an); }
      if (year.ground_idx[hi] >= 100) { let c = hi; while (c > a && year.ground_idx[c - 1] >= year.ground_idx[hi] * .72) c--;
        const X = x(c), Y = yg(year.ground_idx[c]); o += X > 96 ? tx(X - 14, Y - 2, "wet ground", 600, "end") : tx(Math.max(4, x(a)), Math.max(top + 10, yg(year.ground_idx[hi]) + 24), "wet ground", 600, "start"); }
      /* dates along the bottom */
      const ly = H - 5, ends = [[0, fmt.dm(day(a)), "start"], [W, fmt.dm(day(b)), "end"]]; let last = fmt.dm(day(a)).length * 6.5 + 14; const months = [];
      for (let i = a + 1; i < b; i++) if (day(i).slice(8) === "01") months.push(i);
      const every = months.length > 7 ? Math.ceil(months.length / (wide ? 12 : 4)) : 1;
      months.forEach((i, k) => { const X = x(i), t = months.length > 3 ? fmt.month(day(i)).slice(0, 3) : "1 " + fmt.month(day(i)).slice(0, 3); if (k % every || X - 18 < last || X + 18 > W - 46) return;
        o += `<line x1="${X.toFixed(1)}" x2="${X.toFixed(1)}" y1="${base}" y2="${base + 5}" stroke="#4D5E69"/>` + tx(X, ly, t, 400, "middle", "#4D5E69"); last = X + 22; });
      ends.forEach(e => { o += tx(e[0], ly, e[1], 400, e[2], "#4D5E69"); });
      if (sel) o += `<rect x="${Math.min(sel[0], sel[1]).toFixed(1)}" y="${top}" width="${Math.abs(sel[1] - sel[0]).toFixed(1)}" height="${h}" fill="#17486F" opacity=".14"/>`;
      const g = year.ground_idx, say = `Rain each day and the ground index from ${fmt.dmy(day(a))} to ${fmt.dmy(day(b))}. The ground index was ${Math.round(g[a])} at the start` + (T >= a && T <= b ? ` and is ${Math.round(g[T])} today (${ground(g[T])}). ` : `, and ${Math.round(g[b])} at the end. `) + "The forecast counts rain over three days: today and the two before.";
      box.querySelector("svg") && box.querySelector("svg").remove();
      box.insertAdjacentHTML("afterbegin", `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(say)}">${o}</svg>`);
    }
    const at = px => Math.max(a, Math.min(b, a + Math.floor(px / W * (b - a + 1))));
    const tip = $("tip");
    function read(px) { const i = at(px), r = year.rain_mm[i]; tip.innerHTML = `<b>${esc(fmt.short(day(i)))}</b>Rain ${i > T ? "forecast " : ""}${esc(U.rain(r))}<br>Ground index ${Math.round(year.ground_idx[i])} (${ground(year.ground_idx[i])})`;
      tip.hidden = false; const w = tip.offsetWidth; tip.style.left = Math.max(0, Math.min(W - w, px - w / 2)) + "px"; tip.style.top = "-8px"; }
    const press = k => document.querySelectorAll("#spans .btn").forEach(x => x.setAttribute("aria-pressed", String(x.dataset.span === k)));
    const go = (p, q) => { p = Math.max(0, Math.round(p)); q = Math.min(N - 1, Math.round(q)); if (q - p < 6) { const m = (p + q) / 2; p = Math.max(0, Math.round(m - 3)); q = Math.min(N - 1, p + 6); } a = p; b = q; press(""); draw(); };
    const X = e => e.clientX - box.getBoundingClientRect().left, ptrs = new Map(); let pinch = null;
    box.addEventListener("pointerdown", e => { if (e.pointerType === "mouse" && e.button) return; ptrs.set(e.pointerId, X(e)); tip.hidden = true;
      if (ptrs.size === 1) sel = [X(e), X(e)]; else if (ptrs.size === 2) { sel = null; const v = [...ptrs.values()]; pinch = { d: Math.max(20, Math.abs(v[0] - v[1])), c: a + (v[0] + v[1]) / 2 / W * (b - a + 1), a, b }; } });
    box.addEventListener("pointermove", e => { if (!ptrs.has(e.pointerId)) { if (e.pointerType === "mouse") read(X(e)); return; }
      ptrs.set(e.pointerId, X(e)); if (pinch && ptrs.size === 2) { const v = [...ptrs.values()], k = pinch.d / Math.max(20, Math.abs(v[0] - v[1])); go(pinch.c - (pinch.c - pinch.a) * k, pinch.c + (pinch.b - pinch.c) * k); }
      else if (sel) { if (!box.hasPointerCapture(e.pointerId)) box.setPointerCapture(e.pointerId); sel[1] = Math.max(0, Math.min(W, X(e))); draw(); } });
    const up = e => { if (!ptrs.delete(e.pointerId)) return; if (sel && e.type === "pointerup") { const [p, q] = [Math.min(...sel), Math.max(...sel)], i = at(p), j = at(q); sel = null; if (q - p > 12) go(i, j); else { draw(); read(X(e)); } } else { sel = null; draw(); } if (ptrs.size < 2) pinch = null; };
    box.addEventListener("pointerup", up); box.addEventListener("pointercancel", up);
    box.addEventListener("pointerleave", () => { tip.hidden = true; });
    box.addEventListener("touchmove", e => { if (e.touches.length > 1) e.preventDefault(); }, { passive: false });
    $("spans").addEventListener("click", e => { const k = e.target.dataset.span; if (!k) return; [a, b] = SPAN[k]; a = Math.max(0, a); press(k); draw(); });
    new ResizeObserver(() => { if (Math.abs(box.clientWidth - W) > 1) draw(); }).observe(box); draw();
  }

  (async () => {
    const [f, c, lr, tr] = await Promise.all(["forecast", "conditions", "latest_results", "track_record"].map(LM.tryGet)), year = c && c.year;
    const days = today(f, year);
    if (days) { week(days); whyText(days[0], year); } else { $("week").hidden = true; $("w-rain").hidden = $("w-ground").hidden = true; }
    if (year) chart(year); else { $("chart").hidden = $("spans").hidden = $("chartnote").hidden = true; }
    if (lr) results(lr); else $("reslist").innerHTML = '<p class="small">The results could not be loaded.</p>';
    if (tr) work(tr, surfriderTests(f, lr, await LM.tryGet("record"))); else $("score").textContent = "The record could not be loaded.";   // the long record is the largest file, so it comes last
    document.body.dataset.ready = "1";
    if (location.hash) { const t = document.querySelector(location.hash); if (t) t.scrollIntoView(); }
  })();
})();
