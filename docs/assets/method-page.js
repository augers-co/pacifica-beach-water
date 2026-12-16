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
