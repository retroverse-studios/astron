"""The beginner's book: how to look people up in the sky, and what each sign is supposed to mean.

    python3 book/make.py [--keep]      writes landing/public/astron-book.pdf (112 pages of A5) and landing/public/book.webp

The words are in signs.txt and pages.py and the drawings in figures.py. Every place and date comes from sky.json, which
sky.mjs gets from the app's own engine. It needs Pillow, fonttools with brotli, pypdf, Chrome (set CHROME to its path if it
is elsewhere), pdftotext, pdftoppm, the Mac's Apple Symbols lettering for the signs, and `pnpm install` for the rest.
It fails if a page does not fit, if any of a sign's words are missing, or if a page is not where the text says it is.
"""
import base64, html, os, re, subprocess, sys, tempfile

from PIL import Image
from pypdf import PdfReader, PdfWriter

import pages
from figures import COLOUR, FACT, GLYPH, NIGHT, NIGHT2, SIGNS, cover, plate

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "landing", "public", "astron-book.pdf")
FONTS = os.path.join(ROOT, "landing", "node_modules", "@fontsource")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
PAGES = 112
FIELDS = ["means", "light", "truth", "shadow", "asked", "apart", "do", "company", "moon", "mercury", "venus", "mars", "rising", "slow", "fact"]
PLACES = [("moon", "Your Moon is here"), ("mercury", "Mercury is here"), ("venus", "Venus is here"), ("mars", "Mars is here"), ("rising", "It was coming up"), ("slow", "Jupiter, or anything slower")]


def signs():
    out = {}
    for block in re.split(r"^# ", open(os.path.join(HERE, "signs.txt"), encoding="utf8").read(), flags=re.M)[1:]:
        s, *lines = block.strip().split("\n")
        out[s] = d = dict(line.split(": ", 1) for line in lines)
        assert list(d) == FIELDS, s
    assert list(out) == SIGNS
    return out


WORDS = signs()


def curl(t):
    """Straight quotes in the files, printers' quotes on the page. Tags are left alone."""
    parts = re.split(r"(<[^>]+>)", t)
    for k in range(0, len(parts), 2):
        shut = k and parts[k - 1].startswith("</")      # a quote straight after </i> ends what was said
        p = re.sub(r'([\s(])"' if shut else r'(^|[\s(])"', r"\1“", parts[k]).replace('"', "”").replace("'", "’")
        # a short sum stays on one line
        parts[k] = re.sub(r"(?<![\d,.])\d[\d,]*(?: [+×÷=−] \d[\d,]*){1,5}(?! [+×÷=−])", lambda m: m[0].replace(" ", "\u00a0"), p)
    return re.sub(r"(\d) ([+×−]) (\d+) = <b>(?=\d)", "\\1\u00a0\\2\u00a0\\3\u00a0=\u00a0<b>", "".join(parts))


def sign_pages(s, d):
    q, a = d["asked"].split(" | ")
    title, fact = d["fact"].split(" | ")
    i = SIGNS.index(s)
    return [
        (f"p{s}", f"plate s{i}", plate(s)),
        (f"n{s}", f"sign s{i}", f"""<h2><small class="g">{GLYPH[s]}</small> {d['means']}</h2><p class="company">{s}. {d['company']}</p>
<h3>Light</h3><p>{d['light']}</p><h3>Truth</h3><p>{d['truth']}</p><h3>Shadow</h3><p>{d['shadow']}</p>
<div class="asked"><p><b>{q}</b></p><p>{a}</p></div>"""),
        (f"w{s}", f"sign where s{i}", f"""<h2>If something else is in {s}</h2><dl>{"".join(f"<dt>{label}</dt><dd>{d[k]}</dd>" for k, label in PLACES)}</dl>
<h3>Easily mixed up</h3><p>{d['apart']}</p><h3>If you want something to do</h3><p>{d['do']}</p>"""),
        (f"f{s}", f"sign fact s{i}", f"<h2>{title}</h2>{fact.replace('{fig}', FACT[s]())}"),
    ]


def book():
    out = pages.before({s: d["means"] for s, d in WORDS.items()})
    for s, d in WORDS.items():
        out += sign_pages(s, d)
    out += pages.after()
    at = {i: k + 1 for k, (i, _, _) in enumerate(out)}
    assert len(at) == len(out) and all(at[f"p{s}"] % 2 == 0 for s in SIGNS) and at["georgechart"] % 2 == 0 and at["moontable"] == at["pencil"] + 1      # a plate faces its words
    said = " ".join(re.sub("<[^>]+>", "", v) for d in WORDS.values() for v in d.values()).lower()
    for i, _, t in out:                         # whatever is read aloud in the tale is really in the book
        if i in ("tale2", "tale3", "did", "works"):
            for q in re.findall(r"<i>(.*?)</i>", t):
                assert q == "Nature" or q.lower() in said, q
    contents = '<ul class="contents">' + "".join(f'<li><a href="#{i}"><span>{t}</span><i></i><b>{at[i]}</b></a></li>' for i, t in pages.CONTENTS) + "</ul>"
    body = "".join(f'<section class="{c}" id="{i}">{curl(t.replace("@CONTENTS@", contents))}</section>\n' for i, c, t in out)
    body = re.sub(r"@(\w+)@", lambda m: f'<a href="#{m[1]}">{at[m[1]]}</a>', body)
    return out, at, body


def b64(path_or_bytes, kind):
    b = path_or_bytes if isinstance(path_or_bytes, bytes) else open(path_or_bytes, "rb").read()
    return f"data:{kind};base64," + base64.b64encode(b).decode()


CSS = """
@page { size: 148mm 210mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; }
body { font: 9.9pt/14.2pt 'PS', serif; color: #1f1b2b; --ink: #3a2f86; --pale: #efedf9; }
section { width: 148mm; height: 210mm; padding: 16mm 16mm 19mm; break-after: page; position: relative; overflow: hidden; }
section:last-child { break-after: auto; }
section::after { content: attr(data-n); position: absolute; bottom: 9mm; left: 0; right: 0; text-align: center; font: 8.4pt 'PM'; color: #8b8599; }
h1, h2, h3, th, .part, .company, dt, .fig text, .sky .big { font-family: 'PM', monospace; font-weight: 500; }
.g { font-family: 'Apple Symbols', sans-serif !important; font-weight: 400; font-style: normal; } span.g { font-size: 1.25em; line-height: 0; }
h2 { font-size: 17pt; line-height: 22pt; color: var(--ink); margin-bottom: 2.6mm; letter-spacing: -.2mm; }
h3 { font-size: 10.4pt; line-height: 14pt; color: var(--ink); margin: 3.1mm 0 .7mm; } h3 small { font: italic 9.2pt 'PS'; color: #6f6980; }
p { margin-bottom: 2.1mm; } a { color: inherit; text-decoration: none; } p a { text-decoration: underline; text-decoration-color: #b3abd8; text-underline-offset: 2px; }
b { font-weight: 600; } .part { color: #6f6980; font-size: 9.6pt; margin: -1.6mm 0 3mm; }
ul, ol { margin: 0 0 2.1mm 5.5mm; } li { margin-bottom: 1mm; } ul { list-style: none; } ul li { position: relative; } section:not(.glance) ul:not([class]) > li::before { content: '\\2726'; font-family: 'Apple Symbols'; font-size: 8pt; position: absolute; left: -5mm; color: var(--ink); }
ul.tight { margin-left: 0; } ul.tight li { padding-left: 13mm; text-indent: -13mm; } ul.tight.five li { padding-left: 21mm; text-indent: 0; } ul.tight.five li b { position: absolute; left: 0; } ul.steps { margin-left: 0; } ul.steps li { margin-bottom: 1.8mm; } ol.big li { margin-bottom: 1.6mm; }
table { border-collapse: collapse; } td, th { text-align: left; vertical-align: top; }
.plain, .sum { width: 100%; margin: 1.4mm 0 3mm; font-size: 9pt; line-height: 12.4pt; } .plain td, .plain th, .sum td, .sum th { border-bottom: .2mm solid #ddd9ea; padding: .85mm 2.5mm .85mm 0; }
.plain th, .sum th { color: var(--ink); white-space: nowrap; font-size: 8.6pt; } .sum td { text-align: right; } .sum .all td, .sum .all th { background: var(--pale); border: 0; padding-left: 1.5mm; }
.plain.start { white-space: nowrap; } .plain.start td, .plain.start th { padding-top: .75mm; padding-bottom: .75mm; } .plain.ten td:first-child { font-size: 11pt; width: 8mm; } .bar { display: inline-block; height: 2.2mm; background: var(--ink); margin-right: 1.5mm; }
.grid { width: 100%; margin: 2mm 0 3mm; } .grid td, .grid th { border: .2mm solid #cfc9e4; text-align: center; vertical-align: middle; padding: 1.4mm; font-size: 9pt; line-height: 11.5pt; } .grid th { color: var(--ink); background: var(--pale); } .grid .g { font-size: 17pt; line-height: 14pt; color: var(--ink); }
.years, .hours, .twelve-by { width: 100%; margin: .8mm 0 2.4mm; table-layout: fixed; font-size: 9pt; line-height: 11.4pt; } .years td, .years th, .hours td, .hours th, .twelve-by td, .twelve-by th { text-align: center; border: .2mm solid #ddd9ea; padding: .75mm 0; } .years th, .hours th, .twelve-by th { background: var(--pale); color: var(--ink); font-size: 8pt; }
.hours { font-size: 7pt; line-height: 7.9pt; margin-bottom: 1mm; } .hours td, .hours th { padding: 0; border-width: .15mm; } .hours tr:nth-child(odd) td { background: #f6f4fc; } #risingtable { padding: 11mm 13mm 16mm; } #risingtable h2 { margin-bottom: 1.4mm; } .hours th { font-size: 6.4pt; letter-spacing: -.1mm; } .hours .g { font-size: 8.8pt; } #risingtable h3 { margin: 1.4mm 0 .5mm; line-height: 12pt; } #risingtable p { font-size: 9pt; line-height: 12pt; margin-bottom: 1mm; }
.twelve-by td { font: 500 9.4pt/13pt 'PM'; padding: .7mm 0; } .easy { background: #d9ecdf; color: #17573a; } .sparky { background: #f6dcd6; color: #8c2419; } .odd { background: #f1eff6; color: #5d5672; } .plain.key td { padding-left: 2mm; } .plain.key td:first-child { width: 20mm; text-align: center; font-family: 'PM'; }
.left { margin-left: 0; columns: 2; } .left li { break-inside: avoid; } .left li b { display: inline-block; width: 21mm; font: 500 9pt 'PM'; color: var(--ink); }
.stays { margin: 0 0 1.4mm; columns: 3; column-gap: 3mm; font-size: 7.5pt; line-height: 10pt; } .stays li { margin: 0; break-inside: avoid; white-space: nowrap; } .stays li b { color: var(--ink); display: inline-block; width: 4.2mm; font-size: 8pt; } #slow h3 { margin-top: 2mm; } #jupitertable .stays { font-size: 8pt; line-height: 11.1pt; }
.keys { margin: 1mm 0 2.4mm; columns: 5; column-gap: 2mm; font-size: 8.8pt; line-height: 13pt; } .keys li { margin: 0; } .keys b { color: var(--ink); font-size: 11pt; }
.rings { display: grid; grid-template-columns: repeat(4, 1fr); gap: 2mm; text-align: center; margin: 2mm 0 1mm; } .rings.three { grid-template-columns: repeat(3, 1fr); margin-top: 0; } .rings b, .rings small { display: block; } .rings b { font: 500 8.6pt/12pt 'PM'; color: var(--ink); } .rings small { font: italic 8.6pt/11pt 'PS'; color: #6f6980; } .tiny { display: block; margin: 0 auto 1mm; } .tiny .l { stroke: var(--ink); stroke-width: .5; } .tiny circle { fill: var(--ink); }
.cover, .plate, .twelve, .back { background: %(night)s; color: #dfe6ff; padding: 0; } .sky { width: 148mm; height: 210mm; display: block; position: absolute; inset: 0; } .sky .n { font-family: 'PS'; font-style: italic; paint-order: stroke; stroke: #120f38; stroke-width: .7; stroke-linejoin: round; } .cover::after, .plate::after, .twelve::after, .back::after, .mine::after { content: none; }
.cover h1 { position: absolute; top: 20mm; left: 0; right: 0; text-align: center; font-size: 43pt; line-height: 50pt; letter-spacing: 5mm; text-indent: 5mm; color: #fff; z-index: 1; } .cover .sub, .cover .by { position: absolute; left: 0; right: 0; text-align: center; z-index: 1; } .cover .sub { top: 40mm; font: italic 16pt/22pt 'PS'; color: #ffd970; } .cover .by { bottom: 15mm; font: 11pt 'PM'; color: #ffd970; }
.twelve { display: flex; align-items: center; padding: 0 22mm; background: linear-gradient(%(night)s, %(night2)s); } .twelve h2 { color: #fff; font-size: 27pt; line-height: 34pt; } .twelve .part { color: #ffd970; margin-top: 0; }
.mine { display: flex; align-items: center; text-align: center; } .mine > div { width: 100%; } .line { border-bottom: .3mm solid #a9a2cc; height: 14mm; margin: 0 8mm 14mm; } .box { border: .5mm solid var(--ink); width: 40mm; height: 40mm; margin: 3mm auto 14mm; border-radius: 50%; }
.contents { margin: 0; } .contents li { margin: 0 0 3.4mm; } .contents li a { display: flex; align-items: baseline; gap: 2mm; } .contents li i { flex: 1; border-bottom: .3mm dotted #b3abc9; } .contents li b { color: var(--ink); font: 500 9.6pt 'PM'; }
.glance ul { margin: 0 0 4mm; } .glance li { border-bottom: .2mm solid #ddd9ea; padding: 1.55mm 0; margin: 0; } .glance li b { font-size: 15pt; color: var(--ink); display: inline-block; width: 11mm; vertical-align: -.6mm; line-height: 0; } .glance li em { color: var(--ink); margin-left: 2mm; } .glance li span:not(.g) { position: absolute; right: 0; color: #8b8599; font-size: 8.6pt; }
.blank { width: 100%; margin: 4mm 0 0; } .blank td, .blank th { border: .2mm solid #bdb5d8; height: 9mm; vertical-align: middle; padding-left: 2mm; font-size: 8.8pt; } .blank th { width: 22mm; color: var(--ink); background: var(--pale); }
.people { width: 100%; margin-bottom: 3mm; } .people td, .people th { border: .2mm solid #bdb5d8; } .people td { height: 9mm; } .people th { color: var(--ink); font-size: 8.4pt; padding: 1mm 1.5mm; width: 18mm; } .people th:first-child { width: auto; } .people th:nth-child(2) { width: 26mm; }
.sign { font-size: 11pt; line-height: 15.7pt; } .where h2 { font-size: 15.6pt; } .sign h2 { line-height: 24pt; } .sign h2 small { font-size: 32pt; margin-right: 1mm; vertical-align: -1mm; } .company { color: #6f6980; font-size: 8.8pt; margin: -1mm 0 0; } .sign h3 { margin-top: 3.4mm; } .asked { background: var(--pale); padding: 3mm 4mm 1mm; margin-top: 4mm; border-left: 1mm solid var(--ink); }
dl { margin-bottom: 2.6mm; } dt { color: var(--ink); font-size: 9.8pt; margin-top: 2.4mm; } .words dt { margin-top: 1mm; font-size: 9pt; line-height: 12pt; } .words dd { line-height: 12.6pt; }
.fig { display: block; max-width: 100%; margin: 3mm auto 4mm; } .fig text { text-anchor: middle; fill: #1f1b2b; } .fig rect, .fig circle, .fig ellipse, .fig polygon { fill: var(--ink); } .fig rect:not(.on):not(.o) { opacity: .38; } .fig .o { fill: none; stroke: var(--ink); stroke-width: .38; } .fig .on { fill: var(--ink); } .fig .l { fill: none; stroke: var(--ink); stroke-width: .45; stroke-linejoin: round; stroke-linecap: round; } .fig .thin { stroke-width: .24; } .fig .dash { stroke-width: .3; stroke-dasharray: 1 1; } .fig .b { fill: var(--ink); } .fig .w { fill: #fff; } .fig .o.w { fill: none; stroke: #fff; } .fig path.w { fill: #fff; } .fig circle[fill=none] { fill: none; } 
.chart { margin: 1mm auto 2mm; } .flowers svg { display: block; width: 82mm; height: auto; margin: 1mm auto 2mm; } .two-up { font-size: 8.8pt; } .small { font-size: 8.8pt; line-height: 12pt; color: #6f6980; } .tale { font-size: 10.6pt; line-height: 15.4pt; } .tale p { margin-bottom: 2.6mm; }
""".replace("%(night)s", NIGHT).replace("%(night2)s", NIGHT2)


def page(body, at):
    face = lambda name, path, more="": f"@font-face {{ font-family: '{name}'; src: url({b64(os.path.join(FONTS, path), 'font/woff2')}); {more} }}\n"
    css = "".join(face("PM", f"ibm-plex-mono/files/ibm-plex-mono-latin-{w}-normal.woff2", f"font-weight: {w};") for w in (400, 500)) + "".join(face("PS", f"ibm-plex-serif/files/ibm-plex-serif-latin-{w}-{s}.woff2", f"font-weight: {w}; font-style: {s};") for w in (400, 600) for s in ("normal", "italic"))
    tint = "".join(f".s{i} {{ --ink: {COLOUR[s][1]}; --pale: color-mix(in srgb, {COLOUR[s][1]} 9%, #fff); }}" for i, s in enumerate(SIGNS))
    for i, n in at.items():
        body = body.replace(f' id="{i}">', f' id="{i}" data-n="{n}">', 1)
    body = body.replace('id="cover" data-n="1">', 'id="cover" data-n="1">' + cover(), 1).replace(f'id="back" data-n="{PAGES}">', f'id="back" data-n="{PAGES}">' + cover("b"), 1)
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>ASTRON: looking people up, a book for beginners</title><style>{css}{CSS}{tint}</style></head><body>{body}</body></html>'


plain = lambda t: re.sub(r"[\s-]+", "", html.unescape(re.sub("<[^>]+>", "", t)))


def main():
    out, at, body = book()
    with tempfile.TemporaryDirectory() as tmp:
        src, new = os.path.join(tmp, "b.html"), os.path.join(tmp, "b.pdf")
        # a page that is too long is found by looking, as the page itself would hide it
        spill = """<script>document.fonts.ready.then(() => { for (const s of document.querySelectorAll('section')) { if (s.matches('.cover, .plate, .back')) continue; const b = s.getBoundingClientRect(), foot = b.bottom - 50, side = b.right - 40; let low = 0, wide = 0; for (const e of s.querySelectorAll('*')) { const r = e.getBoundingClientRect(); low = Math.max(low, r.bottom); wide = Math.max(wide, r.right); } if (low > foot || wide > side) document.title += ` | ${s.id} ${Math.round(low - foot)} ${Math.round(wide - side)}`; } });</script>"""
        text = page(body, at)
        open(src, "w", encoding="utf8").write(text.replace("</body>", spill + "</body>"))
        run = lambda *a: subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/p", *a, "file://" + src], check=True, capture_output=True, text=True, timeout=170).stdout
        title = re.search(r"<title>(.*?)</title>", run("--dump-dom", "--virtual-time-budget=4000"))[1]
        if " | " in title:
            print("These stick out (down and to the side, in dots):" + title.split("|", 1)[1])
            if "--keep" not in sys.argv:
                sys.exit(1)
        open(src, "w", encoding="utf8").write(text)
        run("--no-pdf-header-footer", "--generate-pdf-document-outline", f"--print-to-pdf={new}")
        if "--keep" in sys.argv:
            open("/tmp/astron-book.pdf", "wb").write(open(new, "rb").read())
        said = [plain(p) for p in subprocess.run(["pdftotext", new, "-"], capture_output=True, text=True, check=True).stdout.split("\f")[:-1]]
        if len(said) != PAGES or len(out) != PAGES:
            sys.exit(f"{len(said)} pages in the PDF and {len(out)} written, not {PAGES}")
        for k, (i, c, t) in enumerate(out):
            for s in re.findall(r"<(?:p|h2|h3|dd|li)(?: [^>]*)?>(.*?)</(?:p|h2|h3|dd|li)>", re.sub(r"@(\w+)@", lambda m: str(at.get(m[1], "")), curl(t)), flags=re.S):
                for part in re.split(r"(?<=[.!?]) ", re.sub("<[^>]+>", "", s)):
                    if re.search("[\u2600-\u26ff]", part) or re.match(r"page \d", part.strip()):
                        continue                # the symbols do not always come out of a PDF as letters
                    if plain(part) not in said[k]:
                        sys.exit(f"Not on page {k + 1}, {i}: {part}")
        subprocess.run(["pdftoppm", "-r", "100", "-f", str(at["pAries"]), "-l", str(at["pAries"]), "-png", "-singlefile", new, tmp + "/edge"], check=True)
        edge = Image.open(tmp + "/edge.png").convert("L")
        if max(edge.getpixel((edge.width - 4, edge.height // 2)), edge.getpixel((edge.width // 2, edge.height - 4))) > 200:
            sys.exit("The colour does not reach the edge of the page: something sticks out")
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        w = PdfWriter(clone_from=PdfReader(new))
        w.page_layout = "/TwoPageRight"             # opens as a book: the cover, and then two pages at a time
        w.write(OUT)
        print(f"{os.path.relpath(OUT, ROOT)}: {PAGES} pages, {os.path.getsize(OUT) / 1e6:.1f} MB")
        open_book(at["pLeo"], tmp)


def open_book(n, tmp):
    """The picture of the open book, for the front page."""
    subprocess.run(["pdftoppm", "-r", "130", "-f", str(n), "-l", str(n + 1), "-png", OUT, tmp + "/o"], check=True)
    a, b = [Image.open(os.path.join(tmp, f)).convert("RGB").resize((700, 993), Image.LANCZOS) for f in sorted(os.listdir(tmp)) if f.startswith("o-")]
    m = Image.new("RGB", (1400, 993))
    m.paste(a, (0, 0)), m.paste(b, (700, 0))
    for x in range(-30, 30):                        # the fold
        s = m.crop((700 + x, 0, 701 + x, 993))
        m.paste(s.point(lambda v: int(v * (0.82 + 0.18 * abs(x) / 30))), (700 + x, 0))
    m.save(os.path.join(ROOT, "landing", "public", "book.webp"), quality=84)


if __name__ == "__main__":
    main()
