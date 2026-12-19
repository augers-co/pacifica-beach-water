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

  /* ---- days like a given day: the same rain band and the same ground band.
     The bands are the paper's (Tables B1 and B2). Rain is the day's own and the two before. ---- */
  const RAIN_EDGES = [0.05, 1, 5, 15, 40], GROUND_EDGES = [6, 15, 40, 100];
  const bandOf = (v, edges) => { const k = edges.findIndex(e => v < e); return k < 0 ? edges.length : k; };
  const like = {
    SINCE: "2022-01-01",
    rainBand: mm => bandOf(mm, RAIN_EDGES), groundBand: g => bandOf(g, GROUND_EDGES),
    groundRange: k => [k ? GROUND_EDGES[k - 1] : 0, k < GROUND_EDGES.length ? GROUND_EDGES[k] : Infinity],
    rainWords(k) { const e = units === "metric" ? ["1", "5", "15", "40"] : ["0.04", "0.2", "0.6", "1.6"], w = units === "metric" ? "mm" : "inches";
      return k === 0 ? "no rain over three days" : k === 1 ? `under ${e[0]} ${w} of rain over three days` : k === 5 ? `${e[3]} ${w} of rain or more over three days` : `${e[k - 2]} to ${e[k - 1]} ${w} of rain over three days`; },
    groundShort: k => k === 0 ? "under 6" : k === GROUND_EDGES.length ? "100 or more" : `${GROUND_EDGES[k - 1]} to ${GROUND_EDGES[k]}`,
    groundWords(k) { return (k === 0 ? "a ground index " : "a ground index of ") + like.groundShort(k); }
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
  return { DOCS, $, esc, get, tryGet, add, addMonths, between, today, fmt, ago, clock, num, in10, U, ground, chance, levelOf, like, out, bar, arrange };
})();
