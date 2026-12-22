#!/usr/bin/env python3
"""Build the Method page, and optionally its PDF, from the paper's Markdown.

Source : site-src/paper/linda-mar-forecast-method.md  (read only; never edited here)
Page   : docs/method/index.html, plus docs/method/figures/*.png
PDF    : docs/paper/linda-mar-forecast-method-draft-2026-12-12.pdf

Usage
    python build_method.py           build the page      (needs pypandoc)
    python build_method.py --pdf     print the page to PDF (needs playwright
                                     with Chromium, and pypdf)
Both flags may be given together if one interpreter has all three packages.
The PDF is printed from the page as it stands on disk, so build the page first.

How the page is made
  * The Markdown is converted with pandoc from the `gfm` reader, so quotes and
    dashes stay as typed and images get no automatic captions.
  * Footnote references are swapped for placeholders before conversion and put
    back afterwards as numbered superscript links, numbered in order of first
    use. A note used more than once keeps its one number and gets one back link
    per use. The notes are listed under the paper's own "Notes" heading.
  * The two display equations (fenced `latex` blocks) are typeset as MathML.
    The script stops if the Markdown source of either equation changes, because
    the MathML is written out by hand below.
  * Each table is wrapped in a box that scrolls sideways when it is too wide.
  * Each figure becomes a link to the full-size image, with its alt text and the
    paper's own caption.
  * Each source named in a note, or by author and year in the text, links to its
    entry in the References (SOURCES, link_sources).
  * The header, navigation, disclaimers and head of the page are fixed text in
    this script (SHELL_TOP, SHELL_BOTTOM) and match the other pages.
"""
import argparse
import html
import re
import shutil
import struct
import sys
import threading
import functools
import http.server
import socketserver
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "site-src" / "paper" / "linda-mar-forecast-method.md"
FIG_SRC = SRC.parent / "figures"
PAGE_DIR = ROOT / "docs" / "method"
PAGE = PAGE_DIR / "index.html"
FIG_OUT = PAGE_DIR / "figures"
PDF_NAME = "linda-mar-forecast-method-draft-2026-12-12.pdf"
PDF = ROOT / "docs" / "paper" / PDF_NAME
PDF_HREF = "../paper/" + PDF_NAME

# The two equations exactly as they must read in the Markdown.
EQ1_SRC = r"z = 2.066 + 0.628 \ln(1 + R_3) - 1.239 \log_{10}(G)"
EQ2_SRC = r"P(\text{fail}) = \frac{1}{1 + e^{-z}}"

EQ1_ARIA = "z = 2.066 + 0.628 ln(1 + R₃) − 1.239 log₁₀(G)"
EQ2_ARIA = "P(fail) = 1 / (1 + e^(−z))"

# Brackets are stretchy="false" so they stay at text size beside the sub- and
# superscripts instead of growing to fit them.
EQ1_MML = (
    f'<math display="block" aria-label="{EQ1_ARIA}"><mrow>'
    '<mi>z</mi><mo>=</mo><mn>2.066</mn><mo>+</mo><mn>0.628</mn>'
    '<mspace width="0.2em"></mspace><mi>ln</mi><mspace width="0.12em"></mspace>'
    '<mrow><mo stretchy="false">(</mo><mn>1</mn><mo>+</mo>'
    '<msub><mi>R</mi><mn>3</mn></msub><mo stretchy="false">)</mo></mrow>'
    '<mo>&#x2212;</mo><mn>1.239</mn><mspace width="0.2em"></mspace>'
    '<msub><mi>log</mi><mn>10</mn></msub><mspace width="0.12em"></mspace>'
    '<mrow><mo stretchy="false">(</mo><mi>G</mi><mo stretchy="false">)</mo></mrow>'
    '</mrow></math>'
)
EQ2_MML = (
    f'<math display="block" aria-label="{EQ2_ARIA}"><mrow>'
    '<mi>P</mi><mo stretchy="false">(</mo><mtext>fail</mtext>'
    '<mo stretchy="false">)</mo><mo>=</mo>'
    '<mfrac><mn>1</mn><mrow><mn>1</mn><mo>+</mo>'
    '<msup><mi>e</mi><mrow><mo>&#x2212;</mo><mi>z</mi></mrow></msup></mrow></mfrac>'
    '</mrow></math>'
)

SHELL_TOP = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>An experimental daily forecast of bacteria risk at the San Pedro Creek mouth, Linda Mar · Draft paper</title>
<meta name="theme-color" content="#F2F5F7">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;1,400&amp;family=Space+Grotesk:wght@500;600;700&amp;display=swap">
<link rel="stylesheet" href="../assets/base.css">
<link rel="stylesheet" href="../assets/method.css">
</head>
<body>
<a class="skip" href="#main">Skip to the paper</a>
<header class="top">
  <div class="id"><span class="name"><a href="../">Linda Mar Water Quality</a></span><span class="sub">An experimental forecast for ocean water quality at the San Pedro Creek mouth in Pacifica</span></div>
  <nav class="nav" aria-label="Sections">
    <a href="../"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M3 15c3-3 6 3 9 0s6 3 9 0 M3 9c3-3 6 3 9 0s6 3 9 0"/></svg>Forecast</a>
    <a href="../data/"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M4 20V10 M10 20V4 M16 20v-7 M22 20H2"/></svg>Data</a>
    <a href="../about/"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M4 5h7a3 3 0 0 1 3 3v12a3 3 0 0 0-3-3H4z M20 5h-3a3 3 0 0 0-3 3v12a3 3 0 0 1 3-3h3z"/></svg>About</a>
  </nav>
</header>
<p class="back-about"><a href="../about/">About the forecast</a></p>

<main class="paper" id="main">
"""

SHELL_BOTTOM = """
</main>

<footer id="disclaimer" class="sitefoot">
  <div>This forecast is an estimate from past test results and weather. It is not a measurement, an official advisory or medical advice. Official beach postings come from <a class="ext" href="https://smchealth.org/division/divisions/environmental-health-services/permits-business-services/water-protection-and-land-use/beach-creek-monitoring-program/">San Mateo County Environmental Health<span class="out" aria-hidden="true">&nbsp;↗</span><span class="vh"> (opens another site)</span></a>.</div>
  <div>The method builds on two published studies of California beaches: <a class="ext" href="https://doi.org/10.1016/j.jenvman.2018.06.058">Searcy and others, 2018<span class="out" aria-hidden="true">&nbsp;↗</span><span class="vh"> (opens another site)</span></a>, and <a class="ext" href="https://doi.org/10.1021/acs.est.2c05972">Searcy and Boehm, 2023<span class="out" aria-hidden="true">&nbsp;↗</span><span class="vh"> (opens another site)</span></a>. Their authors had no part in this project. The <a href="../about/">About page</a> explains how this forecast works and where it falls short.</div>
  <div>This is an independent, experimental project for education and advocacy. It is not affiliated with or endorsed by San Mateo County, the City of Pacifica, any other public agency or the Linda Mar Water Quality Coalition, and naming a group here does not mean that group endorses it. The forecast never indicates that the water is safe. It comes with no guarantee of accuracy, and the decision to enter the water is your own. Test results are shown as published by their sources, with the dates the samples were taken.</div>
</footer>
<script src="../assets/method-page.js"></script>
</body>
</html>
"""


# Sources: the words a note or the text uses for a source, and how that source's
# entry in the References begins. Each note must open with one of these, so a
# new source has to be added here before the page will build.
SOURCES = [
    ("Arnold et al., 2017", "Arnold BF"),
    ("California Code of Regulations, title 17, § 7958", "California Code of Regulations"),
    ("Elahi et al., 2025", "Elahi A"),
    ("Hanley and McNeil, 1982", "Hanley JA"),
    ("Heal the Bay, 2020", "Heal the Bay. Daily beach"),
    ("Heal the Bay, Beach Report Card", "Heal the Bay. Beach Report Card"),
    ("Hersbach et al., 2020", "Hersbach H"),
    ("Linda Mar Water Quality Coalition, San Pedro Creek Watershed Study", "Linda Mar Water Quality Coalition. San Pedro"),
    ("Linda Mar Water Quality Coalition, PCR testing web page", "Linda Mar Water Quality Coalition. PCR"),
    ("Lowry et al., 2025", "Lowry SA"),
    ("NOAA Climate Prediction Center, 2026", "NOAA Climate Prediction Center"),
    ("NOAA Integrated Ecosystem Assessment, 2026", "NOAA Integrated Ecosystem Assessment"),
    ("NOAA National Ocean Service, 2026", "NOAA National Ocean Service"),
    ("Searcy and Boehm, 2023", "Searcy RT, Boehm AB"),
    ("Searcy et al., 2018", "Searcy RT, Taggart M"),
    ("State Water Resources Control Board, 2018", "State Water Resources Control Board"),
    ("Surfrider Foundation San Mateo County Chapter", "Surfrider Foundation San Mateo County Chapter"),
    ("Thoe et al., 2015", "Thoe W"),
    ("U.S. Environmental Protection Agency, 2012", "U.S. Environmental Protection Agency"),
    ("Zippenfenig, 2023", "Zippenfenig P"),
]


def link_sources(html_body, notes):
    """Link each named source to its entry in the References.

    Every entry in the References gets an id. Each note's opening words become a
    link to its entry, and so does an author-and-year mention in the text.
    """
    cut = html_body.index('<h2 id="references">')
    text, refs = html_body[:cut], html_body[cut:]
    ids = {}
    for words, start in SOURCES:
        rid = "ref-" + re.sub(r"[^a-z0-9]+", "-", words.lower()).strip("-")
        if refs.count("<p>" + start) != 1:
            sys.exit(f"References: expected one entry beginning '{start}'")
        refs = refs.replace("<p>" + start, f'<p id="{rid}">' + start)
        ids[words] = rid
    if len(re.findall(r"<p>", refs)):
        sys.exit("References: an entry has no source listed in SOURCES")
    longest_first = sorted(ids, key=len, reverse=True)

    def note(mm):
        for words in longest_first:
            if mm.group(2).startswith(words):
                return f'{mm.group(1)}<a href="#{ids[words]}">{words}</a>{mm.group(2)[len(words):]}'
        sys.exit("Notes: no source in SOURCES matches the note: " + mm.group(2)[:80])

    notes, n_notes = re.subn(r'(<li id="fn-\d+">)(.*?)(?=</li>)', note, notes, flags=re.S)

    # In the text: author-and-year mentions only, and never inside a link or heading.
    dated = [w for w in longest_first if re.search(r", (19|20)\d\d$", w)]
    out, inside, n_text = [], 0, 0
    for part in re.split(r"(<[^>]+>)", text):
        if part.startswith("<"):
            if re.match(r"<(a|h[1-6])\b", part):
                inside += 1
            elif re.match(r"</(a|h[1-6])>", part):
                inside -= 1
        elif not inside:
            for words in dated:
                if words in part:
                    n_text += part.count(words)
                    part = part.replace(words, f'<a href="#{ids[words]}">{words}</a>')
        out.append(part)
    return "".join(out) + refs, notes, n_notes, n_text


def md_to_html(pypandoc, text):
    return pypandoc.convert_text(text, "html5", format="gfm",
                                 extra_args=["--wrap=none"]).strip()


def inline_html(pypandoc, text):
    """Convert one line of Markdown to inline HTML (no wrapping paragraph)."""
    out = md_to_html(pypandoc, text)
    m = re.fullmatch(r"<p>(.*)</p>", out, re.S)
    assert m, out
    return m.group(1)


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def build_page():
    import pypandoc

    text = SRC.read_text(encoding="utf-8")

    # 1. Split the title lines from the body.
    m = re.match(
        r"# (?P<h1>[^\n]+)\n\n(?P<by>[^\n]+)\n\n(?P<code>Code and data:[^\n]+)\n\n", text)
    assert m, "title, byline and code-and-data lines not where expected"
    h1_md, by_md, code_md = m.group("h1"), m.group("by"), m.group("code")
    rest = text[m.end():]

    # 2. Split off the footnote definitions (they follow the Notes intro).
    body_md, sep, defs_md = rest.partition("\n## Notes\n")
    assert sep, "no Notes heading"
    notes_intro, _, defs_block = defs_md.strip().partition("\n\n[^")
    defs_block = "[^" + defs_block
    defs = {}
    for line in defs_block.split("\n"):
        if not line.strip():
            continue
        dm = re.fullmatch(r"\[\^([^\]]+)\]: (.+)", line)
        assert dm, f"unexpected line in notes: {line[:60]}"
        defs[dm.group(1)] = dm.group(2)

    # 3. Number references in order of first use; leave a placeholder for each.
    order, uses = [], {}

    def stash(mm):
        key = mm.group(1)
        assert key in defs, f"note {key} has no definition"
        if key not in order:
            order.append(key)
        n = order.index(key) + 1
        uses[key] = uses.get(key, 0) + 1
        return f"QQFN{n}QQ{uses[key]}QQ"

    body_md = re.sub(r"\[\^([^\]]+)\]", stash, body_md)
    assert set(order) == set(defs), "a note is defined but never used, or the reverse"

    # 4. Equations: check the source, then mark them for MathML.
    eqs = re.findall(r"```latex\n(.*?)\n```", body_md, re.S)
    assert eqs == [EQ1_SRC, EQ2_SRC], f"equation source changed: {eqs}"
    body_md = re.sub(r"```latex\n.*?\n```", lambda mm: "QQEQ%dQQ" % (
        1 if mm.group(0)[9:-4] == EQ1_SRC else 2), body_md, flags=re.S)

    # 5. Images: placeholder paragraphs carrying alt text and file name.
    figs = re.findall(r"^!\[([^\]]*)\]\((figures/[^)]+)\)$", body_md, re.M)
    fig_no = iter(range(len(figs)))
    body_md = re.sub(r"^!\[([^\]]*)\]\((figures/[^)]+)\)$",
                     lambda mm: f"QQFIG{next(fig_no)}QQ", body_md, flags=re.M)

    html_body = md_to_html(pypandoc, body_md)

    # Equations.
    html_body = html_body.replace("<p>QQEQ1QQ</p>", f'<div class="eq">{EQ1_MML}</div>')
    html_body = html_body.replace("<p>QQEQ2QQ</p>", f'<div class="eq">{EQ2_MML}</div>')
    assert "QQEQ" not in html_body

    # Figures: link to the full-size image, alt text kept, then the caption.
    FIG_OUT.mkdir(parents=True, exist_ok=True)
    for i, (alt, rel) in enumerate(figs):
        name = Path(rel).name
        shutil.copyfile(FIG_SRC / name, FIG_OUT / name)
        w, h = png_size(FIG_SRC / name)
        # The caption may hold inline markup, so match up to the closing </em></p>.
        pat = re.compile(rf"<p>QQFIG{i}QQ</p>\s*<p><em>(Figure .*?)</em></p>", re.S)
        mm = pat.search(html_body)
        assert mm, f"figure {name} has no caption after it"
        fig = (f'<figure class="fig"><a class="figlink" href="figures/{name}">'
               f'<img src="figures/{name}" alt="{html.escape(alt, quote=True)}" '
               f'width="{w}" height="{h}" loading="lazy"></a>'
               f'<figcaption>{mm.group(1)}</figcaption></figure>')
        html_body = html_body[:mm.start()] + fig + html_body[mm.end():]
    assert "QQFIG" not in html_body

    # Tables: a scrolling box each, kept with the caption that follows.
    tcount = [0]

    def wrap_table(mm):
        tcount[0] += 1
        table, cap = mm.group(1), mm.group(2)
        if cap:
            cid = "tcap-%d" % tcount[0]
            label = f'aria-labelledby="{cid}"'
            capp = f'<p class="tcap" id="{cid}"><em>{cap}</em></p>'
        else:
            label = 'aria-label="Table"'
            capp = ""
        return (f'<div class="tbl"><div class="tablebox" tabindex="0" role="region" {label}>'
                f'{table}</div>{capp}</div>')

    html_body = re.sub(r"(<table>.*?</table>)(?:\s*<p><em>((?:Table) .*?)</em></p>)?",
                       wrap_table, html_body, flags=re.S)
    assert tcount[0] == 15, tcount[0]

    # The callout before the Abstract keeps its own class.
    html_body = html_body.replace("<blockquote>", '<blockquote class="callout">', 1)

    # Footnote references: numbered superscript links.
    def ref(mm):
        n, k = mm.group(1), mm.group(2)
        return (f'<sup class="fn"><a class="fnref" id="fnref-{n}-{k}" href="#fn-{n}" '
                f'aria-label="Note {n}">{n}</a></sup>')

    html_body = re.sub(r"QQFN(\d+)QQ(\d+)QQ", ref, html_body)

    # Contents: h2 headings only.
    h2s = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', html_body, re.S)
    toc = ('<nav class="toc" aria-label="Contents"><p class="kicker">Contents</p><ol>'
           + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in h2s)
           + "</ol></nav>")

    # The Notes heading and its intro sentence, then the notes.
    intro_html = md_to_html(pypandoc, "## Notes\n\n" + notes_intro.strip())
    nid = re.search(r'<h2 id="([^"]+)"', intro_html).group(1)
    toc = toc.replace("</ol>", f'<li><a href="#{nid}">Notes</a></li></ol>')
    items = []
    for n, key in enumerate(order, 1):
        backs = " ".join(
            f'<a class="back" href="#fnref-{n}-{k}" aria-label="Back to where note {n} is used'
            + (f' (use {k} of {uses[key]})' if uses[key] > 1 else "") + '">↩</a>'
            for k in range(1, uses[key] + 1))
        items.append(f'<li id="fn-{n}">{inline_html(pypandoc, defs[key])} {backs}</li>')
    notes = intro_html + '\n<ol class="notes">\n' + "\n".join(items) + "\n</ol>"

    # Sources named in the notes and the text link to the References.
    html_body, notes, n_notes, n_text = link_sources(html_body, notes)

    # Header lines.
    h1 = md_to_html(pypandoc, "# " + h1_md)
    byline = f'<p class="byline">{inline_html(pypandoc, by_md)}</p>'
    codeline = f'<p class="byline codedata">{inline_html(pypandoc, code_md)}</p>'
    dl = f'<a class="lnk dl" href="{PDF_HREF}">Download the paper (PDF)</a>'

    page = (SHELL_TOP
            + f'    <header class="papertop">\n{h1}\n{byline}\n{codeline}\n{dl}\n    </header>\n{toc}\n'
            + f'<article class="body">\n\n{html_body}\n{notes}\n\n</article>\n'
            + f'    <div class="dlend">{dl}</div>'
            + SHELL_BOTTOM)
    PAGE.write_text(page, encoding="utf-8")
    print(f"wrote {PAGE} ({len(page)} bytes), {len(order)} notes, {sum(uses.values())} uses, "
          f"{len(figs)} figures, {tcount[0]} tables, "
          f"{n_notes} notes and {n_text} mentions linked to the References")

    # The About page links to the paper by its title and draft line, typed by hand.
    about = (ROOT / "docs" / "about" / "index.html").read_text(encoding="utf-8")
    draft_line = " · ".join(re.sub(r"<[^>]+>", "", by_md).split(" · ")[:2])
    for what, words in (("title", h1_md), ("draft line", draft_line)):
        if words not in about:
            print(f"NOTE: the paper's {what} is not on the About page; update it there: {words}", file=sys.stderr)
    # The disclaimer must read the same on every page.
    foot = re.search(r"<footer.*?</footer>", SHELL_BOTTOM, re.S).group(0)
    for name in ("index.html", "data/index.html", "about/index.html"):
        there = (ROOT / "docs" / name).read_text(encoding="utf-8").replace('href="about/"', 'href="../about/"')
        here = foot
        if name.startswith("about"):    # the About page does not point readers to itself
            here = re.sub(r' The <a href="\.\./about/">About page</a>[^<]*', "", foot)
        if here not in there:
            print(f"NOTE: the disclaimer in docs/{name} differs from the one on the paper's page", file=sys.stderr)


def print_pdf():
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader, PdfWriter

    docs = ROOT / "docs"

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(Quiet, directory=str(docs))
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as srv:
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        tmp = PDF.with_suffix(".tmp.pdf")
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                pg = browser.new_page()
                errs = []
                pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                pg.goto(f"http://127.0.0.1:{port}/method/", wait_until="load")
                # Lazy images further down would not load in a print; force them.
                pg.evaluate("""()=>Promise.all([...document.images].map(i=>{
                    i.loading="eager"; return i.decode();}))""")
                # the fonts the page uses now; a font the page does not name always "checks" true, so name the right ones
                pg.evaluate("""()=>Promise.all([document.fonts.load("700 20px 'Space Grotesk'"),
                    document.fonts.load("400 16px Inter"),
                    document.fonts.load("600 16px Inter")])""")
                ok = pg.evaluate("""()=>[document.fonts.check("700 20px 'Space Grotesk'"),
                                         document.fonts.check("400 16px Inter")]""")
                if not all(ok):
                    sys.exit("web fonts did not load; not writing a PDF")
                pg.emulate_media(media="print")
                pg.pdf(path=str(tmp), prefer_css_page_size=True, print_background=True)
                browser.close()
                if errs:
                    print("console errors:", errs)
        finally:
            srv.shutdown()
    # Set title and author; leave creator and producer empty.
    w = PdfWriter(clone_from=PdfReader(str(tmp)))
    w.add_metadata({
        "/Title": "An experimental daily forecast of bacteria risk at the San Pedro Creek mouth, Linda Mar",
        "/Author": "J. Robert Wiese",
        "/Creator": "", "/Producer": "", "/Subject": "",
    })
    with open(PDF, "wb") as f:
        w.write(f)
    tmp.unlink()
    r = PdfReader(str(PDF))
    print(f"wrote {PDF}: {len(r.pages)} pages, {PDF.stat().st_size} bytes")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pdf", action="store_true", help="print the page to PDF")
    ap.add_argument("--no-page", action="store_true",
                    help="skip rebuilding the page (use with --pdf)")
    a = ap.parse_args()
    try:
        import pypandoc  # noqa: F401
        have_pandoc = True
    except ImportError:
        have_pandoc = False
    if a.no_page:
        pass
    elif have_pandoc:
        build_page()
    elif a.pdf:
        print("pypandoc not available; using the page already on disk")
    else:
        sys.exit("pypandoc is required to build the page")
    if a.pdf:
        print_pdf()
