/* Shared by the Forecast, Data and About pages: files, dates, words and units.
   Each page names where the published files are with <html data-docs="…">, the path
   from that page to docs/. Moving the pages only means changing that one attribute. */
window.LM = (function () {
  "use strict";
  const DOCS = document.documentElement.dataset.docs || "./";
  const FILES = { record: DOCS + "beta/explore/data.json" };
  const api = n => DOCS + "api/v1/" + n + ".json";

  const $ = id => document.getElementById(id);
  const esc = v => String(v == null ? "" : v).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  async function get(name) {
    const r = await fetch(FILES[name] || api(name), { cache: "no-cache" });
    if (!r.ok) throw new Error(name + " " + r.status);
    return r.json();
  }
  // for files a page can do without: null instead of an error
  const tryGet = name => get(name).catch(() => null);

  /* ---- dates: plain calendar days, Pacific time ---- */
  const DOW = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const dt = s => new Date(s + "T12:00:00Z");
  const iso = d => d.toISOString().slice(0, 10);
  const add = (s, n) => { const d = dt(s); d.setUTCDate(d.getUTCDate() + n); return iso(d); };
  const addMonths = (s, n) => { const d = dt(s), day = d.getUTCDate(); d.setUTCDate(1); d.setUTCMonth(d.getUTCMonth() + n);
    const last = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 0)).getUTCDate(); d.setUTCDate(Math.min(day, last)); return iso(d); };
  const between = (a, b) => Math.round((dt(b) - dt(a)) / 864e5);
  const today = () => new Date().toLocaleDateString("en-CA", { timeZone: "America/Los_Angeles" });
  const p = s => { const d = dt(s); return { w: DOW[d.getUTCDay()], d: d.getUTCDate(), m: MON[d.getUTCMonth()], y: d.getUTCFullYear() }; };
  const fmt = {
    full: s => { const x = p(s); return `${x.w} ${x.d} ${x.m} ${x.y}`; },      // Monday 30 November 2026
    long: s => { const x = p(s); return `${x.w} ${x.d} ${x.m}`; },             // Monday 30 November
    short: s => { const x = p(s); return `${x.w.slice(0, 3)} ${x.d} ${x.m.slice(0, 3)}`; },  // Mon 30 Nov
    wd: s => { const x = p(s); return `${x.w.slice(0, 3)} ${x.d}`; },          // Mon 30
    dm: s => { const x = p(s); return `${x.d} ${x.m.slice(0, 3)}`; },          // 30 Nov
    dmy: s => { const x = p(s); return `${x.d} ${x.m} ${x.y}`; },              // 30 November 2026
    my: s => { const x = p(s); return `${x.m.slice(0, 3)} ${x.y}`; },          // Nov 2026
    month: s => p(s).m, weekday: s => p(s).w
  };
  const ago = (s, now) => { const k = between(s, now); return k <= 0 ? "today" : k === 1 ? "yesterday" : k + " days ago"; };
  const clock = utc => new Date(utc).toLocaleTimeString("en-US", { timeZone: "America/Los_Angeles", hour: "numeric", minute: "2-digit" }).replace(/\s/g, " ").toLowerCase();
  const num = n => { const v = Math.round(n); return String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ","); };

  /* ---- levels: the same four everywhere, whichever version issued the forecast ---- */
  const IN10 = { lower: 4, usual: 6, high: 8, very_high: 9 };
  const in10 = key => IN10[key];

  /* ---- units: inches and °F unless the reader switches ---- */
  let units = "us"; try { units = localStorage.getItem("lm-units") === "metric" ? "metric" : "us"; } catch (e) { /* private window */ }
  const U = {
    get metric() { return units === "metric"; },
    set(v) { units = v; try { localStorage.setItem("lm-units", v); } catch (e) { /* private window */ } },
    rainVal: mm => units === "metric" ? mm : mm / 25.4,
    rainWord: () => units === "metric" ? "mm" : "inches",
    rain(mm) {                                              // "0.8 in", "20 mm", "none"
      if (mm < 0.05) return "none";
      if (units === "metric") return (mm < 10 ? +mm.toFixed(1) : Math.round(mm)) + " mm";
      const i = mm / 25.4; return i < 0.01 ? "under 0.01 in" : (i < 0.1 ? i.toFixed(2) : i.toFixed(1)) + " in";
    },
    temp: c => units === "metric" ? Math.round(c) + " °C" : Math.round(c * 9 / 5 + 32) + " °F",
    tempVal: c => units === "metric" ? c : c * 9 / 5 + 32
  };

  /* ---- the ground index in words; the bands are those of the paper's Table B1 ---- */
  const ground = g => g >= 100 ? "wet" : g >= 40 ? "fairly wet" : g >= 15 ? "medium" : g >= 6 ? "dry" : "very dry";

  /* ---- the paper's equation (Section 2) ---- */
  const chance = (mm, g) => 1 / (1 + Math.exp(-(2.066 + 0.628 * Math.log(1 + mm) - 1.239 * Math.log10(Math.max(g, 1)))));
  const levelOf = c => c >= 0.85 ? "very_high" : c >= 0.7 ? "high" : c >= 0.5 ? "usual" : "lower";

  /* ---- days like a given day: a ground index within three times of the day's, either way, and rain over three days (the day's own
     and the two before) within three times of the day's. Under 1 mm counts as no rain to speak of, and matches only other such days.
     Three times is the width that came closest to what happened when it was tried on years held back (review of 20 December 2026):
     narrower ranges left too few tests to count, and wider ones matched days that were not alike. Under MIN tests, no count is given. ---- */
  const like = {
    SINCE: "2022-01-01", MIN: 10,
    /* the range for a day. ext holds the extremes of the tests on record, so that an end beyond them reads "or more" or "or less" */
    of(mm, g, ext) { const dry = mm < 1, G = Math.max(g, 1); return { dry, r0: dry ? 0 : Math.max(1, mm / 3), r1: dry ? 1 : mm * 3, g0: G / 3, g1: G * 3, ext: ext || {} }; },
    has(s, mm, g) { if (g == null || mm == null) return false; const G = Math.max(g, 1);
      return G >= s.g0 - 1e-9 && G <= s.g1 + 1e-9 && (s.dry ? mm < 1 : mm >= s.r0 - 1e-9 && mm <= s.r1 + 1e-9); },
    extremes(tests) { const g = tests.map(t => t.g).filter(v => v != null), r = tests.map(t => t.r3).filter(v => v != null);
      return g.length ? { gLo: Math.min(...g), gHi: Math.max(...g), rHi: Math.max(...r) } : {}; },
    groundRange: s => [s.g0, s.g1],
    rainWords(s) { const m = units === "metric", w = m ? "mm" : "inches", a = v => { const x = m ? v : v / 25.4; return m ? String(x < 10 ? +x.toFixed(1) : Math.round(x)) : x < 0.095 ? String(+x.toFixed(2)) : x < 10 ? x.toFixed(1) : String(Math.round(x)); };
      if (s.dry) return `almost no rain over three days (under ${a(1)} ${w})`;
      return s.ext.rHi != null && s.r1 >= s.ext.rHi ? `${a(s.r0)} ${w} of rain or more over three days` : `${a(s.r0)} to ${a(s.r1)} ${w} of rain over three days`; },
    groundShort(s) { const lo = Math.round(s.g0), hi = Math.round(s.g1), top = s.ext.gHi != null && s.g1 >= s.ext.gHi, bottom = s.ext.gLo != null && s.g0 <= s.ext.gLo;
      return top && bottom ? "any" : top ? `${lo} or more` : bottom ? `${hi} or less` : `${lo} to ${hi}`; },
    groundPlain: g => { const w = ground(g); return w === "medium" ? "ground that was neither wet nor dry" : w + " ground"; },
    groundWords(s) { const t = like.groundShort(s); return t === "any" ? "any ground index" : "a ground index of " + t; }
  };

  /* ---- small pieces of page ---- */
  const out = (url, text) => `<a class="ext" href="${esc(url)}">${esc(text)}<span class="out" aria-hidden="true">&nbsp;↗</span><span class="vh"> (opens another site)</span></a>`;
  const bar = (share, label, cls) => `<span class="bar${cls ? " " + cls : ""}" role="img" aria-label="${esc(label)}"><i style="width:${(share * 100).toFixed(1)}%"></i></span>`;

  /* One page, two arrangements: the phone order is the order in the file; on a full screen
     the same sections are moved into columns, so reading and tab order match what is seen. */
  function arrange(root, wide) {
    const ids = [...root.children], mq = matchMedia("(min-width:960px)");
    const build = t => { if (typeof t === "string") return $(t);
      const el = document.createElement("div"); el.className = t.cls; t.items.forEach(x => el.appendChild(build(x))); return el; };
    const run = () => { const keep = document.activeElement;
      if (mq.matches) { const parts = wide.map(build); root.replaceChildren(...parts); } else root.replaceChildren(...ids);
      if (keep && keep !== document.body && document.contains(keep)) keep.focus({ preventScroll: true }); };
    mq.addEventListener("change", run); run();
  }
  /* A pinch on a trackpad reaches Chrome and Firefox as Ctrl and the wheel. Safari sends gesture events of its own instead. Phones send them as well, but there
     the charts follow the fingers themselves, so nothing is done while busy() says a finger is down. zoom(k, e) gets the change since the last event. */
  function trackpadPinch(el, busy, zoom) {
    let last = 0;
    el.addEventListener("gesturestart", e => { if (busy()) return; e.preventDefault(); last = e.scale || 1; }, { passive: false });
    el.addEventListener("gesturechange", e => { if (!last || busy()) return; e.preventDefault(); if (e.scale > 0) { zoom(last / e.scale, e); last = e.scale; } }, { passive: false });
    el.addEventListener("gestureend", e => { if (!last) return; e.preventDefault(); last = 0; }, { passive: false });
  }
  return { DOCS, trackpadPinch, $, esc, get, tryGet, add, addMonths, between, today, fmt, ago, clock, num, in10, U, ground, chance, levelOf, like, out, bar, arrange };
})();
