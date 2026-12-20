/* The Forecast page. Everything shown is read from docs/api/v1/. */
(function () {
  "use strict";
  const { $, esc, fmt, add, between, num, in10, U, ground, out, bar } = LM;
  const COUNTY = "https://smchealth.org/division/divisions/environmental-health-services/permits-business-services/water-protection-and-land-use/beach-creek-monitoring-program/";
  const SURF = "https://bwtf.surfrider.org/";
  const NONE = 0.25;                       // mm: less than a hundredth of an inch counts as no rain
  const now = LM.today();
  const tenths = key => in10(key) + " in 10";
  // a failed result: paler near the limit, mid when far over (more than three times the limit), brightest over 1,000
  const failedTag = v => `<strong class="tag f${v > 1000 ? 3 : v > 312 ? 2 : 1}">Failed</strong>`;

  LM.arrange($("flow"), [{ cls: "two", items: [
    { cls: "stack", items: ["today", "week", "like", "why", "work"] }, { cls: "stack", items: ["results", "read", "who"] }] }]);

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
  function today(f, year) {
    const el = $("today"), head = `<p class="when">Today · ${esc(fmt.long(now))}</p>`;
    const days = f ? f.days.filter(d => d.date >= now) : [];
    if (!days.length || between(f.issue_date, now) > 1) {
      el.innerHTML = head + `<p class="level"><strong>No current forecast</strong></p><p class="why">The newest forecast has not arrived yet. The latest test results are on this page.</p><p class="last" id="lastpass" hidden></p><p class="safe">Tests fail when bacteria counts are over the state limit. This forecast cannot predict accurately enough to ensure contact is safe.</p>`;
      return null;
    }
    const d = days[0], late = f.issue_date !== now;
    el.innerHTML = head +
      `<p class="level"><strong>About ${tenths(d.level_key)}</strong> tests fail on <a class="tolike" href="#like">days like today</a></p>${bar(in10(d.level_key) / 10, tenths(d.level_key))}` +
      `<p class="last" id="lastpass" hidden></p>` +
      (d.beyond_experience ? `<p class="why">${/ground/i.test(d.beyond_reason || "") && !/rain over/i.test(d.beyond_reason || "") ? "Ground this wet" : "This much rain"} is beyond what the forecast was built on, so treat this level as a rough guide.</p>` : "") +
      `<p class="safe">Tests fail when bacteria counts are over the state limit. This forecast cannot predict accurately enough to ensure contact is safe.</p>` +
      `<p class="issued">Issued ${late ? "yesterday, " : ""}${esc(LM.clock(f.issued_at_utc))}. Experimental. Not an official advisory.</p>`;
    return days;
  }

  /* ---- next 5 days: today, then four days that lean more and more on the rain forecast ---- */
  function week(days) {
    days = days.slice(0, 5);
    const wet = days.find(d => (d.weather && d.weather.rain_day0_mm || 0) >= NONE);
    const rain = !wet ? "No rain is forecast in these days." : wet.date === now ? "Rain is forecast today." : `Rain is forecast from ${fmt.weekday(wet.date)}.`;
    $("days").innerHTML = days.map((d, i) => { const x = fmt.wd(d.date).split(" ");
      return `<button type="button" class="day" data-i="${i}" aria-pressed="false"><span class="d">${x[0]} <span>${x[1]}</span></span>${bar(in10(d.level_key) / 10, tenths(d.level_key) + (i ? ", depends on the rain forecast" : ""), i ? "est e" + Math.min(i, 4) : "")}<span class="o" aria-hidden="true">${tenths(d.level_key)}</span></button>`; }).join("");
    $("weeknote").textContent = rain + " Striped days are further ahead, so they depend more on the rain forecast.";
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
    const line = r => over(r) ? "over the limit" : "under the limit";     // the latest sample only; the county's 30-day average is not shown here
    $("reslist").innerHTML = rows.map(r => `<div class="res" data-place="${r.place === "Pump station" ? "pump" : "mouth"}" data-tone="${over(r) ? "f" + (r.result_mpn > 1000 ? 3 : r.result_mpn > 312 ? 2 : 1) : "pass"}"><div class="r1"><strong>${r.place}</strong><span><span class="fig">${num(r.result_mpn)}</span> ${over(r) ? failedTag(r.result_mpn) : "<strong>Passed</strong>"}</span></div>` +
      `<p class="small">${out(r.url, r.who)}${r.extra} · ${esc(fmt.long(r.date))} · ${esc(LM.ago(r.date, now))}</p><p class="small">${esc(line(r))}</p></div>`).join("");

    /* on a full screen, a result and its place on the map light up together */
    // the marker takes the colour of the result pointed at; pointing at the marker itself uses that place's newest result
    const light = (place, tone) => { document.querySelectorAll("#results .pin, #reslist .res").forEach(e => { const pin = e.classList.contains("pin");
      e.classList.toggle("on", !!place && e.dataset.place === place); e.classList.toggle("off", !!place && pin && e.dataset.place !== place);
      if (pin) { e.classList.remove("f1", "f2", "f3", "pass"); if (place && e.dataset.place === place && tone) e.classList.add(tone); } }); };
    const placeOf = e => { const el = e.target.closest("[data-place]"); return el ? el.dataset.place : null; };
    const toneOf = e => { const el = e.target.closest("[data-place]"); if (!el) return null; const row = el.dataset.tone ? el : document.querySelector(`#reslist .res[data-place="${el.dataset.place}"]`); return row ? row.dataset.tone : null; };
    if (!results.wired) { results.wired = true; [$("reslist"), document.querySelector("#results .map svg")].forEach(el => { if (!el) return;
      el.addEventListener("pointerover", e => light(placeOf(e), toneOf(e))); el.addEventListener("pointerleave", () => light(null));
      el.addEventListener("focusin", e => light(placeOf(e), toneOf(e))); el.addEventListener("focusout", () => light(null)); }); }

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
    const bad = t => t.compared_to_standard === "over";
    $("score").hidden = true;
    $("cards").innerHTML = all.map(t => { const k = t.forecasts.lead0.level_key;
      return `<article><p class="when">${esc(fmt.short(t.date))}</p><div class="said"><p class="kicker">The forecast said</p><p><strong>About ${tenths(k)}</strong> tests fail</p>${bar(in10(k) / 10, tenths(k))}</div>` +
        `<div class="found"><p class="kicker">The test found</p><p>${bad(t) ? failedTag(t.result_mpn) : "<strong>Passed</strong>"}</p><p class="tiny">${num(t.result_mpn)} bacteria, limit 104 · ${t.who}</p></div></article>`; }).join("");
  }

  /* ---- why today is at this level ---- */
  function whyText(d, year) {
    const r = d.inputs.rain3_mm, g = d.inputs.ground_idx, w = ground(g), m = monthOfRain(year), R = d.push && d.push.rain3.direction, G = dirOf(d, "ground");
    $("w-rain").innerHTML = "<strong>Rain:</strong> " + esc(r < NONE ? "none in the last three days, so no push either way."
      : R === "up" ? `${U.rain(r)} over the last three days. Tests fail more often after rain, so this raises the odds.` : `${U.rain(r)} over the last three days, too little to push either way.`);
    const state = g >= 40 && m ? `${w} since ${m}'s storms` : w === "medium" ? "neither wet nor dry" : w;
    $("w-ground").innerHTML = "<strong>Ground:</strong> " + esc(state + (G === "none" ? ", so it makes little difference today." : `. Tests at the creek mouth fail more often when the ground is dry, so this ${G === "down" ? "lowers" : "raises"} the odds.`));
  }
  function chart(year) {
    const box = $("chart"), N = year.rain_mm.length, T = between(year.from, now), day = i => add(year.from, i);
    const SPAN = { "2w": [T - 14, N - 1], "2m": [Math.max(0, between(year.from, LM.addMonths(now, -2))), N - 1], "1y": [0, N - 1] };
    let a = SPAN["2m"][0], b = SPAN["2m"][1], sel = null, W = 0, plot = [12, 100];
    const gMax = Math.max(100, ...year.ground_idx);
    function draw() {
      W = Math.max(260, box.clientWidth); const wide = W > 480, H = wide ? 268 : 168, top = 12, base = H - 42, h = base - top, n = b - a + 1, s = W / n, fs = wide ? 12 : 11; plot = [top, h];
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
    const tip = $("tip"), vl = document.createElement("div"); vl.className = "vline"; vl.hidden = true; box.appendChild(vl);
    const hide = () => { tip.hidden = vl.hidden = true; };
    function read(px) { const i = at(px), r = year.rain_mm[i]; vl.hidden = false; vl.style.left = ((i - a + .5) * W / (b - a + 1) - .75).toFixed(1) + "px"; vl.style.top = plot[0] + "px"; vl.style.height = plot[1] + "px"; tip.innerHTML = `<b>${esc(fmt.short(day(i)))}</b>Rain ${i > T ? "forecast " : ""}${esc(U.rain(r))}<br>Ground index ${Math.round(year.ground_idx[i])} (${ground(year.ground_idx[i])})`;
      tip.hidden = false; const w = tip.offsetWidth; tip.style.left = Math.max(0, Math.min(W - w, px - w / 2)) + "px"; tip.style.top = "-8px"; }
    const press = k => document.querySelectorAll("#spans .btn").forEach(x => x.setAttribute("aria-pressed", String(x.dataset.span === k)));
    const go = (p, q) => { p = Math.max(0, Math.round(p)); q = Math.min(N - 1, Math.round(q)); if (q - p < 6) { const m = (p + q) / 2; p = Math.max(0, Math.round(m - 3)); q = Math.min(N - 1, p + 6); } a = p; b = q; press(""); hide(); draw(); };
    const X = e => e.clientX - box.getBoundingClientRect().left, ptrs = new Map(); let pinch = null, pinched = false;
    /* On a phone a sheet lies over the chart and takes the touches. The drawing under it is replaced as it moves, and a finger resting on a mark that has been
       replaced would never be reported as lifted: the chart would go on counting it, take the next single finger for a pinch, and then stop zooming. */
    box.insertAdjacentHTML("beforeend", '<div class="grab"></div>');
    /* on a phone one finger reads a day and leaves the page free to scroll; two fingers zoom and move the chart. A mouse drags across a stretch to zoom in on it */
    box.addEventListener("pointerdown", e => { if (e.pointerType === "mouse" && e.button) return; if (e.pointerType !== "mouse" && e.isPrimary) { ptrs.clear(); pinch = sel = null; }          // a first finger: none can be left from before
      ptrs.set(e.pointerId, X(e)); hide();
      if (ptrs.size === 1) { pinched = false; if (e.pointerType === "mouse") sel = [X(e), X(e)]; else read(Math.max(0, Math.min(W, X(e)))); } else if (ptrs.size === 2) { sel = null; pinched = true; const v = [...ptrs.values()]; pinch = { d: Math.max(20, Math.abs(v[0] - v[1])), c: a + (v[0] + v[1]) / 2 / W * (b - a + 1), a, b }; } });
    box.addEventListener("pointermove", e => { if (!ptrs.has(e.pointerId)) { if (e.pointerType === "mouse") read(X(e)); return; }
      ptrs.set(e.pointerId, X(e)); if (pinch && ptrs.size === 2) { const v = [...ptrs.values()], k = pinch.d / Math.max(20, Math.abs(v[0] - v[1])), n = (pinch.b - pinch.a) * k, f = (v[0] + v[1]) / 2 / W; go(pinch.c - f * n, pinch.c + (1 - f) * n); }
      else if (sel) { if (!box.hasPointerCapture(e.pointerId)) box.setPointerCapture(e.pointerId); sel[1] = Math.max(0, Math.min(W, X(e))); draw(); }
      else if (e.pointerType !== "mouse" && !pinched) read(Math.max(0, Math.min(W, X(e)))); });
    const up = e => { if (!ptrs.delete(e.pointerId)) return; if (sel && e.type === "pointerup") { const [p, q] = [Math.min(...sel), Math.max(...sel)], i = at(p), j = at(q); sel = null; if (q - p > 12) go(i, j); else { draw(); read(X(e)); } } else { sel = null; draw(); if (e.type === "pointerup" && e.pointerType !== "mouse" && !pinched) read(Math.max(0, Math.min(W, X(e)))); } if (ptrs.size < 2) pinch = null; };
    box.addEventListener("pointerup", up); box.addEventListener("pointercancel", up); window.addEventListener("pointerup", up); window.addEventListener("pointercancel", up);
    box.addEventListener("pointerleave", e => { if (e.pointerType === "mouse") hide(); });          // a finger's reading stays after it lifts
    box.addEventListener("touchmove", e => { if (e.touches.length > 1) e.preventDefault(); }, { passive: false });
    $("spans").addEventListener("click", e => { const k = e.target.dataset.span; if (!k) return; [a, b] = SPAN[k]; a = Math.max(0, a); press(k); hide(); draw(); });
    new ResizeObserver(() => { if (Math.abs(box.clientWidth - W) > 1) draw(); }).observe(box); draw();
  }

  /* ---- boxes that open and close. The browser remembers which; "How to read it" starts closed ---- */
  const FOLDS = {}, CLOSED = { read: true, why: true };
  let saved = {}; try { saved = JSON.parse(localStorage.getItem("lm-folds") || "{}") || {}; } catch (e) { /* private window */ }
  function setFold(id, open, keep) {
    const f = FOLDS[id]; if (!f) return; f.btn.setAttribute("aria-expanded", String(open)); f.body.hidden = !open;
    if (keep) { saved[id] = open; try { localStorage.setItem("lm-folds", JSON.stringify(saved)); } catch (e) { /* private window */ } }
  }
  function folds() {
    document.querySelectorAll("#flow section.card:not(.hero)").forEach(sec => { const h = sec.querySelector(":scope > h2"); if (!h || !sec.id) return;
      const body = document.createElement("div"); body.className = "fold"; body.id = sec.id + "-body";
      while (h.nextSibling) body.appendChild(h.nextSibling); sec.appendChild(body);
      const btn = document.createElement("button"); btn.type = "button"; btn.className = "fold-b"; btn.setAttribute("aria-controls", body.id);
      while (h.firstChild) btn.appendChild(h.firstChild); h.appendChild(btn);
      FOLDS[sec.id] = { btn, body }; setFold(sec.id, sec.id in saved ? !!saved[sec.id] : !CLOSED[sec.id]);
      btn.addEventListener("click", () => setFold(sec.id, btn.getAttribute("aria-expanded") !== "true", true)); });
  }

  /* "days like today" in the blue box goes to that block, and opens it if it is folded */
  document.addEventListener("click", e => { if (!e.target.closest || !e.target.closest("a.tolike")) return;
    if ($("like").hidden) { e.preventDefault(); return; } if (FOLDS.like) setFold("like", true, true); });

  /* ---- the tests at the creek mouth since 2022, each with the rain and ground index of its day ---- */
  function creekMouthTests(rec, cw, lr, year) {
    const rain = new Map(), grd = new Map(), from = add(LM.like.SINCE, -3);
    rec.daily.forEach(r => { if (r.d >= from && r.d <= now) { rain.set(r.d, r.mm); grd.set(r.d, r.s); } });
    // the daily file runs a few days past the long record; its ground index is only right near its end, so it fills the gap and no more
    if (year) year.rain_mm.forEach((v, k) => { const d = add(year.from, k); if (d <= now && !grd.has(d)) { rain.set(d, v); grd.set(d, year.ground_idx[k]); } });
    const seen = new Set(), tests = [];
    const put = (who, d, v) => { if (v == null || v < 0 || d < LM.like.SINCE || d > now || seen.has(who + d)) return; seen.add(who + d);
      const r3 = (rain.get(d) || 0) + (rain.get(add(d, -1)) || 0) + (rain.get(add(d, -2)) || 0), g = grd.get(d);
      tests.push({ d, v, who, r3, g, fail: v > 104 }); };
    rec.beach.forEach(r => put("c", r.d, r.v)); rec.bwtf.forEach(r => put("s", r.d, r.v));
    if (cw) cw.places.forEach(p => { if (p.key === "lm5") p.rows.forEach(r => put("c", r.date, r.ent)); });
    if (lr) lr.results.forEach(r => { if (r.series === "surfrider_creek_mouth_enterococcus") put("s", r.date, r.result_mpn);
      if (r.series === "lm5_enterococcus") { (r.recent || []).forEach(x => put("c", x.date, x.result_mpn)); put("c", r.date, r.result_mpn); } });
    return { tests: tests.sort((a, b) => a.d.localeCompare(b.d)), rain, grd };
  }

  /* ---- the blue box: when a test last passed ---- */
  function lastPass(tests) {
    const el = $("lastpass"); if (!el || !tests.length) return;
    const last = tests[tests.length - 1], pass = [...tests].reverse().find(t => !t.fail); if (!pass) return;
    const when = d => esc(d.slice(0, 4) === now.slice(0, 4) ? fmt.long(d) : fmt.full(d));
    el.innerHTML = pass.d === last.d ? `The latest test at the creek mouth, on <b>${when(pass.d)}</b>, passed.`
      : `The last test to pass at the creek mouth was on <b>${when(pass.d)}</b>. Every test since has failed.`;
    el.hidden = false;
  }

  /* ---- days like today: the tests on days within three times of the day's rain and ground index ---- */
  function likeBlock(days, data) {
    const S0 = LM.like.SINCE, N = between(S0, now) + 1, el = $("like-chart"), rain = [], grd = [];
    for (let i = 0; i < N; i++) { const d = add(S0, i); rain.push(data.rain.get(d) || 0); grd.push(data.grd.get(d)); }
    const gTop = Math.max(400, ...grd.filter(v => v != null)) * 1.05; let cur = 0, st = null, W = 0;
    let picked = null;                                    // the highlighted test whose details are shown under the chart
    let a = 0, b = N, sel = null, G = null;               // the days in view (drag, pinch or select to change them), a selection being dragged, the last drawing's geometry
    function draw() {
      W = Math.max(260, el.clientWidth); const wide = W > 480, L = wide ? 50 : 30, R = 6, pw = W - L - R, fs = wide ? 12 : 10, ts = wide ? 13 : 11;
      const A0 = 16, AH = wide ? 180 : 118, B0 = A0 + AH + 28, BH = wide ? 46 : 34, C0 = B0 + BH + 28, CH = wide ? 66 : 54, H = C0 + CH + 24;
      const n = b - a, x = i => L + pw * (i + .5 - a) / n, edge = i => L + pw * (i - a) / n, seen = i => i >= a - 1 && i <= b, lo = Math.log10(5); G = { L, pw, hits: [] };
      const hi = Math.log10(30000), ya = v => A0 + AH * (1 - (Math.log10(Math.max(v, 5)) - lo) / (hi - lo));
      const yc = g => C0 + CH * (1 - Math.log10(Math.max(g, 1)) / Math.log10(gTop));
      const T = (X, Y, t, o = {}) => `<text x="${X.toFixed(1)}" y="${Y.toFixed(1)}" font-size="${o.s || fs}" font-weight="${o.w || 400}" fill="${o.c || "#4D5E69"}" text-anchor="${o.an || "start"}">${t}</text>`;
      const note = t => `<tspan font-weight="400" fill="#4D5E69"> · ${esc(t)}</tspan>`;
      let o = "";
      const months = n <= 800; let lastX = -99;           // zoomed in to two years or so: name the months
      for (let y = +S0.slice(0, 4); y <= +now.slice(0, 4); y++) { const s0 = between(S0, y + "-01-01"), i0 = Math.max(a, s0), i1 = Math.min(b, between(S0, y + 1 + "-01-01")); if (i1 <= i0) continue;
        if (s0 > a) o += `<line x1="${edge(s0).toFixed(1)}" x2="${edge(s0).toFixed(1)}" y1="${A0}" y2="${C0 + CH}" stroke="${months ? "#C5D2DB" : "#E6ECF0"}"/>`;
        if (!months) { if (edge(i1) - edge(i0) > 30) o += T((edge(i0) + edge(i1)) / 2, H - 6, y, { an: "middle" }); continue; }
        for (let m = 0; m < 12; m++) { const d = `${y}-${String(m + 1).padStart(2, "0")}-01`, i = between(S0, d), X = edge(i); if (i < a || i >= b || X - lastX < 34 || X > W - 26) continue;
          o += `<line x1="${X.toFixed(1)}" x2="${X.toFixed(1)}" y1="${C0 + CH}" y2="${C0 + CH + 5}" stroke="#4D5E69"/>` + T(X + 2, H - 6, fmt.month(d).slice(0, 3) + (m === 0 || lastX < 0 ? " " + y : "")); lastX = X + (m === 0 || lastX < 0 ? 26 : 0); } }
      /* bacteria */
      o += T(L, A0 - 5, "Bacteria in 100 mL of seawater" + note("dashed: the limit"), { s: ts, w: 600, c: "#10222E" });
      [[10, "10"], [1000, wide ? "1,000" : "1k"], [10000, wide ? "10,000" : "10k"]].forEach(([v, t]) => { o += T(L - 4, ya(v) + 4, t, { an: "end" }); });
      o += T(L - 4, ya(104) + 4, "104", { an: "end", w: 600, c: "#10222E" }) + `<line x1="${L}" x2="${W - R}" y1="${ya(104).toFixed(1)}" y2="${ya(104).toFixed(1)}" stroke="#10222E" stroke-dasharray="4 3"/>`;
      let grey = "", hit = "", ticks = "";
      const big = n < 500 ? 1.3 : 1;                       // fewer days in view: larger marks
      data.tests.forEach(t => { const i = between(S0, t.d); if (i < a || i >= b) return; const X = x(i).toFixed(1), Y = ya(t.v).toFixed(1);
        if (!st.set.has(t)) { grey += `<circle cx="${X}" cy="${Y}" r="${((wide ? 2.2 : 1.6) * big).toFixed(1)}"/>`; return; }
        const c = t.fail ? "#D1541B" : "#2B7BB9"; hit += `<circle cx="${X}" cy="${Y}" r="${((wide ? 4.2 : 3.2) * big).toFixed(1)}" fill="${c}" stroke="#fff" stroke-width=".8"/>`;
        ticks += `<line x1="${X}" x2="${X}" y1="${C0 + CH}" y2="${C0 + CH + 4}" stroke="${c}"/>`; G.hits.push({ t, X: +X, Y: +Y });
        if (t === picked) hit += `<circle cx="${X}" cy="${Y}" r="${((wide ? 4.2 : 3.2) * big + 3).toFixed(1)}" fill="none" stroke="#10222E" stroke-width="1.6"/>`; });
      /* a line down from the chosen test, through that day's rain and ground index */
      const pi = picked ? between(S0, picked.d) : -1, px = pi >= a && pi < b ? x(pi).toFixed(1) : null;
      if (px) o += `<line x1="${px}" x2="${px}" y1="${A0}" y2="${C0 + CH}" stroke="#10222E" stroke-width="1"/>`;
      o += `<g fill="#C5D2DB">${grey}</g>${hit}`;
      /* rain, by week */
      const wk = []; rain.forEach((v, i) => { wk[Math.floor(i / 7)] = (wk[Math.floor(i / 7)] || 0) + v; });
      const top = Math.max(...wk), unit = U.metric ? 1 : 25.4, bw = Math.max(1, pw / (n / 7) * .8);
      o += T(L, B0 - 6, `Rain each week, ${U.rainWord()}`, { s: ts, w: 600, c: "#10222E" }) + T(L - 4, B0 + 8, Math.round(top / unit), { an: "end" }) + T(L - 4, B0 + BH, "0", { an: "end" });
      wk.forEach((v, k) => { if (v > .5 && seen(k * 7) && k * 7 + 6 < b && k * 7 >= a) { const h = BH * v / top; o += `<rect x="${(x(k * 7 + 3) - bw / 2).toFixed(1)}" y="${(B0 + BH - h).toFixed(1)}" width="${bw.toFixed(1)}" height="${h.toFixed(1)}" fill="#1F5F8B"/>`; } });
      o += `<line x1="${L}" x2="${W - R}" y1="${B0 + BH}" y2="${B0 + BH}" stroke="#D5DDE3"/>`;
      /* ground index, with the band that counts as "like" shaded */
      const [g0, g1] = LM.like.groundRange(st.sp), y1 = yc(Math.min(g1, gTop)), y2 = yc(Math.max(g0, 1));
      o += T(L, C0 - 6, "Ground index" + note("shaded: " + LM.like.groundShort(st.sp)), { s: ts, w: 600, c: "#10222E" });
      /* blue under the line, as on the Data page; the band is grey */
      let d = "", area = "", pen = false, last = 0; const step = n > 900 ? 2 : 1, floor = (C0 + CH).toFixed(1), shut = () => { if (pen) area += `L${last} ${floor}Z`; };
      for (let i = Math.max(0, Math.floor(a)); i < Math.min(N, Math.ceil(b)); i += step) { if (grd[i] == null) { shut(); pen = false; continue; } const X = x(i).toFixed(1), Y = yc(grd[i]).toFixed(1);
        d += (pen ? "L" : "M") + X + " " + Y; area += pen ? `L${X} ${Y}` : `M${X} ${floor}L${X} ${Y}`; pen = true; last = X; }
      shut();
      o += `<path d="${area}" fill="#8DB6D6" opacity=".38"/><rect x="${L}" y="${y1.toFixed(1)}" width="${pw}" height="${Math.max(2, y2 - y1).toFixed(1)}" fill="#10222E" opacity=".13"/>`;
      o += `<path d="${d}" fill="none" stroke="#10222E" stroke-width="1.4" stroke-linejoin="round"/>` + T(L - 4, C0 + 8, "wet", { an: "end" }) + T(L - 4, C0 + CH, "dry", { an: "end" }) + ticks;
      if (px && picked.g != null) o += `<circle cx="${px}" cy="${yc(picked.g).toFixed(1)}" r="3.4" fill="#10222E" stroke="#fff" stroke-width="1.2"/>`;
      const say = `Every test at the creek mouth since 2022, with rain and the ground index. ${st.n ? `The ${st.n} on days like ${st.name} are in colour: ${st.f} failed and ${st.n - st.f} passed.` : `None was on a day like ${st.name}.`} The other days are grey.`;
      if (sel) o += `<rect x="${Math.min(sel[0], sel[1]).toFixed(1)}" y="${A0}" width="${Math.abs(sel[1] - sel[0]).toFixed(1)}" height="${C0 + CH - A0}" fill="#17486F" opacity=".14"/>`;
      const was = el.querySelector("svg"); if (was) was.remove();
      el.insertAdjacentHTML("afterbegin", `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(say)}">${o}</svg>`);
      $("like-all").hidden = n >= N;
    }
    /* the details of one highlighted test, as on the Data page: the newest to begin with, then whichever is pointed at or tapped */
    function read() { const box = $("like-read"), t = picked; box.hidden = !t; if (!t) return;
      const row = (k, v) => `<div><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`;
      box.innerHTML = `<p class="rd">${esc(fmt.full(t.d))}</p><div class="rg">` + row(t.who === "s" ? "Surfrider test" : "County test", `${num(t.v)}, ${t.fail ? "failed" : "passed"}`) +
        row("Rain, 3 days", U.rain(t.r3)) + row("Ground index", `${Math.round(t.g)} (${ground(t.g)})`) + "</div>"; }
    function choose(t) { if (!t || t === picked) return; picked = t; draw(); read(); }
    const near = (px, py, reach) => { let best = null, d = reach; G.hits.forEach(h => { const k = Math.hypot(h.X - px, py == null ? 0 : (h.Y - py) * .5); if (k < d) { d = k; best = h.t; } }); return best; };
    /* moving about: on a phone one finger moves the line and leaves the page free to scroll, and two fingers zoom and move the chart; a mouse drags across a stretch to zoom in on it */
    const MINDAYS = 45, at = px => a + (px - G.L) / G.pw * (b - a);
    function go(p, q) { const n = Math.max(MINDAYS, Math.min(N, q - p)), m = (p + q) / 2; p = Math.max(0, Math.min(N - n, q - p < MINDAYS ? m - n / 2 : p)); a = p; b = p + n;
      const inView = t => { const i = between(S0, t.d); return i >= a && i < b; };          // keep the details on a test that is in view
      if (picked && !inView(picked)) { const m = data.tests.filter(t => st.set.has(t) && inView(t)); if (m.length) picked = m[m.length - 1]; read(); }
      draw(); }
    const X = e => e.clientX - el.getBoundingClientRect().left, Y = e => (e.clientY - el.getBoundingClientRect().top) * (el.querySelector("svg").viewBox.baseVal.height / el.querySelector("svg").clientHeight), ptrs = new Map(); let pinch = null, pan = null, x0 = 0;
    el.insertAdjacentHTML("beforeend", '<div class="grab"></div>');          // takes the touches on a phone: see the chart below
    el.addEventListener("pointerdown", e => { if (!G || (e.pointerType === "mouse" && e.button)) return; if (e.pointerType !== "mouse" && e.isPrimary) { ptrs.clear(); pinch = pan = sel = null; }
      ptrs.set(e.pointerId, X(e)); x0 = X(e);
      if (ptrs.size === 2) { sel = pan = null; const v = [...ptrs.values()]; pinch = { d: Math.max(20, Math.abs(v[0] - v[1])), c: at((v[0] + v[1]) / 2), a, b }; }
      else if (e.pointerType === "mouse") sel = [X(e), X(e)]; else { pan = true; choose(near(X(e), null, 1e9)); } });
    el.addEventListener("pointermove", e => { if (!ptrs.has(e.pointerId)) { if (G && e.pointerType === "mouse") choose(near(X(e), Y(e), 16)); return; } ptrs.set(e.pointerId, X(e));
      if (pinch && ptrs.size === 2) { const v = [...ptrs.values()], k = pinch.d / Math.max(20, Math.abs(v[0] - v[1])), n = (pinch.b - pinch.a) * k, f = ((v[0] + v[1]) / 2 - G.L) / G.pw; go(pinch.c - f * n, pinch.c + (1 - f) * n); }
      else if (pan) choose(near(X(e), null, 1e9));          // one finger moves the line to the nearest test on a day like this, however far off
      else if (sel) { if (!el.hasPointerCapture(e.pointerId)) el.setPointerCapture(e.pointerId); sel[1] = Math.max(G.L, Math.min(G.L + G.pw, X(e))); draw(); } });
    const up = e => { if (!ptrs.delete(e.pointerId)) return;
      if (sel) { const p = Math.min(...sel), q = Math.max(...sel); sel = null; if (e.type === "pointerup" && q - p > 12) go(at(p), at(q)); else { draw(); choose(near(X(e), Y(e), 20)); } }
      else if (pan && e.type === "pointerup") choose(near(X(e), null, 1e9));
      if (ptrs.size < 2) pinch = null; if (!ptrs.size) pan = null; };
    el.addEventListener("pointerup", up); el.addEventListener("pointercancel", up); window.addEventListener("pointerup", up); window.addEventListener("pointercancel", up);
    el.addEventListener("dblclick", () => go(0, N));
    /* as on the Data page: pinch on a trackpad (or hold Ctrl or Cmd and scroll) to zoom about the pointer, swipe sideways to move, + and - on the keyboard */
    const zoom = (k, c) => go(c - (c - a) * k, c + (b - c) * k);
    el.addEventListener("wheel", e => { if (!G) return;
      if (e.ctrlKey || e.metaKey) { e.preventDefault(); zoom(Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * .01), Math.max(a, Math.min(b, at(X(e))))); }
      else if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { e.preventDefault(); const dx = e.deltaX / G.pw * (b - a); go(a + dx, b + dx); } }, { passive: false });
    el.addEventListener("touchmove", e => { if (e.touches.length > 1) e.preventDefault(); }, { passive: false });
    $("like-all").addEventListener("click", () => go(0, N));
    el.tabIndex = 0; el.setAttribute("aria-label", "Tests on days like this. Left and right arrows step through them, plus and minus zoom.");
    el.addEventListener("keydown", e => { const c = picked ? between(S0, picked.d) + .5 : (a + b) / 2;
      if (e.key === "+" || e.key === "=") { e.preventDefault(); zoom(.6, c); return; } if (e.key === "-") { e.preventDefault(); zoom(1 / .6, c); return; }
      const k = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!k) return; const m = data.tests.filter(t => st.set.has(t)), i = m.indexOf(picked) + k; if (m[i]) { e.preventDefault(); choose(m[i]); const d = between(S0, m[i].d); if (d < a || d >= b) go(d - (b - a) / 2, d + (b - a) / 2); } });
    const ext = LM.like.extremes(data.tests);
    function pick(k) {
      cur = k; const d = days[k], sp = LM.like.of(d.inputs.rain3_mm, d.inputs.ground_idx, ext);
      const m = data.tests.filter(t => LM.like.has(sp, t.r3, t.g)), f = m.filter(t => t.fail).length, name = k ? fmt.weekday(d.date) : "today";
      st = { sp, set: new Set(m), n: m.length, f, name }; picked = m.length ? m[m.length - 1] : null;
      FOLDS.like.btn.textContent = "Days like " + name;
      $("like-def").innerHTML = `<strong>Days like ${esc(name)}:</strong> ${esc(LM.like.rainWords(sp))}, and ${esc(LM.like.groundWords(sp))}.`;
      $("like-n").textContent = `Since 2022, ${m.length === 1 ? "1 test at the creek mouth was" : m.length ? num(m.length) + " tests at the creek mouth were" : "no tests at the creek mouth were"} taken on days with similar past rain and ground index levels.`;
      $("like-f").innerHTML = m.length >= LM.like.MIN ? `<strong>${f} of ${m.length} failed.</strong>` : m.length ? "That is too few to give a count." : ""; $("like-f").hidden = !m.length;
      document.querySelectorAll("#like .like-day").forEach(e => { e.textContent = "a day like " + name; });
      $("like-link").href = "data/?like=" + d.date;
      document.querySelectorAll("#days .day").forEach((b, i) => b.setAttribute("aria-pressed", String(i === k)));
      draw(); read();
    }
    $("like").hidden = false; pick(0);
    $("days").addEventListener("click", e => { const b = e.target.closest(".day"); if (!b) return; pick(+b.dataset.i); setFold("like", true); });
    new ResizeObserver(() => { if (el.clientWidth && Math.abs(el.clientWidth - W) > 1) draw(); }).observe(el);
  }

  (async () => {
    const [f, c, lr, tr] = await Promise.all(["forecast", "conditions", "latest_results", "track_record"].map(LM.tryGet)), year = c && c.year;
    const days = today(f, year);
    if (days) { week(days); whyText(days[0], year); } else { $("week").hidden = true; $("w-rain").hidden = $("w-ground").hidden = true; }
    if (year) chart(year); else { $("chart").hidden = $("spans").hidden = $("chartnote").hidden = true; }
    if (lr) results(lr); else $("reslist").innerHTML = '<p class="small">The results could not be loaded.</p>';
    folds();
    const [rec, cw] = await Promise.all(["record", "county_weekly"].map(LM.tryGet));   // the long record is the largest file, so it comes last
    if (tr) work(tr, surfriderTests(f, lr, rec)); else $("score").textContent = "The record could not be loaded.";
    if (rec) { const data = creekMouthTests(rec, cw, lr, year); lastPass(data.tests); if (days) likeBlock(days.slice(0, 5), data); }
    document.body.dataset.ready = "1";
    if (location.hash) { const t = document.querySelector(location.hash); if (t) t.scrollIntoView(); }
  })();
})();
