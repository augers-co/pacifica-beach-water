/* The Data page: one chart of the whole record, a map that follows it, and the latest results.
   Reads docs/beta/explore/data.json (the long record, weekly), and from docs/api/v1/ the county's
   weekly tables, the last year of rain, the issued forecasts and Surfrider's newest result. */
(function () {
  "use strict";
  const { $, esc, fmt, add, addMonths, between, num, in10, U, ground } = LM;
  const END = LM.today(), START = "2000-01-01", N = between(START, END) + 1;
  const idx = d => between(START, d), day = i => add(START, i);
  const wideMQ = matchMedia("(min-width:960px)"), wide = () => wideMQ.matches;
  const INK = "#10222E", MUTED = "#4D5E69", PASS = "#2B7BB9", FAIL = "#D1541B";

  /* ---- what can be shown ---- */
  // sh: the mark says who tested. c circle, county; t triangle, Surfrider; d diamond, the Coalition.
  const SER = {
    LMMS: { lane: "LMMS", sh: "d", row: "Linda Mar Bridge", sea: false }, ADMS: { lane: "ADMS", sh: "d", row: "Sanchez Adobe", sea: false },
    PRLT: { lane: "PRLT", sh: "d", row: "Peralta Bridge", sea: false }, SPCM: { lane: "SPCM", sh: "d", row: "Creek mouth, in the creek", sea: false },
    avg: { lane: "avg", sh: "d", row: "Creek average", sea: false },
    creek: { lane: "creek", sh: "c", row: "County test, creek", stat: "county creek tests", sea: false },
    lm5: { lane: "ocean", sh: "c", row: "County test", stat: "county tests", sea: true },
    surf: { lane: "ocean", sh: "t", row: "Surfrider test", stat: "Surfrider tests", sea: true },
    lm7: { lane: "pump", sh: "c", row: "County test, pump station", stat: "pump station tests", sea: true },
    lm6: { lane: "pump", sh: "c", row: "County test, north of the creek", stat: "earlier tests, further north,", sea: true }       // sampled to 2008, about 200 yards beyond the pump station; shares the pump station's switch and strip
  };
  const LANES = [["LMMS", "Linda Mar Bridge"], ["ADMS", "Sanchez Adobe"], ["PRLT", "Peralta Bridge"], ["SPCM", "Creek mouth, in the creek"], ["avg", "Average of the creek places"],
    ["creek", "San Pedro Creek, county test"], ["ocean", "Ocean at the creek mouth"], ["pump", "Ocean north of the creek"]];
  const SVG = { c: '<circle cx="7" cy="7" r="5" fill="#10222E"/>', t: '<path d="M7 2 l5.5 10 h-11 Z" fill="#10222E"/>', d: '<path d="M7 1.4 L12.6 7 L7 12.6 L1.4 7 Z" fill="#10222E"/>',
    bars: '<rect x="2" y="5" width="3" height="8" fill="#1F5F8B"/><rect x="6" y="1" width="3" height="12" fill="#1F5F8B"/><rect x="10" y="8" width="3" height="5" fill="#1F5F8B"/>',
    line: '<path d="M1 11 C5 11 6 3 13 3" fill="none" stroke="#10222E" stroke-width="2"/>' };
  /* by place, with the group that does the testing named under each switch. [key, name, mark, who]; a line of one string is a heading */
  const CO = "San Mateo County", LMC = "Linda Mar Water Quality Coalition", CREEK4 = ["LMMS", "ADMS", "PRLT", "SPCM"];
  const GROUPS = [
    ["ocean", "Ocean", true, [["lm5", "Creek mouth", "c", CO], ["surf", "Creek mouth", "t", "Surfrider"], ["lm7", "North of the creek", "c", CO + ", at the pump station"]]],
    ["creek", "Creek", false, [["Tested by the " + LMC, "", "credit"], ["LMMS", "Linda Mar Bridge", "d"], ["ADMS", "Sanchez Adobe", "d"], ["PRLT", "Peralta Bridge", "d"], ["SPCM", "Creek mouth, in the creek", "d"]]],
    ["wx", "Weather", true, [["rain", "Rain", "bars"], ["ground", "Ground index", "line"]]],
    ["more", "More", false, [["Tests"], ["creek", "San Pedro Creek", "c", CO], ["avg", "Average of the four creek places", "d", LMC],
      ["Weather and water"], ["flow", "Creek flow, estimated", "line"], ["air", "Air temperature", "line"], ["water", "Water temperature, estimated", "line"],
      ["Other records"], ["spills", "Reported sewage spills", "bars"], ["works", "Construction", "bars"],
      ["Extra lines and shading"], ["trend", "Trend lines"], ["shadow", "Days after a storm"], ["warm", "Warm water, no rain"], ["dry", "Tests after 30 days without rain"], ["spillwin", "Tests within a week of a reported sewage spill"]]]
  ];
  const WORKS = [["2001-06-01", "2003-09-30", "Creek mouth and flood control"], ["2003-11-01", "2004-04-30", "Capistrano fish passage"], ["2014-06-20", "2015-10-31", "Highway 1 bridge"],
    ["2017-07-01", "2020-06-30", "Sewer storage basin"], ["2026-04-01", "2026-08-14", "Adobe Drive culvert"]];

  /* ---- the findings. The heading and sentence over the chart follow what is on it (finding(), below): a highlight first, then the places, then the
     length of time. Findings are the paper's, in its words or nearly ---- */
  const ONE_YEAR = () => [idx(add(addMonths(END, -12), 1)), N], THREE_MONTHS = () => [idx(add(addMonths(END, -3), 1)), N];
  const VIEWS = {
    uses: { name: "What the forecast uses", on: ["lm5", "surf", "rain", "ground"], range: ONE_YEAR, btn: "1y", map: "ocean",
      text: "Tests fail more often after rain, and more often when the ground is dry.",
      extra: () => wide() && S.a <= idx("2026-07-01") && S.b >= idx("2026-10-31") && S.b - S.a < 800 ? " The run of failures from July to October came with almost no rain." : "" },
    like: { name: () => "Days like " + (LIKE ? LIKE.name : "today"), on: ["lm5", "surf", "rain", "ground"], range: () => [idx(LM.like.SINCE), N], map: "ocean",
      text: () => LIKE ? `Days like ${LIKE.name}: ${LM.like.rainWords(LIKE.sp)}, and ${LM.like.groundWords(LIKE.sp)}. Since 2022, ${LIKE.n === 1 ? "1 test was" : LIKE.n ? num(LIKE.n) + " tests were" : "no tests were"} taken on days like that${LIKE.n >= LM.like.MIN ? `, and ${num(LIKE.f)} failed` : LIKE.n ? ", which is too few to give a count" : ""}. Those tests are in color, and the rest are gray.` : "" },
    /* the forecast's two patterns, one view each: the tests the pattern is about are in colour and the rest are grey */
    rain: { name: "After rain", on: ["lm5", "surf", "rain"], range: ONE_YEAR, btn: "1y", map: "ocean", pick: i => r3at(i) >= 1, other: "no rain",
      groups: [[() => "after " + amt(40) + " or more", p => p.r >= 40], [() => "after less rain than that", p => p.r >= 1 && p.r < 40], [() => "with almost no rain", p => p.r < 1]],
      text: () => { const big = since22(p => p.r >= 40), none = since22(p => p.r < 1);
        return `At the creek mouth, tests fail most often after rain. Since 2022, ${big.f === big.n ? "all " + num(big.n) : num(big.f) + " of " + num(big.n)} tests taken after ${amt(40)} or more of rain in three days failed. With almost no rain, about ${Math.round(none.f / none.n * 10)} in 10 did. Tests taken after rain are in color, and the rest are gray.`; } },
    dry: { name: "Dry ground", on: ["lm5", "surf", "rain", "ground"], range: ONE_YEAR, btn: "1y", map: "ocean", pick: i => r3at(i) < 1, other: "after rain",
      groups: [[() => "ground index under 15", p => p.r < 1 && p.g < 15], [() => "ground index 15 to 100", p => p.r < 1 && p.g >= 15 && p.g < 100], [() => "ground index 100 or more", p => p.r < 1 && p.g >= 100]],
      text: () => { const dry = since22(p => p.r < 1 && p.g < 6), wet = since22(p => p.r < 1 && p.g >= 100), pc = t => Math.round(t.f / t.n * 100);
        return `With almost no rain, tests at the creek mouth fail more often when the ground is dry: ${pc(dry)}% on the driest ground (a ground index under 6), against ${pc(wet)}% on the wettest (100 or more). Those tests are in color, and the rest are gray.`; } },
    creek: { name: "Along the creek", on: ["LMMS", "ADMS", "PRLT", "SPCM", "rain"], range: () => [idx("2024-07-01"), N], map: "creek",
      text: "The Linda Mar Water Quality Coalition tests four places along the creek on the same morning. In dry weather, counts rise along one stretch, between Sanchez Adobe and Peralta Bridge." },
    pump: { name: "North of the creek", on: ["lm5", "lm7", "rain"], range: () => [idx("2021-07-01"), N], map: "ocean",
      text: () => { const t = paired("lm7");
        return `The county also tests about 200 yards north of the creek mouth, in front of the pump station. On the ${num(t.n)} mornings since July 2021 when it tested both spots, the pump station failed on ${t.other}% and the creek mouth on ${t.mouth}%.`; } },
    eras: { name: "Since 2000", on: ["lm5", "trend"], range: () => [0, N], btn: "all", map: "ocean",
      text: "The beach changed. Of the county's tests at the creek mouth, 9% failed from 2000 to 2013, 35% from 2014 to 2021, and 62% since 2022. The forecast is built only from tests since 2022." }
  };
  /* rain over three days to a day; the creek-mouth ocean tests since 2022 that pass a check; an amount of rain in words */
  const r3at = i => (W.rain[i] || 0) + (W.rain[i - 1] || 0) + (W.rain[i - 2] || 0);
  const tests22 = (a, b) => { const i0 = idx(LM.like.SINCE), o = []; ["lm5", "surf"].forEach(s => pts(s, "ent").forEach(p => { if (p.i >= Math.max(i0, a == null ? 0 : a) && (b == null || p.i <= b) && W.ground[p.i] != null) o.push({ i: p.i, v: p.v, r: r3at(p.i), g: W.ground[p.i], s }); })); return o; };
  const since22 = ok => tests22().filter(ok).reduce((t, p) => ({ n: t.n + 1, f: t.f + (p.v > 104 ? 1 : 0) }), { n: 0, f: 0 });
  /* the county's tests at the creek mouth and at another ocean station on the same mornings */
  const paired = s => { const m = new Map(pts("lm5", "ent").map(p => [p.i, p.v])), o = pts(s, "ent").filter(p => m.has(p.i)), pc = k => o.length ? Math.round(k / o.length * 100) : 0;
    return { n: o.length, other: pc(o.filter(p => p.v > 104).length), mouth: pc(o.filter(p => m.get(p.i) > 104).length) }; };
  const amt = mm => LM.U.metric ? mm + " mm" : +(mm / 25.4).toFixed(mm < 2.5 ? 2 : 1) + " inches";
  const ERAS = [["2000-01-01", "2000 to 2013", "9% failed"], ["2014-01-01", "2014 to 2021", "35% failed"], ["2022-01-01", "since 2022", "62% failed"]];

  const S = { view: "uses", hl: "", last: "", an: "ent", on: new Set(VIEWS.uses.on), a: 0, b: N, cur: N - 1, map: "ocean", who: "all", open: new Set(GROUPS.filter(g => g[2]).map(g => g[0])) };
  const D = { ent: {}, ec: {} };                       // D[analyte][series] = [{i, v}] in date order
  const W = { rain: [], ground: [], flow: [], air: [], water: [] };
  const DRY = [], SHADE = [], SPILLDAY = new Map(), NEARSPILL = new Set(), FC = new Map(), FCDAY = new Map(); let spills = [];
  let LIKE = null;                                     // the day the "Days like" view is about, and the test days within its range of rain and ground index
  /* which finding goes with what is on the chart */
  function finding() {
    if (S.hl) return S.hl;
    const creek = CREEK4.some(k => S.on.has(k)), pump = S.on.has("lm7");
    if (creek && !(pump && S.last === "pump")) return "creek"; if (pump) return "pump";
    return S.on.has("lm5") && S.a < idx("2014-01-01") && S.b > idx("2022-06-01") ? "eras" : "uses";
  }
  /* S.an is "ent", "ec" or "both". With both, each place gets one strip for each bacteria, because their
     limits differ, and their counts are never added together. A pair is one series and one bacteria. */
  const WORD = { ent: "enterococcus", ec: "E.\u00a0coli" }, both = () => S.an === "both", ans = () => both() ? ["ent", "ec"] : [S.an];
  const limit = (s, an) => an === "ent" ? 104 : SER[s].sea ? 400 : 320;
  const pts = (s, an) => D[an][s] || [];
  const has = s => ans().some(an => pts(s, an).length);
  const pairs = () => Object.keys(SER).filter(s => S.on.has(s)).flatMap(s => ans().filter(an => pts(s, an).length).map(an => ({ s, an })));
  const shown = () => [...new Set(pairs().map(p => p.s))];
  const failed = (s, an, v) => v > limit(s, an);

  function load(rec, cw, cond, fc, lr) {
    rec.daily.forEach(r => { const i = idx(r.d); if (i < 0 || i >= N) return; W.rain[i] = r.mm; W.ground[i] = r.s; W.flow[i] = r.f; W.air[i] = r.t; W.water[i] = r.wt; });
    if (cond) {                                         // the daily file is newer than the weekly one
      if (cond.year) cond.year.rain_mm.forEach((v, k) => { const i = idx(cond.year.from) + k; if (i < N) { W.rain[i] = v; if (W.ground[i] == null) W.ground[i] = cond.year.ground_idx[k]; } });   // the daily file's ground index is only right near its end
      cond.days.forEach(r => { const i = idx(r.date); if (i < N) { W.flow[i] = r.flow_idx; W.air[i] = r.air_temp_mean_c; W.water[i] = r.water_temp_est_c; } });
    }
    const put = (an, s, d, v) => { if (v == null || v < 0 || d < START || d > END) return; const m = D[an][s] || (D[an][s] = new Map()); if (!m.has(d)) m.set(d, v); };
    rec.beach.forEach(r => { put("ent", "lm5", r.d, r.v); put("ec", "lm5", r.d, r.ec); });
    (rec.pump || []).forEach(r => { put("ent", "lm7", r.d, r.v); put("ec", "lm7", r.d, r.ec); });          // the state's copy, July 2021 to March 2026; the weekly tables below carry on from April 2026
    (rec.north || []).forEach(r => { put("ent", "lm6", r.d, r.v); put("ec", "lm6", r.d, r.ec); });
    rec.creek.forEach(r => put("ec", "creek", r.d, r.v));
    rec.bwtf.forEach(r => put("ent", "surf", r.d, r.v));
    rec.sites.forEach(r => { if (["LMMS", "ADMS", "PRLT", "SPCM"].includes(r.s)) { put("ent", r.s, r.d, r.ent); put("ec", r.s, r.d, r.ec); } });
    if (cw) cw.places.forEach(p => p.rows.forEach(r => { if (p.key !== "creek") put("ent", p.key, r.date, r.ent); put("ec", p.key, r.date, r.ecoli); }));
    if (lr) { const s = lr.results.find(r => r.series === "surfrider_creek_mouth_enterococcus"); if (s) put("ent", "surf", s.date, s.result_mpn); }
    ["ent", "ec"].forEach(an => { const by = {};          // the average: mornings with at least three of the four places
      ["LMMS", "ADMS", "PRLT", "SPCM"].forEach(s => (D[an][s] || new Map()).forEach((v, d) => { (by[d] = by[d] || []).push(Math.max(v, 1)); }));
      Object.entries(by).forEach(([d, v]) => { if (v.length >= 3) put(an, "avg", d, Math.exp(v.reduce((a, x) => a + Math.log(x), 0) / v.length)); });
      Object.keys(D[an]).forEach(s => { D[an][s] = [...D[an][s]].map(([d, v]) => ({ i: idx(d), v })).sort((x, y) => x.i - y.i); }); });
    let last = -999, sh = 0; for (let i = 0; i < N; i++) { const r = W.rain[i] || 0; if (r >= 1) last = i; DRY[i] = last < 0 ? 0 : i - last; sh = .73 * sh + r; SHADE[i] = sh; }
    spills = rec.spills.map(s => ({ i: idx(s.d), gal: s.gal, loc: s.loc })).filter(s => s.i >= 0 && s.i < N);
    spills.forEach(s => { SPILLDAY.set(s.i, (SPILLDAY.get(s.i) || 0) + (s.gal || 0)); for (let k = 0; k <= 7; k++) NEARSPILL.add(s.i + k); });
    if (fc && fc.issued_so_far) fc.issued_so_far.forEach(f => FC.set(idx(f.date), f));
    if (fc && fc.days) fc.days.forEach(d => FCDAY.set(d.date, d));
  }
  /* The "Days like" view: tests on days within three times of day d's rain and ground index (LM.like). For today and the days ahead the
     forecast's own inputs are used, as on the Forecast page; for a past day, the record's. False if d cannot be read. */
  function setLike(d) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(d) || d < LM.like.SINCE) return false;
    const i = idx(d), f = d >= END ? FCDAY.get(d) : null, r3 = i => (W.rain[i] || 0) + (W.rain[i - 1] || 0) + (W.rain[i - 2] || 0);
    if (!f && (i >= N || W.ground[i] == null)) return false;
    const days = new Set(), i0 = idx(LM.like.SINCE), tests = [];
    ["lm5", "surf"].forEach(s => pts(s, "ent").forEach(p => { if (p.i >= i0 && W.ground[p.i] != null) tests.push({ i: p.i, v: p.v, r3: r3(p.i), g: W.ground[p.i] }); }));
    const sp = LM.like.of(f ? f.inputs.rain3_mm : r3(i), f ? f.inputs.ground_idx : W.ground[i], LM.like.extremes(tests));
    let n = 0, bad = 0;
    tests.forEach(p => { if (!LM.like.has(sp, p.r3, p.g)) return; days.add(p.i); n++; if (p.v > 104) bad++; });
    LIKE = { date: d, sp, days, n, f: bad, name: d === END ? "today" : d.slice(0, 4) === END.slice(0, 4) ? fmt.long(d) : fmt.full(d), pill: d === END ? "Days like today" : "Days like " + fmt.dm(d) };
    return true;
  }

  /* ---- the chart ---- */
  let G = null;                                         // geometry of the last drawing
  const YL = v => Math.max(0, Math.min(1, (Math.log10(Math.max(v, 10)) - 1) / (Math.log10(30000) - 1)));
  const mark = (sh, x, y, r) => sh === "c" ? `M${(x - r).toFixed(1)} ${y.toFixed(1)}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0Z`
    : sh === "t" ? `M${x.toFixed(1)} ${(y - r * 1.15).toFixed(1)}l${(r * 1.12).toFixed(1)} ${(r * 2.05).toFixed(1)}h${(-r * 2.24).toFixed(1)}Z` : `M${x.toFixed(1)} ${(y - r * 1.25).toFixed(1)}l${(r * 1.25).toFixed(1)} ${(r * 1.25).toFixed(1)}l${(-r * 1.25).toFixed(1)} ${(r * 1.25).toFixed(1)}l${(-r * 1.25).toFixed(1)} ${(-r * 1.25).toFixed(1)}Z`;
  function ticks(a, b, px) {
    const n = b - a, out = [], first = Math.ceil(a), p = d => d.split("-").map(Number), roomy = px > 450;
    if (n <= 62) { const step = n <= 16 ? (roomy ? 1 : 3) : n <= 32 ? (roomy ? 3 : 7) : 7; for (let i = first; i < b; i++) if ((N - 1 - i) % step === 0) out.push([i, fmt.dm(day(i))]); return out; }
    let [y, m] = p(day(Math.max(0, Math.floor(a)))); const years = n > 1500, yStep = n > 5500 ? (roomy ? 2 : 5) : 1, mStep = years ? 12 : n > 800 ? (roomy ? 3 : 6) : n > 420 ? (roomy ? 2 : 4) : roomy ? 1 : n > 200 ? 2 : 1;
    const past = day(Math.floor(a)) < addMonths(END, -13);
    for (;; m++) { if (m > 12) { m = 1; y++; } const i = idx(`${y}-${String(m).padStart(2, "0")}-01`); if (i >= b) break; if (i < a) continue;
      if (years) { if (m === 1 && y % yStep === 0) out.push([i, String(y)]); } else out.push([i, (m - 1) % mStep ? "" : m === 1 && past ? String(y) : fmt.month(day(i)).slice(0, 3)]); }
    return out;
  }
  const geo = v => Math.exp(v.reduce((a, x) => a + Math.log(Math.max(x, 1)), 0) / v.length);
  function trend(pts, span) { const k = span > 1500 ? 25 : 4; return pts.length < 2 * k + 1 ? [] : pts.map((p, j) => j < k || j >= pts.length - k ? null : { i: p.i, v: geo(pts.slice(j - k, j + k + 1).map(q => q.v)) }).filter(Boolean); }

  function draw() {
    const box = $("chart"), w = box.clientWidth; if (!w) return; S.view = finding();
    const big = w > 500, L = big ? 46 : 30, R = big ? 14 : 6, pw = w - L - R, { a, b } = S, n = b - a, s = pw / n;
    const x = i => L + (i + .5 - a) * s, fs = big ? 11 : 10, ts = big ? 12 : 11, i0 = Math.max(0, Math.floor(a)), i1 = Math.min(N - 1, Math.ceil(b) - 1);
    const T = (X, Y, t, o = {}) => `<text x="${X.toFixed(1)}" y="${Y.toFixed(1)}" font-size="${o.s || fs}" font-weight="${o.w || 400}" fill="${o.c || MUTED}" text-anchor="${o.an || "start"}"${o.halo ? ' stroke="#fff" stroke-width="3" stroke-linejoin="round" paint-order="stroke"' : ""}>${esc(t)}</text>`;
    const H = (y, c, d) => `<line x1="${L}" x2="${w - R}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" stroke="${c || "#E6ECF0"}"${d || ""}/>`;
    const PR = pairs(), lanes = LANES.flatMap(l => ans().map(an => [l[0], l[1], an])).filter(l => PR.some(k => SER[k.s].lane === l[0] && k.an === l[2])), many = lanes.length > 1;
    const lh = big ? (lanes.length === 1 ? 230 : lanes.length === 2 ? 170 : lanes.length <= 4 ? 110 : 90) : (lanes.length === 1 ? 150 : lanes.length === 2 ? 120 : 84), small = big ? 70 : 46, gap = big ? 40 : 30;
    let y = big ? 16 : 14, o = ""; G = { x, L, R, w, pw, s, big, dots: [], top: y };
    const body = [], strips = [];

    /* bacteria, one strip for each place (and for each bacteria, when both are on) */
    lanes.forEach(([id, name, an], li) => { const top = y, h = lh, Y = v => top + h - YL(v) * h, ks = PR.filter(k => SER[k.s].lane === id && k.an === an).map(k => k.s), lim = limit(ks[0], an), yl = Y(lim); let q = "";
      const bact = an === "ec" ? "E. coli" : both() ? "Enterococcus" : "Bacteria";
      const title = !many ? (big ? `${bact} in 100 mL of ${SER[ks[0]].sea ? "seawater" : "creek water"}, ${id === "ocean" ? "at the creek mouth" : id === "pump" ? "north of the creek" : name}` : `${bact} in 100 mL of ${SER[ks[0]].sea ? "seawater" : "creek water"}`)
        : both() ? `${name}, ${WORD[an]}${li === 0 && big ? " (count in 100 mL)" : ""}` : li === 0 && big ? `${name} (${bact === "Bacteria" ? "bacteria" : bact} in 100 mL)` : name;
      q += T(L, top - 4, title, { s: ts, w: 600, c: INK });
      (h > 100 ? [10, 100, 1000, 10000] : [10, 1000]).forEach(v => { q += H(Y(v)) + T(L - (big ? 8 : 4), Y(v) + 4, big ? num(v) : v >= 1000 ? v / 1000 + "k" : String(v), { an: "end" }); });
      if (S.on.has("shadow")) q += bands(i0, i1, i => SHADE[i] >= 2 ? Math.min(Math.sqrt(SHADE[i] / 80) * .55, .5) : 0, "#8DB6D6", top, h);
      if (S.on.has("warm")) q += bands(i0, i1, i => W.water[i] != null && W.water[i] >= 14.5 && W.flow[i] <= 5 ? Math.min((W.water[i] - 14.5) / 6 * .4 + .12, .45) : 0, "#E3C77A", top, h);
      q += `<rect x="${L}" y="${top}" width="${pw}" height="${(yl - top).toFixed(1)}" fill="${FAIL}" opacity=".05"/>` + H(yl, INK, ` stroke-width="${big ? 1.5 : 1.2}" stroke-dasharray="5 4"`);
      let count = 0; ks.forEach(k => pts(k, an).forEach(p => { if (p.i >= i0 && p.i <= i1) count++; }));
      const r = count > 700 ? (big ? 2.2 : 1.5) : count > 250 ? (big ? 3 : 2) : big ? 4 : 3, path = { p: "", f: "" }, likeOn = S.view === "like" && LIKE && id === "ocean" && an === "ent", sel = likeOn ? i => LIKE.days.has(i) : id === "ocean" && an === "ent" && VIEWS[S.view].pick ? i => i >= idx(LM.like.SINCE) && VIEWS[S.view].pick(i) : null; let rings = "", grey = "";
      ks.forEach(k => pts(k, an).forEach(p => { if (p.i < i0 || p.i > i1) return; const X = x(p.i), P = Y(p.v), f = failed(k, an, p.v); if (sel && !sel(p.i)) grey += mark(SER[k].sh, X, P, Math.max(1.4, r * .7)); else path[f ? "f" : "p"] += mark(SER[k].sh, X, P, likeOn ? r + .8 : r); G.dots.push({ i: p.i, X, P, r });
        if (S.on.has("dry") && DRY[p.i] > 30) rings += `<circle cx="${X.toFixed(1)}" cy="${P.toFixed(1)}" r="${r + 2.6}" fill="none" stroke="${INK}" stroke-width="1.2"/>`;
        if (S.on.has("spillwin") && NEARSPILL.has(p.i)) rings += `<circle cx="${X.toFixed(1)}" cy="${P.toFixed(1)}" r="${r + 4.6}" fill="none" stroke="${INK}" stroke-width="1.4" stroke-dasharray="3 2.4"/>`; }));
      const op = count > 700 ? ' opacity=".7"' : "";
      q += (grey ? `<path d="${grey}" fill="#C5D2DB"/>` : "") + `<path d="${path.p}" fill="${PASS}"${op}/><path d="${path.f}" fill="${FAIL}"${op}/>${rings}`;
      if (S.on.has("trend") || S.view === "eras") ks.filter(k => S.on.has("trend") || k === "lm5").forEach(k => { const t = trend(pts(k, an), n).filter(p => p.i >= i0 - 60 && p.i <= i1 + 60); if (t.length < 2) return; const d = "M" + t.map(p => x(p.i).toFixed(1) + " " + Y(p.v).toFixed(1)).join("L");
        q += `<g clip-path="url(#plot)"><path d="${d}" fill="none" stroke="#fff" stroke-width="5" opacity=".9"/><path d="${d}" fill="none" stroke="${INK}" stroke-width="2"${ks.indexOf(k) ? ' stroke-dasharray="6 3"' : ""}/></g>`; });
      if (S.view === "eras" && id === "ocean" && an === "ent" && S.on.has("lm5")) ERAS.forEach(([d, nm, sh], k) => { const e = idx(d), z = k < 2 ? idx(ERAS[k + 1][0]) : N, p = Math.max(x(e), L), z1 = Math.min(x(z), w - R); if (z1 - p < 50) return;
        if (k && e > a) q += `<line x1="${p.toFixed(1)}" x2="${p.toFixed(1)}" y1="${top}" y2="${top + h}" stroke="${INK}" stroke-dasharray="2 3"/>`;
        const tight = z1 - p < 80, X = tight ? z1 - 4 : p + 5, anc = tight ? "end" : "start", t2 = tight ? sh.replace(" failed", "") : sh;
        q += T(X, top + 13, z1 - p > 95 ? nm : nm.replace(" to ", "–"), { halo: 1, c: INK, an: anc }) + T(X, top + 27, t2, { w: 600, c: INK, halo: 1, s: ts, an: anc }); });
      if (id === "pump" && an === "ent" && ks.includes("lm6") && a < idx("2008-09-29")) { const e = Math.max(L, x(idx("2008-10-01"))); q += T(e + 6, top + 13, big ? "To 2008: tested 200 yards further north" : "to 2008: 200 yards", { halo: 1 }) + (big ? "" : T(e + 6, top + 26, "further north", { halo: 1 })); }
      q += T(L + 4, yl - 6, "limit " + lim, { w: 600, c: INK, halo: 1 });
      body.push(q); y += h + gap - (many ? 6 : 0); });

    /* weather, water and the other records */
    const strip = (id, name, h, fn) => { if (!S.on.has(id)) return; const top = y; strips.push(T(L, top - 8, name, { s: ts, w: 600, c: INK }) + fn(top, h)); y += h + gap; };
    const line = (arr, Y, o2 = {}) => { const st = Math.max(1, Math.floor(.7 / s)); let d = "", pen = false; for (let i = Math.max(0, i0 - 1); i <= Math.min(N - 1, i1 + 1); i += st) { const v = arr[i]; if (v == null) { pen = false; continue; } d += (pen ? "L" : "M") + x(i).toFixed(1) + " " + Y(v).toFixed(1); pen = true; }
      return `<g clip-path="url(#plot)">${o2.fill != null && d ? `<path d="${d}L${x(Math.min(N - 1, i1 + 1)).toFixed(1)} ${o2.fill}L${x(Math.max(0, i0 - 1)).toFixed(1)} ${o2.fill}Z" fill="#8DB6D6" opacity=".38"/>` : ""}<path d="${d}" fill="none" stroke="${INK}" stroke-width="${big ? 2 : 1.6}" stroke-linejoin="round"/></g>`; };
    const maxIn = arr => { let m = 0; for (let i = i0; i <= i1; i++) if (arr[i] > m) m = arr[i]; return m; };
    if (lanes.length) y += many ? 8 : big ? 0 : 2;
    strip("rain", `Rain each day, ${U.rainWord()}`, small, (top, h) => { const un = U.metric ? 25 : 25.4, m = Math.max(1, Math.ceil(maxIn(W.rain) / un - .02)), st = m > 4 ? 2 : 1, Y = v => top + h - v / (m * un) * h; let q = "";
      for (let k = 0; k <= m; k += st) if (big || k === 0 || k === m) q += H(Y(k * un), k ? "" : "#D5DDE3") + T(L - (big ? 8 : 4), Y(k * un) + 4, U.metric ? String(k * 25) : String(k), { an: "end" });
      if (s >= 1) { const bw = Math.min(26, Math.max(1, s * .76)); for (let i = i0; i <= i1; i++) if (W.rain[i] > 0) { const z = Math.max(.8, top + h - Y(W.rain[i])); q += `<rect x="${(x(i) - bw / 2).toFixed(1)}" y="${(top + h - z).toFixed(1)}" width="${bw.toFixed(1)}" height="${z.toFixed(1)}" fill="#1F5F8B"/>`;
          if (s > 18 && W.rain[i] >= 1) q += T(x(i), top + h - z - 3, U.rainVal(W.rain[i]).toFixed(U.metric ? 0 : 1), { an: "middle", s: 10, halo: 1 }); } }
      else { let px = -1, mx = 0, d = ""; const put = () => { if (mx > 0) d += `M${(px + .5).toFixed(1)} ${top + h}V${Y(mx).toFixed(1)}`; }; for (let i = i0; i <= i1; i++) { const p = Math.floor(x(i)); if (p !== px) { put(); px = p; mx = 0; } mx = Math.max(mx, W.rain[i] || 0); } put(); q += `<path d="${d}" stroke="#1F5F8B" stroke-width="1" fill="none"/>`; }
      return q; });
    const likeG = S.view === "like" && LIKE;
    strip("ground", (big ? "Ground index: how wet the ground is" : "Ground index") + (likeG ? " · shaded: " + LM.like.groundShort(LIKE.sp) : ""), small, (top, h) => { const m = Math.max(120, maxIn(W.ground)) * 1.04, Y = v => top + h - v / m * h;
      const [g0, g1] = likeG ? LM.like.groundRange(LIKE.sp) : [0, 0], y1 = Y(Math.min(g1, m)), y2 = Y(Math.min(g0, m));
      return line(W.ground, Y, { fill: (top + h).toFixed(1) }) + (likeG ? `<rect x="${L}" y="${y1.toFixed(1)}" width="${pw}" height="${Math.max(2, y2 - y1).toFixed(1)}" fill="#10222E" opacity=".13"/>` : "") + H(top + h, "#D5DDE3") + T(L - (big ? 8 : 4), top + 10, "wet", { an: "end" }) + T(L - (big ? 8 : 4), top + h, "dry", { an: "end" }); });
    strip("flow", "Creek flow, estimated from rain (an index)", small, (top, h) => { const m = Math.max(20, maxIn(W.flow)), Y = v => top + h - Math.sqrt(Math.max(0, v) / m) * h; return line(W.flow, Y, { fill: (top + h).toFixed(1) }) + H(top + h, "#D5DDE3") + T(L - (big ? 8 : 4), top + 10, "high", { an: "end" }) + T(L - (big ? 8 : 4), top + h, "low", { an: "end" }); });
    const temp = (id, name) => strip(id, `${name}, ${U.metric ? "°C" : "°F"}`, small, (top, h) => { const lo = U.metric ? 5 : 40, hi = U.metric ? 25 : 80, mid = U.metric ? 15 : 60, Y = c => { const v = U.tempVal(c); return top + h - Math.max(0, Math.min(1, (v - lo) / (hi - lo))) * h; };
      const yy = v => top + h - (v - lo) / (hi - lo) * h; return [lo, mid, hi].map(v => H(yy(v), v === lo ? "#D5DDE3" : "") + T(L - (big ? 8 : 4), yy(v) + 4, String(v), { an: "end" })).join("") + line(W[id], Y); });
    temp("air", "Air temperature"); temp("water", big ? "Creek water temperature, estimated from the air" : "Creek water temperature, estimated");
    strip("spills", "Reported sewage spills", 16, (top, h) => H(top + h, "#D5DDE3") + spills.filter(p => p.i >= i0 && p.i <= i1).map(p => `<rect x="${(x(p.i) - 1.5).toFixed(1)}" y="${top}" width="3" height="${h}" fill="${INK}"/>`).join(""));
    strip("works", "Construction by the creek", big ? 18 : 30, (top, h) => { let k = 0; return H(top + h, "#D5DDE3") + WORKS.map(([d0, d1, nm]) => { const p = Math.max(L, x(idx(d0))), z = Math.min(w - R, x(Math.min(N - 1, idx(d1)))); if (z < L || p > w - R) return ""; const ry = big ? 0 : 14 * (k++ % 2), W2 = Math.max(3, z - p), fits = nm.length * 5.6 < W2 + 60 || big;
      return `<rect x="${p.toFixed(1)}" y="${top + ry}" width="${W2.toFixed(1)}" height="${big ? 16 : 12}" rx="3" fill="#C5D2DB"/>` + (fits ? T(p + 4 + nm.length * 5.6 > w - R ? w - R : p + 4, top + ry + (big ? 12 : 10), nm, { c: INK, s: 10, halo: 1, an: p + 4 + nm.length * 5.6 > w - R ? "end" : "start" }) : ""); }).join(""); });

    const bottom = y - gap, Hh = bottom + (big ? 28 : 26); G.bottom = bottom; G.H = Hh;
    let grid = "", lastX = -99; ticks(a, b, pw).forEach(([i, t]) => { const X = L + (i - a) * s; grid += `<line x1="${X.toFixed(1)}" x2="${X.toFixed(1)}" y1="${G.top}" y2="${bottom}" stroke="#E6ECF0"/>`; if (t && X - lastX > t.length * 6 + 8 && X + t.length * 6 < w) { grid += T(X + (big ? 3 : 1), bottom + (big ? 20 : 18), t, { s: fs }); lastX = X; } });
    o = `<defs><clipPath id="plot"><rect x="${L}" y="0" width="${pw}" height="${Hh}"/></clipPath></defs>${grid}${body.join("")}${strips.join("")}<g id="cur"></g><rect id="sel" y="${G.top}" height="${bottom - G.top}" width="0" fill="#17486F" opacity=".14"/>`;
    if (!lanes.length && !strips.length) o = T(w / 2, 40, "Nothing is switched on.", { an: "middle", s: 13 });
    $("svg").innerHTML = o; $("svg").setAttribute("viewBox", `0 0 ${w} ${Hh}`); $("svg").style.height = Hh + "px";
    cursor(); words();
  }
  function bands(i0, i1, f, col, top, h) {               // shading, one strip per pixel at most
    const { x, s } = G; let out = "", px = null, m = 0; const step = Math.max(1, Math.ceil(1 / s));
    for (let i = i0; i <= i1; i += step) { m = 0; for (let k = i; k < Math.min(i + step, i1 + 1); k++) m = Math.max(m, f(k)); if (m > 0) out += `<rect x="${(x(i) - s / 2).toFixed(1)}" y="${top}" width="${(s * step + .3).toFixed(1)}" height="${h}" fill="${col}" opacity="${m.toFixed(2)}"/>`; }
    return out;
  }
  function cursor() {
    if (!G) return; const X = G.x(S.cur); const c = $("cur"); if (!c) return;
    if (S.cur < Math.floor(S.a) || S.cur >= S.b) { c.innerHTML = ""; return; }
    c.innerHTML = `<line x1="${X.toFixed(1)}" x2="${X.toFixed(1)}" y1="${G.top}" y2="${G.bottom}" stroke="${INK}"/>` + G.dots.filter(d => d.i === S.cur).map(d => `<circle cx="${d.X.toFixed(1)}" cy="${d.P.toFixed(1)}" r="${d.r + (G.big ? 3 : 2.5)}" fill="none" stroke="${INK}" stroke-width="${G.big ? 2 : 1.6}"/>`).join("") +
      (G.big ? "" : `<circle cx="${X.toFixed(1)}" cy="${G.bottom + 2}" r="7" fill="#17486F" stroke="#fff" stroke-width="2"/>`);
  }

  /* ---- words around the chart ---- */
  function words() {
    const v = VIEWS[S.view], a = Math.max(0, Math.floor(S.a)), b = Math.min(N - 1, Math.ceil(S.b) - 1), ks = shown();
    const val = t => typeof t === "function" ? t() : t;
    $("v-name").textContent = val(v.name); $("v-text").textContent = val(v.text) + (v.extra ? v.extra() : "");
    const lp = $("hl-like"); lp.hidden = !LIKE; if (LIKE) lp.textContent = LIKE.pill;
    document.querySelectorAll("#marks [data-hl]").forEach(p => p.setAttribute("aria-pressed", String(p.dataset.hl === S.hl)));
    const k = new Set(ks.map(s => SER[s].sh)), ic = (g, t, t2) => `<span><svg width="14" height="14" aria-hidden="true">${g}</svg><span class="wide-in">${t}</span><span class="phone-in">${t2 || t}</span></span>`;
    const ring = dash => `<circle cx="7" cy="7" r="5.5" fill="none" stroke="${INK}" stroke-width="1.4"${dash ? ' stroke-dasharray="3 2.4"' : ""}/>`, dotc = c => `<circle cx="7" cy="7" r="5" fill="${c}"/>`;
    $("legend").innerHTML = (k.has("c") ? ic(SVG.c, "San Mateo County test", "County") : "") + (k.has("t") ? ic(SVG.t, "Surfrider test", "Surfrider") : "") + (k.has("d") ? ic(SVG.d, "Coalition test", "Coalition") : "") + (ks.length ? ic(dotc(PASS), "passed") + ic(dotc(FAIL), "failed") : "") + (S.view === "like" && LIKE ? ic(dotc("#C5D2DB"), "other days") : VIEWS[S.view].other && ks.some(s => s === "lm5" || s === "surf") ? ic(dotc("#C5D2DB"), VIEWS[S.view].other + (S.a < idx(LM.like.SINCE) ? ", or before 2022" : "")) : "") +
      (S.on.has("dry") ? ic(ring(), "more than 30 days after rain", "30 days dry") : "") + (S.on.has("spillwin") ? ic(ring(1), "within a week of a reported sewage spill", "near a spill") : "") + (S.on.has("shadow") ? ic('<rect width="14" height="14" fill="#8DB6D6" opacity=".5"/>', "days after a storm") : "") + (S.on.has("warm") ? ic('<rect width="14" height="14" fill="#E3C77A" opacity=".5"/>', "warm water, no rain") : "") +
      (S.on.has("trend") || S.view === "eras" ? ic(`<path d="M1 10 L5 5 L9 8 L13 3" fill="none" stroke="${INK}" stroke-width="2"/>`, `average of ${S.b - S.a > 1500 ? 51 : 9} tests`) : "") +
      `<span class="wide-in">${fmt.dmy(day(a))} to ${fmt.dmy(day(b))} · drag to zoom, point at a day to read it</span>`;
    /* counts for what is in view */
    const cnt = pairs().filter(k => k.s !== "avg" || ks.length === 1).map(k => { const p = pts(k.s, k.an).filter(q => q.i >= a && q.i <= b); return { ...k, n: p.length, f: p.filter(q => failed(k.s, k.an, q.v)).length }; }).filter(c => c.n);
    const sum = an => cnt.filter(c => !an || c.an === an).reduce((t, c) => ({ n: t.n + c.n, f: t.f + c.f }), { n: 0, f: 0 }), kind = ks.length && ks.every(s => SER[s].sea) ? "ocean tests" : ks.length && ks.every(s => !SER[s].sea) ? "creek tests" : "tests";
    const cell = (b1, t, c) => `<div${c ? ` class="${c}"` : ""}><span class="fig">${b1}</span><span class="small">${t}</span></div>`, pct = t => Math.round(t.f / t.n * 100);
    const one = c => cell(`${num(c.f)} of ${num(c.n)}`, esc((SER[c.s].stat ? SER[c.s].stat + " failed" : "failed, " + SER[c.s].row) + (both() ? ", " + WORD[c.an] : "")));
    $("stats").hidden = !ks.length; let said;
    if (both()) { const each = ["ent", "ec"].map(an => [an, sum(an)]).filter(x => x[1].n);
      $("stats").innerHTML = each.map(([an, t]) => cell(`${num(t.f)} of ${num(t.n)}`, `${WORD[an]} tests in view failed (${pct(t)}%)`)).join("") + (cnt.length > each.length ? cnt.map(one).join("") : "");
      said = each.map(([an, t]) => `${num(t.f)} of ${num(t.n)} ${WORD[an]} tests in view failed.`).join(" "); }
    else if (S.view === "like" && LIKE && ks.some(s => s === "lm5" || s === "surf")) { const t = { n: 0, f: 0 };
      ["lm5", "surf"].filter(s => S.on.has(s)).forEach(s => pts(s, "ent").forEach(p => { if (p.i >= a && p.i <= b && LIKE.days.has(p.i)) { t.n++; if (p.v > 104) t.f++; } }));
      $("stats").innerHTML = cell(num(t.n), "tests in view on days like " + esc(LIKE.name), "s1") + cell(t.n ? `${num(t.f)} of ${num(t.n)}` : "0", t.n ? `failed (${pct(t)}%)` : "failed", "s2");
      said = `${num(t.n)} tests in view were on days like ${LIKE.name}; ${num(t.f)} failed.`; }
    else if (VIEWS[S.view].groups && ks.some(s => s === "lm5" || s === "surf")) { const T = tests22(a, b).filter(p => S.on.has(p.s));
      const gs = VIEWS[S.view].groups.map(([lab, ok]) => { const m = T.filter(ok); return { lab: lab(), n: m.length, f: m.filter(p => p.v > 104).length }; });
      $("stats").innerHTML = gs.map(g => cell(g.n ? `${num(g.f)} of ${num(g.n)}` : "none", g.n ? `${esc(g.lab)}: failed (${pct(g)}%)` : esc(g.lab) + ": no tests in view")).join("");
      said = "Of the tests in view since 2022: " + gs.map(g => g.n ? `${g.lab}, ${num(g.f)} of ${num(g.n)} failed` : `${g.lab}, none`).join("; ") + "."; }
    else { const t = sum();
      $("stats").innerHTML = cell(num(t.n), kind + " in view", "s1") + cell(t.n ? `${num(t.f)} of ${num(t.n)}` : "0", t.n ? `<span class="phone-in">tests in view </span>failed (${pct(t)}%)` : "failed", "s2") + (cnt.length > 1 ? cnt.map(one).join("") : "");
      said = `${num(t.n)} ${kind} are in view; ${num(t.f)} failed.`; }
    $("summary").textContent = `The chart runs from ${fmt.dmy(day(a))} to ${fmt.dmy(day(b))}. ${said}`;
    const sl = $("slider"); sl.min = a; sl.max = b; sl.value = S.cur; $("sl-a").textContent = fmt.my(day(a)); $("sl-b").textContent = b === N - 1 ? "Today" : fmt.my(day(b));
    document.querySelectorAll("#times .btn[data-t]").forEach(p => p.setAttribute("aria-pressed", String(p.dataset.t === S.btn)));
    const yr = $("year"); yr.value = S.btn && /^\d{4}$/.test(S.btn) ? S.btn : ""; yr.classList.toggle("sel", !!yr.value);
    read();
  }
  function onDay(i) { return pairs().map(k => ({ ...k, p: pts(k.s, k.an).find(q => q.i === i) })).filter(r => r.p); }
  function read() {
    const i = S.cur, t = onDay(i), r3 = [0, 1, 2].reduce((s, k) => s + (W.rain[i - k] || 0), 0), g = W.ground[i], f = FC.get(i), rows = [], short = [];
    const add2 = (a, b, c, d) => { rows.push([a, b]); short.push([c || a, d || b]); };
    if (!t.length) add2("Tests", "none that day", "Test", "none");
    t.forEach(({ s, an, p }) => { const w = both() ? ", " + WORD[an] : "", res = `${num(p.v)}, ${failed(s, an, p.v) ? "failed" : "passed"}`;
      add2(SER[s].row + w, res, (both() ? SER[s].row : SER[s].row.replace("County test, ", "").replace(", in the creek", " (creek)").replace(/^./, c => c.toUpperCase())) + w, both() ? res : num(p.v)); });
    add2("Rain, that day and two before", U.rain(r3), "Rain, 3 days");
    if (g != null) add2("Ground index", `${Math.round(g)} (${ground(g)})`, "Ground index", ground(g));
    add2("Forecast that morning", f ? `about ${in10(f.level_key)} in 10` : "none yet", "Forecast", f ? `${in10(f.level_key)} in 10` : "none yet");
    if (S.on.has("flow") && W.flow[i] != null) add2("Creek flow, estimated", `index ${num(W.flow[i])}`, "Flow index", num(W.flow[i]));
    if (S.on.has("air") && W.air[i] != null) add2("Air temperature", U.temp(W.air[i]), "Air");
    if (S.on.has("water") && W.water[i] != null) add2("Creek water, estimated", U.temp(W.water[i]), "Water, est.");
    if (S.on.has("spills") && SPILLDAY.has(i)) add2("Reported sewage spill", num(SPILLDAY.get(i)) + " gallons", "Sewage spill", num(SPILLDAY.get(i)) + " gal");
    const row = r => `<div><span>${esc(r[0])}</span><strong>${esc(r[1])}</strong></div>`, d = esc(fmt.full(day(i)));
    $("read-w").innerHTML = `<p class="rd">${d}</p>` + rows.map(row).join(""); $("read-p").innerHTML = `<p class="rd">${d}</p><div class="rg${both() ? " one" : ""}">${short.map(row).join("")}</div>`; $("sl-day").textContent = fmt.full(day(i));
    const c = $("chart"); c.setAttribute("aria-valuemin", Math.floor(S.a)); c.setAttribute("aria-valuemax", Math.ceil(S.b) - 1); c.setAttribute("aria-valuenow", i);
    c.setAttribute("aria-valuetext", fmt.full(day(i)) + ". " + rows.map(r => r.join(": ")).join(". ")); $("slider").setAttribute("aria-valuetext", fmt.full(day(i)));
    map();
  }

  /* ---- the map: one view at a time, following the line on the chart ---- */
  // at: where the marker sits; pin: the true place, where two would otherwise overlap; tx: where its count goes
  const MAPS = {
    ocean: { src: "../assets/map-ocean.svg", alt: "Street map of the south end of Linda Mar beach, where San Pedro Creek meets the ocean",
      pts: [{ n: 1, k: ["lm5", "surf"], at: [65.6, 116.6], tx: [48.6, 120.6, "end"] }, { n: 2, k: ["lm7"], at: [96.5, 87], tx: [79.5, 91, "end"] }] },
    creek: { src: "../assets/map-creek.svg", alt: "Street map of the lower San Pedro Creek valley, from Linda Mar Bridge down to the beach",
      pts: [{ n: 1, k: ["lm5", "surf"], at: [24, 37], pin: [45.2, 35.5], tx: [24, 59, "middle"] }, { n: 2, k: ["lm7"], at: [78, 18], pin: [56.3, 24.8], tx: [93, 22, "start"] }, { n: 3, k: ["SPCM"], at: [78, 46], pin: [49.7, 39], tx: [93, 50, "start"] },
        { n: 4, k: ["PRLT"], at: [101.8, 121], tx: [117, 125, "start"] }, { n: 5, k: ["ADMS"], at: [138.8, 138.4], tx: [154, 142.4, "start"] }, { n: 6, k: ["LMMS"], at: [274.8, 195.3], tx: [259, 199.3, "end"] }] }
  };
  function map() {
    const m = MAPS[S.map], img = $("map-img"); if (img.getAttribute("src") !== m.src) { img.src = m.src; img.alt = m.alt; img.parentNode.classList.toggle("left", S.map === "creek"); }
    const said = [];
    $("map-svg").innerHTML = m.pts.filter(p => p.pin).map(p => `<line x1="${p.at[0]}" y1="${p.at[1]}" x2="${p.pin[0]}" y2="${p.pin[1]}" stroke="${INK}" stroke-width="1"/><circle cx="${p.pin[0]}" cy="${p.pin[1]}" r="2" fill="${INK}"/>`).join("") + m.pts.map(p => {
      const all = p.k.flatMap(k => ans().map(an => { const q = pts(k, an).find(z => z.i === S.cur); return q && { v: q.v, an, f: failed(k, an, q.v) }; })).filter(Boolean).sort((a, b) => b.f - a.f || b.v - a.v), got = all[0];
      said.push(`${p.n}: ${!got ? "not sampled" : both() ? all.map(g => `${WORD[g.an]} ${num(g.v)}, ${g.f ? "failed" : "passed"}`).join(", ") : num(got.v) + (got.f ? ", failed" : ", passed")}`);
      return `<circle cx="${p.at[0]}" cy="${p.at[1]}" r="12" fill="${got ? got.f ? FAIL : PASS : "#C5D2DB"}" stroke="#fff" stroke-width="2.5"/><text x="${p.at[0]}" y="${p.at[1] + 4}" font-size="12" font-weight="600" fill="${got ? "#fff" : INK}" text-anchor="middle">${p.n}</text>` +
        (got && !both() ? `<text x="${p.tx[0]}" y="${p.tx[1]}" font-size="12" font-weight="600" fill="${INK}" text-anchor="${p.tx[2]}" stroke="#fff" stroke-width="3" paint-order="stroke">${num(got.v)}</text>` : ""); }).join("");
    $("key-f").textContent = both() ? "failed for one or both" : "failed";
    $("map-say").textContent = `Results on ${fmt.long(day(S.cur))}. ` + said.join("; ") + ".";
    document.querySelectorAll("#maptabs .btn").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.map === S.map)));
  }
  function places() {
    const share = s => { const p = (D.ent[s] || []).filter(q => q.i >= idx("2024-07-08")); return Math.round(p.filter(q => q.v > 104).length / p.length * 100) + "%"; };
    const two = paired("lm7"), P = [["Ocean at the creek mouth", "County and Surfrider test here", two.mouth + "%"], ["Ocean at the pump station", "County tests here, about 200 yards north", two.other + "%"]];
    if (S.map === "creek") P.push(["Creek mouth, in the creek", "The Coalition tests here", share("SPCM")], ["Peralta Bridge", "The Coalition tests here", share("PRLT")], ["Sanchez Adobe", "The Coalition tests here", share("ADMS")], ["Linda Mar Bridge", "The Coalition tests here", share("LMMS")]);
    $("places").innerHTML = P.map((p, i) => `<li><span class="pn">${i + 1}</span><span class="pt"><span>${p[0]}</span><span class="tiny">${p[1]}</span></span><span class="ps"><strong class="fig">${p[2]}</strong> <span class="tiny">failed</span></span></li>`).join("");
    $("places-note").hidden = S.map !== "creek";
  }

  /* ---- what to show ---- */
  /* Two sets of tests count one bacteria only. Turning one on while the other bacteria is showing switches the chart to both, and says so. */
  const NOTE = { creek: "The county tests for E. coli in the creek, so the chart now shows both bacteria.", surf: "Surfrider tests for enterococcus, so the chart now shows both bacteria." };
  function panel() {
    const seg = (id, opts, cur) => opts.map(([v, t]) => `<button type="button" data-${id}="${v}" aria-pressed="${v === cur}">${t}</button>`).join("");
    $("seg-an").innerHTML = seg("an", [["ent", "Enterococcus"], ["ec", "E. coli"], ["both", "Both"]], S.an); $("seg-un").innerHTML = seg("un", [["us", "inches, °F"], ["metric", "mm, °C"]], U.metric ? "metric" : "us");
    $("picks").hidden = !S.open.has("more");
    const usable = k => !SER[k] || has(k);
    $("groups").innerHTML = GROUPS.map(([id, name, , items]) => { const real = items.filter(i => i[1]), on = real.filter(i => S.on.has(i[0]) && usable(i[0])).length, open = S.open.has(id);
      return `<button type="button" class="gh" data-g="${id}" aria-expanded="${open}"><svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="${open ? "M2.5 4.5 L6 8 L9.5 4.5" : "M4.5 2.5 L8 6 L4.5 9.5"}" fill="none" stroke="#10222E" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg><span>${name}</span><small>${on ? on + " on" : ""}</small></button>` +
        (open ? items.map(([k, t, g, by]) => { if (!t) return `<p class="${g || "sub"}">${k}</p>`; const u = usable(k), o = S.on.has(k) && u; return `<button type="button" class="ly" role="switch" data-k="${k}" aria-checked="${o}"${S.note === k ? ' aria-describedby="ly-note"' : ""}><svg width="14" height="14" aria-hidden="true">${o && g ? SVG[g] : ""}</svg><span>${t}${by ? `<small class="by">${by}</small>` : ""}${u ? "" : `<small> (tested for ${S.an === "ent" ? "E. coli" : "enterococcus"})</small>`}</span><i aria-hidden="true"></i></button>${S.note === k ? `<p class="ly-note" id="ly-note">${NOTE[k]}</p>` : ""}`; }).join("") : ""); }).join("");
    $("opensheet").textContent = "Choose what to show";
  }

  /* ---- the latest results ---- */
  function latest() {
    const from = idx(addMonths(END, -3)), rows = [["lm5", "Creek mouth", "San Mateo County", "county"], ["surf", "Creek mouth", "Surfrider", "surf"], ["lm7", "Pump station", "San Mateo County", "county"]]
      .flatMap(([k, p, w, g], o) => (D.ent[k] || []).filter(q => q.i >= from).map(q => ({ ...q, p, w, g, o }))).filter(r => S.who === "all" || r.g === S.who).sort((a, b) => b.i - a.i || b.o - a.o);
    $("rows").innerHTML = rows.map(r => `<tr><td>${fmt.short(day(r.i))}</td><td>${r.p}<small class="phone-only">${r.w}</small></td><td class="wide-cell">${r.w}</td><td class="num fig">${num(r.v)}</td><td class="num">${r.v > 104 ? "<strong>Failed</strong>" : "Passed"}</td></tr>`).join("") || '<tr><td colspan="5">No tests in the last three months.</td></tr>';
    document.querySelectorAll("#who-f .btn").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.who === S.who)));
  }

  /* ---- moving about ---- */
  const MIN = 10;
  function range(a, b, btn) { let n = Math.max(MIN, Math.min(N, b - a)); a = Math.max(0, Math.min(N - n, a)); S.a = a; S.b = a + n; S.btn = btn || null; if (S.cur < Math.floor(S.a) || S.cur >= S.b) S.cur = lastTest(); later(); }
  function lastTest() { let best = -1; pairs().forEach(k => pts(k.s, k.an).forEach(p => { if (p.i >= S.a && p.i < S.b && p.i > best) best = p.i; })); return best < 0 ? Math.min(N - 1, Math.ceil(S.b) - 1) : best; }
  let raf = 0; const later = () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; draw(); }); };
  const zoom = (k, c) => range(c - (c - S.a) * k, c + (S.b - c) * k);
  const setCur = i => { i = Math.max(Math.floor(S.a), Math.min(Math.ceil(S.b) - 1, i)); if (i === S.cur) return; S.cur = i; cursor(); $("slider").value = i; read(); };
  function setTime(t) { if (t === "3m") range(...THREE_MONTHS(), t); else if (t === "1y") range(...ONE_YEAR(), t); else if (t === "5y") range(idx(add(addMonths(END, -60), 1)), N, t); else if (t === "all") range(0, N, t); else { const y = +t; range(idx(y + "-01-01"), Math.min(N, idx(y + 1 + "-01-01")), t); } }
  function url() { try { history.replaceState(null, "", S.hl === "like" ? "?like=" + LIKE.date : location.pathname); } catch (e) { /* a file opened from disk */ } }
  function start(like) { S.hl = like ? "like" : ""; S.cur = -1; S.view = finding(); url(); places(); panel();
    if (like) range(...VIEWS.like.range()); else if (wide()) range(...ONE_YEAR(), "1y"); else range(...THREE_MONTHS(), "3m"); }
  /* a highlight colors some of the creek-mouth tests and turns the rest gray; choosing it again takes it off */
  function highlight(v) { S.hl = S.hl === v ? "" : v; if (S.hl) { S.an = "ent"; ["lm5", "surf", "rain"].concat(v === "rain" ? [] : ["ground"]).forEach(k => S.on.add(k)); }
    url(); panel(); if (v === "like" && S.hl) range(...VIEWS.like.range()); else if (S.hl && S.b - S.a < 360) range(...ONE_YEAR(), "1y"); else draw(); }
  function toggle(k) {
    const on = S.on.has(k); (k === "lm7" ? ["lm7", "lm6"] : [k]).forEach(c => on ? S.on.delete(c) : S.on.add(c));
    const creek = CREEK4.some(c => S.on.has(c)), isCreek = CREEK4.includes(k);
    if (isCreek || k === "lm7") { S.last = isCreek ? "creek" : "pump"; if (S.hl) { S.hl = ""; url(); } const m = creek ? "creek" : "ocean"; if (m !== S.map) { S.map = m; places(); } }
  }

  function wire() {
    const c = $("chart"), px = e => e.clientX - c.getBoundingClientRect().left, py = e => e.clientY - c.getBoundingClientRect().top, at = X => S.a + (X - G.L) / G.s;
    const near = X => { let best = null, d = wide() ? 7 : 9; G.dots.forEach(q => { const k = Math.abs(q.X - X); if (k < d) { d = k; best = q.i; } }); return best == null ? Math.floor(at(X)) : best; };
    const ptr = new Map(); let mode = null, x0 = 0, from = null, pinch = null;
    /* on a phone a sheet over the chart takes the touches, so a finger is still reported as lifted after the mark under it has been redrawn */
    c.insertAdjacentHTML("beforeend", '<div class="grab"></div>');
    c.addEventListener("pointerdown", e => { if (!G || (e.pointerType === "mouse" && e.button)) return; if (e.pointerType !== "mouse" && e.isPrimary) { ptr.clear(); mode = pinch = null; }
      ptr.set(e.pointerId, px(e)); x0 = px(e); from = { a: S.a, b: S.b };
      if (ptr.size === 2) { const v = [...ptr.values()]; mode = "pinch"; pinch = { d: Math.max(24, Math.abs(v[0] - v[1])), c: at((v[0] + v[1]) / 2), a: S.a, b: S.b }; return; }
      if (e.pointerType === "mouse") { mode = py(e) > G.bottom ? "pan" : "select"; c.setPointerCapture(e.pointerId); } else { mode = "line"; setCur(near(px(e))); } });
    c.addEventListener("pointermove", e => { if (!G) return; const X = px(e); if (!ptr.has(e.pointerId)) { if (e.pointerType === "mouse" && X >= G.L && X <= G.w - G.R) setCur(near(X)); return; } ptr.set(e.pointerId, X);
      if (mode === "pinch" && ptr.size === 2) { const v = [...ptr.values()], k = pinch.d / Math.max(24, Math.abs(v[0] - v[1])), n = (pinch.b - pinch.a) * k, m = (v[0] + v[1]) / 2, f = (m - G.L) / G.pw; range(pinch.c - f * n, pinch.c + (1 - f) * n); }
      else if (mode === "line") setCur(near(X)); else if (mode === "pan") range(from.a - (X - x0) / G.s, from.b - (X - x0) / G.s);
      else if (mode === "select") { const s = $("sel"), p = Math.max(G.L, Math.min(X, x0)), q = Math.min(G.w - G.R, Math.max(X, x0)); s.setAttribute("x", p); s.setAttribute("width", Math.max(0, q - p)); } });
    const up = e => { if (!ptr.delete(e.pointerId)) return; const X = px(e); if (mode === "select") { $("sel").setAttribute("width", 0); if (e.type === "pointerup" && Math.abs(X - x0) > 8) range(at(Math.min(X, x0)), at(Math.max(X, x0))); else setCur(near(X)); } mode = ptr.size ? "line" : null; };
    c.addEventListener("pointerup", up); c.addEventListener("pointercancel", up); window.addEventListener("pointerup", up); window.addEventListener("pointercancel", up);
    c.addEventListener("dblclick", e => zoom(2, at(px(e))));
    c.addEventListener("wheel", e => { if (!G) return; if (e.ctrlKey || e.metaKey) { e.preventDefault(); zoom(Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * .01), at(px(e))); } else if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { e.preventDefault(); range(S.a + e.deltaX / G.s, S.b + e.deltaX / G.s); } }, { passive: false });
    LM.trackpadPinch(c, () => !G || ptr.size > 0, (k, e) => zoom(k, at(px(e))));
    c.addEventListener("touchmove", e => { if (e.touches.length > 1) e.preventDefault(); }, { passive: false });
    c.addEventListener("keydown", e => { const step = e.shiftKey ? 7 : 1, K = { ArrowLeft: -step, ArrowRight: step, PageUp: 30, PageDown: -30 }[e.key];
      if (K) setCur(S.cur + K); else if (e.key === "Home") setCur(Math.floor(S.a)); else if (e.key === "End") setCur(Math.ceil(S.b) - 1); else if (e.key === "+" || e.key === "=") zoom(.6, S.cur + .5); else if (e.key === "-") zoom(1 / .6, S.cur + .5); else return; e.preventDefault(); });
    $("slider").addEventListener("input", e => setCur(+e.target.value));
    $("marks").addEventListener("click", e => { const b = e.target.closest("[data-hl]"); if (b) highlight(b.dataset.hl); });
    $("times").addEventListener("click", e => { const b = e.target.closest("[data-t]"); if (b) setTime(b.dataset.t); });
    $("year").addEventListener("change", e => { if (e.target.value) setTime(e.target.value); });
    $("maptabs").addEventListener("click", e => { const b = e.target.closest("[data-map]"); if (b) { S.map = b.dataset.map; places(); map(); } });
    $("who-f").addEventListener("click", e => { const b = e.target.closest("[data-who]"); if (b) { S.who = b.dataset.who; latest(); } });
    const keep = (sel, fn) => { fn(); const el = document.querySelector(sel); if (el) el.focus({ preventScroll: true }); };
    $("panel").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; const d = b.dataset, flip = d.k && SER[d.k] && !has(d.k); S.note = flip ? d.k : "";
      if (flip) keep(`[data-k=${d.k}]`, () => { S.an = "both"; S.on.add(d.k); panel(); draw(); });
      else if (d.an) keep(`[data-an=${d.an}]`, () => { S.an = d.an; panel(); draw(); }); else if (d.un) keep(`[data-un=${d.un}]`, () => { U.set(d.un); panel(); draw(); });
      else if (d.g) keep(`[data-g=${d.g}]`, () => { S.open.has(d.g) ? S.open.delete(d.g) : S.open.add(d.g); panel(); }); else if (d.k) keep(`[data-k=${d.k}]`, () => { toggle(d.k); panel(); draw(); }); });
    /* the phone's sheet: the chart stays in view above it */
    const sheet = on => { document.body.classList.toggle("sheet", on); $("opensheet").setAttribute("aria-expanded", String(on)); if (on) { sheet.y = scrollY; $("legend").scrollIntoView({ block: "start", behavior: "instant" }); $("done").focus({ preventScroll: true }); } else { scrollTo({ top: sheet.y || 0, behavior: "instant" }); $("opensheet").focus({ preventScroll: true }); } };
    $("opensheet").addEventListener("click", () => sheet(true)); $("done").addEventListener("click", () => sheet(false));
    document.addEventListener("keydown", e => { if (e.key === "Escape" && document.body.classList.contains("sheet")) sheet(false); });
    wideMQ.addEventListener("change", () => { document.body.classList.remove("sheet"); draw(); });
    let w = 0; new ResizeObserver(() => { const k = c.clientWidth; if (k && Math.abs(k - w) > 1) { w = k; later(); } }).observe(c);
  }

  (async () => {
    const [rec, cw, cond, fc, lr] = await Promise.all(["record", "county_weekly", "conditions", "forecast", "latest_results"].map(LM.tryGet));
    if (!rec) { $("chartcard").innerHTML = "<h2>The record could not be loaded</h2><p>Try again in a moment.</p>"; document.body.dataset.ready = "1"; return; }
    load(rec, cw, cond, fc, lr);
    $("year").insertAdjacentHTML("beforeend", Array.from({ length: +END.slice(0, 4) - 1999 }, (_, k) => `<option>${+END.slice(0, 4) - k}</option>`).join(""));
    const asked = new URLSearchParams(location.search).get("like");          // a link from the Forecast page: ?like=2026-12-19
    wire(); start(!!asked && setLike(asked)); latest(); document.body.dataset.ready = "1";
  })();
})();
