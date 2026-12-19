/* The Method page: on a full screen, mark the section being read in the contents list. */
(function () {
  "use strict";
  const toc = document.querySelector(".toc"), links = [...toc.querySelectorAll("a")];
  const parts = links.map(a => document.getElementById(decodeURIComponent(a.hash.slice(1)))), wide = matchMedia("(min-width:960px)");
  let last = null, raf = 0;
  function mark() {
    raf = 0; if (!wide.matches) { links.forEach(a => a.removeAttribute("aria-current")); last = null; return; }
    let k = -1; parts.forEach((p, i) => { if (p && p.getBoundingClientRect().top < 120) k = i; });
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) k = links.length - 1;
    const cur = links[Math.max(0, k)]; if (cur === last) return; last = cur;
    links.forEach(a => a === cur ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"));
    const a = cur.getBoundingClientRect(), b = toc.getBoundingClientRect();   // keep it in view when the list itself scrolls
    if (a.top < b.top) toc.scrollTop += a.top - b.top; else if (a.bottom > b.bottom) toc.scrollTop += a.bottom - b.bottom;
  }
  const later = () => { if (!raf) raf = requestAnimationFrame(mark); };
  addEventListener("scroll", later, { passive: true }); addEventListener("resize", later); mark();
})();

/* Notes and sources: a card beside a note number, with the note and its full reference,
   and beside a source named in the text or the notes, with its reference.
   Without this script each still links to its place at the end of the paper. */
(function () {
  "use strict";
  const body = document.querySelector(".body"); if (!body) return;
  const hover = matchMedia("(hover:hover) and (pointer:fine)");
  const SEL = 'a.fnref, a[href^="#ref-"]';
  let card = null, owner = null, pinned = false, timer = 0;

  function build(a) {
    const target = document.getElementById(a.hash.slice(1)); if (!target) return null;
    const isNote = a.classList.contains("fnref"), name = isNote ? "Note " + a.textContent.trim() : "Source";
    const c = document.createElement("span");
    c.className = "notecard"; c.id = "notecard"; c.tabIndex = -1;
    c.setAttribute("role", "group"); c.setAttribute("aria-label", name);
    const head = document.createElement("span"); head.className = "nc-head";
    const title = document.createElement("span"); title.textContent = name;
    const x = document.createElement("button"); x.type = "button"; x.className = "nc-close";
    x.setAttribute("aria-label", "Close"); x.textContent = "\u00d7"; x.addEventListener("click", () => close(true));
    head.append(title, x); c.append(head);
    const addRef = ref => { const r = document.createElement("span"); r.className = "nc-ref"; r.innerHTML = ref.innerHTML; c.append(r); };
    if (isNote) {
      const note = document.createElement("span"); note.className = "nc-note"; note.innerHTML = target.innerHTML;
      note.querySelectorAll("a.back").forEach(b => b.remove());
      c.append(note);
      const src = note.querySelector('a[href^="#ref-"]');
      if (src) {
        const ref = document.getElementById(src.hash.slice(1)); if (ref) addRef(ref);
        src.replaceWith(document.createTextNode(src.textContent));
      }
    } else addRef(target);
    const more = document.createElement("a"); more.className = "nc-more"; more.href = a.hash;
    more.textContent = isNote ? "Show in the list of notes" : "Show in the references";
    more.addEventListener("click", () => close(false)); c.append(more);
    return c;
  }
  function place(a) {
    const b = body.getBoundingClientRect(), r = a.getBoundingClientRect();
    const w = Math.min(380, b.width); card.style.width = w + "px";
    card.style.left = Math.max(0, Math.min(r.left - b.left - 24, b.width - w)) + "px";
    card.style.top = (r.bottom - b.top + 8) + "px";
    const h = card.offsetHeight;                        // open upwards when there is no room below (72: the phone's tab bar)
    if (r.bottom + 8 + h > innerHeight - 72 && r.top - 8 - h > 0) card.style.top = (r.top - b.top - 8 - h) + "px";
  }
  function open(a, pin) {
    clearTimeout(timer);
    if (owner === a) { pinned = pinned || pin; if (pin) card.focus({ preventScroll: true }); return; }
    close(false);
    card = build(a); if (!card) return;
    owner = a; pinned = pin; body.append(card); place(a);
    a.setAttribute("aria-expanded", "true"); a.setAttribute("aria-controls", "notecard");
    card.addEventListener("mouseenter", () => clearTimeout(timer));
    card.addEventListener("mouseleave", leave);
    if (pin) card.focus({ preventScroll: true });
  }
  function close(refocus) {
    clearTimeout(timer); if (!card) return;
    const had = card.contains(document.activeElement);
    card.remove(); owner.removeAttribute("aria-expanded"); owner.removeAttribute("aria-controls");
    if (refocus || had) owner.focus({ preventScroll: true });
    card = owner = null; pinned = false;
  }
  function leave() { if (!pinned) { clearTimeout(timer); timer = setTimeout(() => close(false), 250); } }

  body.addEventListener("click", e => {
    if (e.target.closest(".notecard")) return;          // a link inside the card is an ordinary link
    const a = e.target.closest(SEL);
    if (a && !(card && card.contains(a))) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault(); if (owner === a && pinned) close(true); else open(a, true); return;
    }
    if (card && !card.contains(e.target)) close(false);
  });
  body.addEventListener("mouseover", e => {
    const a = e.target.closest(SEL); if (!a || !hover.matches || (card && card.contains(a))) return;
    clearTimeout(timer); if (owner !== a) timer = setTimeout(() => open(a, false), 150);
  });
  body.addEventListener("mouseout", e => { if (e.target.closest(SEL)) leave(); });
  document.addEventListener("click", e => { if (card && !body.contains(e.target)) close(false); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && card) close(true); });
  addEventListener("resize", () => close(false));
})();
