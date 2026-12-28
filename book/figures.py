"""The drawings. The constellations are the real stars, from the list that ASTRON's engine carries, in their real places."""
import colorsys, json, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SKY = json.load(open(os.path.join(HERE, "sky.json"), encoding="utf8"))
SIGNS = "Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
GLYPH = {s: chr(0x2648 + i) + "\ufe0e" for i, s in enumerate(SIGNS)}
CREATURE = dict(zip(SIGNS, "Ram,Bull,Twins,Crab,Lion,Maiden,Scales,Scorpion,Archer,Sea-goat,Water-bearer,Fishes".split(",")))
TEN = "sun moon mercury venus mars jupiter saturn uranus neptune pluto".split()
BODY = {b: c + "\ufe0e" for b, c in zip(TEN, "☉☽☿♀♂♃♄♅♆♇")}
NIGHT, NIGHT2 = "#0b1030", "#1c1440"


def _hex(c):
    return "#" + "".join(f"{round(255 * v):02x}" for v in c)


def _dark(h):
    """The same colour, dark enough to read on white: a contrast of at least 5.5."""
    v = .75
    while True:
        c = colorsys.hsv_to_rgb(h, .78, v)
        light = sum(k * ((x / 12.92) if x <= .03928 else ((x + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), c))
        if 1.05 / (light + .05) >= 5.5:
            return _hex(c)
        v -= .01


# the colour of each sign on the Atari cartridge, for the dark pages, and a dark one like it for ink
COLOUR = {s: (_hex(colorsys.hsv_to_rgb(i / 12, .5, 1)), _dark(i / 12)) for i, s in enumerate(SIGNS)}

text = lambda x, y, t, size=4, extra="": f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" {extra}>{t}</text>'
dot = lambda x, y, r=1.6, extra="": f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" {extra}/>'
line = lambda *p, extra='class="l"': f'<polyline {extra} points="' + " ".join(f"{x:.2f},{y:.2f}" for x, y in p) + '"/>'


def svg(w, h, body, wide=None):
    return f'<svg class="fig" viewBox="0 0 {w} {h}" style="width:{wide or w}mm">{body}</svg>'


def catalogue():
    out = {}
    for row in open(os.path.join(HERE, "..", "packages", "core", "ephe", "sefstars.txt"), encoding="utf8", errors="replace"):
        f = [c.strip() for c in row.split(",")]
        if row.startswith("#") or len(f) < 14 or f[1] in out or not re.fullmatch(r".{0,6}[A-Z][A-Za-z]{2}", f[1]):
            continue
        try:
            ra = 15 * (float(f[3]) + float(f[4]) / 60 + float(f[5]) / 3600)
            dec = (-1 if f[6].startswith("-") else 1) * (abs(float(f[6])) + float(f[7]) / 60 + float(f[8]) / 3600)
            if float(f[13]):                                         # the list has a few points that are not stars, with a 0
                out[f[1]] = (ra, dec, float(f[13]))
        except ValueError:
            continue
    return out


STARS = catalogue()
SHORT = dict(zip(SIGNS, "Ari Tau Gem Cnc Leo Vir Lib Sco Sgr Cap Aqr Psc".split()))
LINES = {
    "Aries": "41-al al-be be-ga",
    "Taurus": "ze-al al-th-1 th-1/ga ga/de-1 de-1/ep ep-be ga-la la-xi xi-omi",
    "Gemini": "al-ta ta-ep ep-mu mu-et ep-nu ta-th ta-io io-up up-be up-ka up-de de-ze ze-ga de-la la-xi",
    "Cancer": "io-ga ga-de de-al de-be",
    "Leo": "ep-mu mu-ze ze/ga-1 ga-1/et et-al al-th th-be be-de de/ga-1 de-th",
    "Virgo": "al-th th-ga ga-et et-be be-nu ga-de de-ep de-ze ze-al ze-ta ta-109 al-ka ka-io io-mu",
    "Libra": "si/al-2 al-2/be be-ga ga-up up-ta ga/al-2",
    "Scorpio": "nu/be-1 be-1/de de-pi pi-rh de-si si-al al-ta ta-ep ep/mu-1 mu-1/ze-2 ze-2/et et-th th/io-1 io-1/ka ka-la la-up",
    "Sagittarius": "ga-ep ga-de de-ep de-la la-ph de-ph ph-ze ep-ze ph-si si-ta ta-ze la-mu",
    "Capricorn": "al-2/be be-ps ps-ome ome-ze ze-de de-ga ga-io io-th th/al-2",
    "Aquarius": "ep-be be-al al-pi pi/ze-1 ze-1/et ze-1/ga al-ga al-th th-io et-ph ph-la la/ta-2 ta-2/de ph/ps-1 ps-1/98",
    "Pisces": "ga-7 7-th th-io io-la la-ka ka-ga io-ome ome-de de-ep ep-nu nu-xi xi-al al-omi omi-pi pi-et et-ch ch-ph ph-up up-ta ta-ch",
}
NAMES = {
    "Aries": {"al": "Hamal", "be": "Sheratan"}, "Taurus": {"al": "Aldebaran", "be": "Elnath", "et": "the Pleiades"},
    "Gemini": {"al": "Castor", "be": "Pollux", "ga": "Alhena"}, "Cancer": {"al": "Acubens", "ga": "Asellus Borealis", "de": "Asellus Australis"},
    "Leo": {"al": "Regulus", "be": "Denebola", "ga-1": "Algieba"}, "Virgo": {"al": "Spica", "ep": "Vindemiatrix", "ga": "Porrima"},
    "Libra": {"al-2": "Zubenelgenubi", "be": "Zubeneschamali"}, "Scorpio": {"al": "Antares", "la": "Shaula"},
    "Sagittarius": {"ep": "Kaus Australis", "si": "Nunki"}, "Capricorn": {"al-2": "Algedi", "de": "Deneb Algedi"},
    "Aquarius": {"be": "Sadalsuud", "al": "Sadalmelik"}, "Pisces": {"al": "Alrescha"},
}


def joins(sign):
    for j in LINES[sign].split():
        yield j.split("/") if "/" in j else j.split("-") if j.count("-") == 1 else (re.match(r"(.+?)-(\w+-\d)$", j).groups())


def star(sign, key):
    return STARS[key + SHORT[sign]]


for s in SIGNS:                                 # a star that is not in the list would leave a hole in a shape
    for pair in joins(s):
        for k in pair:
            star(s, k)


def flat(ra, dec, ra0, dec0):
    """Stereographic, as on a star map: north is up and east is on the left, as it is when you face south and look up."""
    a, d, d0 = math.radians(ra - ra0), math.radians(dec), math.radians(dec0)
    c = 1 + math.sin(d0) * math.sin(d) + math.cos(d0) * math.cos(d) * math.cos(a)
    if c < .5:
        return None
    k = 2 / c
    return -k * math.cos(d) * math.sin(a), -k * (math.cos(d0) * math.sin(d) - math.sin(d0) * math.cos(d) * math.cos(a))


TILT = math.radians(23.4393)


def road(longitude):
    """The place in the sky of a point on the Sun's road."""
    v = math.radians(longitude)
    return math.degrees(math.atan2(math.sin(v) * math.cos(TILT), math.cos(v))) % 360, math.degrees(math.asin(math.sin(v) * math.sin(TILT)))


def mean(points):
    x = sum(math.cos(math.radians(d)) * math.cos(math.radians(r)) for r, d in points)
    y = sum(math.cos(math.radians(d)) * math.sin(math.radians(r)) for r, d in points)
    z = sum(math.sin(math.radians(d)) for r, d in points)
    return math.degrees(math.atan2(y, x)) % 360, math.degrees(math.atan2(z, math.hypot(x, y)))


def view(sign, w, h, fill_w, fill_h, cx, cy, more=()):
    """A map of the sign that fits in the space: returns a function from a place in the sky to one on the paper."""
    keys = {k for p in joins(sign) for k in p}
    pts = [star(sign, k)[:2] for k in keys] + list(more)
    c = mean(pts)
    for _ in range(4):
        f = [flat(*p, *c) for p in pts]
        x0, x1, y0, y1 = min(p[0] for p in f), max(p[0] for p in f), min(p[1] for p in f), max(p[1] for p in f)
        c = (c[0] - math.degrees((x0 + x1) / 2) / max(.3, math.cos(math.radians(c[1]))), c[1] - math.degrees((y0 + y1) / 2))
    k = min(fill_w / (x1 - x0), fill_h / (y1 - y0))

    def at(ra, dec):
        p = flat(ra, dec, *c)
        return p and (cx + k * p[0], cy + k * p[1])
    return at, keys, k


size = lambda mag, big=1: max(.16, big * 1.72 * 10 ** (-.155 * max(mag, 0)))


def plate(sign):
    """A whole page: the real stars of the sign, with everything else that is near them."""
    W, H, bright = 148, 210, COLOUR[sign][0]
    at, keys, k = view(sign, W, H, 108, 118, 74, 88)
    out = [f'<defs><linearGradient id="g{sign}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NIGHT}"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient><radialGradient id="h{sign}"><stop offset="0" stop-color="{bright}" stop-opacity=".62"/><stop offset=".45" stop-color="{bright}" stop-opacity=".16"/><stop offset="1" stop-color="{bright}" stop-opacity="0"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#g{sign})"/>']
    inside = lambda p: p and -2 < p[0] < W + 2 and -2 < p[1] < 166
    for n, (ra, dec, mag) in STARS.items():
        p = at(ra, dec)
        if inside(p) and mag < 6.6:
            out.append(dot(*p, size(mag, .86), 'fill="#dfe6ff" opacity=".8"'))
    r = [at(*road(v)) for v in range(0, 361)]
    run = []
    for p in r + [None]:                                        # the Sun's road
        if inside(p):
            run.append(p)
        elif run:
            if len(run) > 1:
                out.append(line(*run, extra='fill="none" stroke="#ffd970" stroke-width=".28" stroke-dasharray="1.1 1.5" opacity=".75"'))
            run = []
    for a, b in joins(sign):
        out.append(line(at(*star(sign, a)[:2]), at(*star(sign, b)[:2]), extra=f'fill="none" stroke="{bright}" stroke-width=".42" opacity=".75"'))
    for n in keys:
        ra, dec, mag = star(sign, n)
        x, y = at(ra, dec)
        out.append(dot(x, y, size(mag) * 5.2, f'fill="url(#h{sign})"') + dot(x, y, size(mag, 1.12), 'fill="#fff"'))
    for n, name in NAMES[sign].items():
        x, y = at(*star(sign, n)[:2])
        end = (x > 104 and name not in ("Regulus", "Zubenelgenubi")) or name in ("Aldebaran", "Porrima", "Antares", "Alrescha", "Asellus Australis")
        dx = -2.6 if end else 2.6
        out.append(text(x + dx, y + (4.6 if name in ("Aldebaran", "Alrescha", "Denebola") else -1.8), name, 3.1, f'fill="#fff" opacity=".9" text-anchor="{"end" if end else "start"}" class="n"'))
    i = SIGNS.index(sign)
    out.append(f'<text x="74" y="184" font-size="13" text-anchor="middle" fill="{bright}" class="big">{sign.upper()}</text>' + f'<text x="74" y="193.5" font-size="5" text-anchor="middle" fill="#dfe6ff" class="n">the {CREATURE[sign]}</text>')
    return f'<svg class="sky" viewBox="0 0 {W} {H}" role="img" aria-label="The stars of {sign}">{"".join(out)}</svg>'


def little(sign, w, h, fw, fh, more=(), extra=None, wide=None, faint=5.2):
    """A small map in ink, for the facts."""
    at, keys, k = view(sign, w, h, fw, fh, w / 2, h / 2, more)
    out = [line(at(*star(sign, a)[:2]), at(*star(sign, b)[:2]), extra='class="l thin"') for a, b in joins(sign)]
    out += [dot(*at(*star(sign, n)[:2]), size(star(sign, n)[2], .8), 'class="b"') for n in keys]
    return svg(w, h, "".join(out) + (extra(at) if extra else ""), wide)


# ---- one figure for each sign ----

def f_aries():
    """The March point, among the stars of Pisces, with Aries to the left."""
    at, _, k = view("Pisces", 100, 34, 62, 26, 56, 18)
    out = ""
    for s in ("Pisces", "Aries"):
        out += "".join(line(at(*star(s, a)[:2]), at(*star(s, b)[:2]), extra='class="l thin"') for a, b in joins(s))
        out += "".join(dot(*at(*star(s, n)[:2]), size(star(s, n)[2], .7), 'class="b"') for n in {k for p in joins(s) for k in p})
    out += line(*[at(*road(v)) for v in range(-28, 46)], extra='class="l dash"')
    x, y = at(0, 0)
    out += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2" class="o"/>' + line((x, y + 2.6), (x, y + 6.4), extra='class="l thin"') + text(x, y + 9.6, "the point", 3.2)
    hx, hy = at(*star("Aries", "41")[:2]) if "41Ari" in STARS else (20, 6)
    return svg(100, 53, f'<g transform="translate(0 5)">{out}{text(hx - 2, hy + 1, "Aries", 3.2, 'style="text-anchor:end"')}{text(66, 4.4, "Pisces", 3.2)}</g>')


def f_taurus():
    seven = {"17": "Electra", "20": "Maia", "19": "Taygeta", "23": "Merope", "et": "Alcyone", "27": "Atlas", "28": "Pleione", "16": "Celaeno", "21": "Asterope"}
    ra0, dec0 = star("Taurus", "et")[:2]
    put = lambda k: (50 - (star("Taurus", k)[0] - ra0) * math.cos(math.radians(dec0)) * 46 - 0, 19 - (star("Taurus", k)[1] - dec0) * 46)
    out = ""
    for k, n in seven.items():
        x, y = put(k)
        left = k in ("27", "28")
        out += dot(x, y, size(star("Taurus", k)[2], 1.9), 'class="b"') + text(x + (-2.2 if left else 2.2), y + (1.1 if k != "28" else -.4), n, 2.7, f'style="text-anchor:{"end" if left else "start"}"')
    return svg(100, 36, out)


def f_gemini():
    pair = lambda x, y, r, a, b: f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .42}" class="o thin"/>' + dot(x - r, y, a, 'class="b"') + dot(x + r, y, b, 'class="b"')
    return svg(100, 31, f'<ellipse cx="44" cy="13" rx="17" ry="8.6" class="o dash"/>' + pair(27, 13, 4.2, 1.9, 1) + pair(61, 13, 3.6, 1.6, .9) + pair(88, 21, 2, .8, .8)
               + text(27, 20.5, "Castor A", 3) + text(61, 20.5, "Castor B", 3) + text(88, 27, "Castor C", 3) + line((66, 17.5), (83, 20.6), extra='class="l dash"'))


def f_cancer():
    import random
    r, out = random.Random(4), ""
    at, _, _ = view("Cancer", 100, 34, 40, 27, 50, 17)
    for a, b in joins("Cancer"):
        out += line(at(*star("Cancer", a)[:2]), at(*star("Cancer", b)[:2]), extra='class="l thin"')
    out += "".join(dot(*at(*star("Cancer", n)[:2]), size(star("Cancer", n)[2], 1.1), 'class="b"') for n in ("al", "be", "ga", "de", "io"))
    x, y = at(130.1, 19.67)                      # the Beehive
    out += "".join(dot(x + r.gauss(0, .85), y + r.gauss(0, .85), .2, 'class="b"') for _ in range(38))
    g, d = at(*star("Cancer", "ga")[:2]), at(*star("Cancer", "de")[:2])
    say = lambda p, t, dy=1: text(p[0] - 3, p[1] + dy, t, 3.1, 'style="text-anchor:end"')
    return svg(100, 36, out + say(g, "northern donkey") + say(d, "southern donkey") + text(x + 4, y + 1, "their dinner", 3.1, 'style="text-anchor:start"'))


def f_leo():
    ax, ay = 11 * 1.0, 11 * 3.22 / 4.21
    return svg(100, 31, f'<circle cx="30" cy="13" r="8" class="o"/><ellipse cx="68" cy="13" rx="{ax}" ry="{ay:.2f}" class="on"/>' + line((68, 13 - ay - 3), (68, 13 - ay)) + line((68, 13 + ay), (68, 13 + ay + 3)) + text(30, 29, "a well-behaved star", 3.2) + text(68, 29, "Regulus", 3.2))


def f_virgo():
    names = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpius", "Ophiuchus", "Sagittarius", "Capricornus", "Aquarius", "Pisces"]
    out, days = "", [d for _, _, _, d in THIRTEEN]
    for i, (n, d) in enumerate(zip(names, days)):
        x = 1.5 + 7.6 * i
        out += f'<rect x="{x:.1f}" y="{23 - d * .42:.2f}" width="5.6" height="{d * .42:.2f}" class="{"on" if n == "Virgo" else ""}"/>' + text(x + 2.8, 22 - d * .42, d, 2.7) + (text(x + 2.8, 27.2, GLYPH[SIGNS[i - (i > 8)]], 4, 'class="g"') if n != "Ophiuchus" else text(x + 2.8, 26.8, "Oph", 2.5))
    return svg(100, 30, out)


def f_libra():
    at, _, _ = view("Scorpio", 100, 40, 50, 33, 46, 20, [star("Libra", "be")[:2], star("Libra", "al-2")[:2]])
    out = ""
    for a, b in joins("Scorpio"):
        out += line(at(*star("Scorpio", a)[:2]), at(*star("Scorpio", b)[:2]), extra='class="l thin"')
    out += "".join(dot(*at(*star("Scorpio", n)[:2]), size(star("Scorpio", n)[2], .7), 'class="b"') for n in {k for p in joins("Scorpio") for k in p})
    be, al, d = at(*star("Libra", "be")[:2]), at(*star("Libra", "al-2")[:2]), at(*star("Scorpio", "de")[:2])
    b1 = at(*star("Scorpio", "be-1")[:2])
    out += line(b1, be, extra='class="l dash"') + line(d, al, extra='class="l dash"') + dot(*be, 1.3, 'class="b"') + dot(*al, 1.3, 'class="b"')
    return svg(100, 41, out + text(be[0] + 2.4, be[1] + .8, "northern claw", 3.1, 'style="text-anchor:start"') + text(al[0] + 2.4, al[1] + 1.2, "southern claw", 3.1, 'style="text-anchor:start"'))


def f_scorpio():
    k = 8.2                                    # millimetres for each distance from here to the Sun
    big = 680 * 0.00465 * k
    ring = lambda r: f'<circle cx="50" cy="0" r="{r:.2f}" class="o w"/>'
    return svg(100, 30, f'<clipPath id="half"><rect width="100" height="30"/></clipPath><g clip-path="url(#half)"><circle cx="50" cy="0" r="{big:.2f}" class="on"/>{ring(k)}{ring(1.524 * k)}</g>' + dot(50, 0, .5, 'class="w"') + text(50, k + 3.1, "Earth", 2.8, 'class="w"') + text(50, 1.524 * k + 3.1, "Mars", 2.8, 'class="w"') + text(86, 23, "half of Antares", 3.2))


def f_sagittarius():
    def extra(at):
        x, y = at(266.417, -29.008)              # the middle of the galaxy
        return line((x - 1.5, y), (x + 1.5, y)) + line((x, y - 1.5), (x, y + 1.5)) + text(x + 2.6, y + 1, "the middle of the galaxy", 3, 'style="text-anchor:start"')
    at, keys, k = view("Sagittarius", 100, 38, 40, 31, 25, 19)
    out = "".join(line(at(*star("Sagittarius", a)[:2]), at(*star("Sagittarius", b)[:2]), extra='class="l thin"') for a, b in joins("Sagittarius") if "mu" not in (a, b))
    out += "".join(dot(*at(*star("Sagittarius", n)[:2]), size(star("Sagittarius", n)[2], .9), 'class="b"') for n in keys - {"mu"})
    return svg(100, 38, out + extra(at))


def f_capricorn():
    r, cx, cy = 14.5, 46, 16
    half = lambda lat: (cx - r * math.cos(math.radians(lat)), cx + r * math.cos(math.radians(lat)), cy - r * math.sin(math.radians(lat)))
    out = f'<circle cx="{cx}" cy="{cy}" r="{r}" class="o"/>'
    for lat, name, more in ((23.44, "Tropic of Cancer", "dash"), (0, "the Equator", "thin"), (-23.44, "Tropic of Capricorn", "")):
        a, b, y = half(lat)
        out += line((a, y), (b, y), extra=f'class="l {more}"') + text(b + 3, y + 1, name, 3.1, 'style="text-anchor:start"')
    y = half(-23.44)[2]
    out += "".join(line((10, y + d), (27, y + d), extra='class="l thin"') + line((25.4, y + d - 1), (27, y + d), (25.4, y + d + 1), extra='class="l thin"') for d in (-3, 0, 3)) + text(2, y - 5.6, "the December Sun", 2.9, 'style="text-anchor:start"')
    return svg(100, 32, out)


def f_aquarius():
    x = lambda year: 4 + (year - 0) * 92 / 4000
    out = line((x(0), 15), (x(4000), 15))
    out += f'<rect x="{x(1447):.2f}" y="12.4" width="{x(3597) - x(1447):.2f}" height="5.2" class=""/>'
    for y in range(0, 4001, 1000):
        out += line((x(y), 14), (x(y), 16), extra='class="l thin"') + text(x(y), 22, y or "AD 1", 3)
    for y, t in ((2027, "now"), (2600, "by the lines")):
        out += line((x(y), 7), (x(y), 17.6)) + text(x(y) + (1 if y == 2027 else -1), 5.4, t, 3.1, f'style="text-anchor:{"end" if y == 2027 else "start"}"')
    return svg(100, 25, out + text(x(1447), 10.6, "1447", 2.8) + text(x(3597), 10.6, "3597", 2.8))


def f_pisces():
    out = ""
    for i, s in enumerate(SIGNS):
        m = min(v[2] for n, v in STARS.items() if n.endswith(SHORT[s]))
        h = (4.6 - m) * 4.6
        out += f'<rect x="{3 + 8 * i}" y="{19 - h:.2f}" width="5.8" height="{h:.2f}" class="{"on" if s == "Pisces" else ""}"/>' + text(5.9 + 8 * i, 24.4, GLYPH[s], 4.6, 'class="g"')
    return svg(100, 26, out)


FACT = {s: globals()["f_" + s.lower()] for s in SIGNS}
# where the Sun really is, by the lines round the shapes: name, first day, last day, how many days
THIRTEEN = [("Aries", "19 April", "13 May", 25), ("Taurus", "14 May", "19 June", 37), ("Gemini", "20 June", "20 July", 31), ("Cancer", "21 July", "9 August", 20), ("Leo", "10 August", "15 September", 37), ("Virgo", "16 September", "30 October", 45), ("Libra", "31 October", "22 November", 23), ("Scorpius", "23 November", "29 November", 7), ("Ophiuchus", "30 November", "17 December", 18), ("Sagittarius", "18 December", "18 January", 32), ("Capricornus", "19 January", "15 February", 28), ("Aquarius", "16 February", "11 March", 24), ("Pisces", "12 March", "18 April", 38)]
assert sum(d for *_, d in THIRTEEN) == 365


# ---- the rest of the drawings ----

def ring_at(cx, cy, r, longitude, asc=0):
    """A chart is drawn with the rising degree on the left, and the signs going round against the clock."""
    a = math.radians(180 + longitude - asc)
    return cx + r * math.cos(a), cy - r * math.sin(a)


def wedge(cx, cy, r0, r1, a, b, asc=0, extra=""):
    p = [ring_at(cx, cy, r, v, asc) for r, v in ((r0, a), (r1, a), (r1, b), (r0, b))]
    return f'<path d="M{p[0][0]:.2f} {p[0][1]:.2f}L{p[1][0]:.2f} {p[1][1]:.2f}A{r1} {r1} 0 0 0 {p[2][0]:.2f} {p[2][1]:.2f}L{p[3][0]:.2f} {p[3][1]:.2f}A{r0} {r0} 0 0 1 {p[0][0]:.2f} {p[0][1]:.2f}Z" {extra}/>'


def signs_ring(cx, cy, r0, r1, asc=0, big=6.5, only=None, dark=False):
    out = ""
    for i, s in enumerate(SIGNS):
        c = COLOUR[s][0 if dark else 1]
        on = only is None or i in only
        out += wedge(cx, cy, r0, r1, 30 * i, 30 * i + 30, asc, f'fill="{c}" fill-opacity="{(.2 if dark else .13) if on else .03}" stroke="{c if on else "#cfc9da"}" stroke-width=".25"')
        x, y = ring_at(cx, cy, (r0 + r1) / 2, 30 * i + 15, asc)
        out += f'<text x="{x:.2f}" y="{y + big * .36:.2f}" font-size="{big}" class="g" style="fill:{c if on else "#cfc9da"}">{GLYPH[s]}</text>'
    return out


def spread(bodies, gap):
    """Move symbols apart that would sit on top of each other; the true place keeps its mark."""
    v = sorted(([lon, b, lon] for b, lon in bodies), key=lambda r: r[0])
    for _ in range(400):
        for i in range(len(v)):
            a, b = v[i - 1], v[i]               # v[-1] and v[0] are neighbours too, round the join at Aries
            d = b[0] - a[0] + (0 if i else 360)
            if d < gap:
                a[0] -= (gap - d) / 2
                b[0] += (gap - d) / 2
    assert all(b[0] - a[0] > gap * .98 for a, b in zip(v, v[1:])) and all(abs(r[0] - r[2]) < 2.5 * gap for r in v), v
    return [(b, shown % 360, true) for shown, b, true in v]


def chart(c, w=112, houses=True, lines=True, gap=8.5, dark=False):
    """A chart like the app's, drawn for print."""
    cx = cy = w / 2
    R1, R0, RG, RH, RA = w * .47, w * .395, w * .335, w * .235, w * .225
    asc = c["asc"] if houses else 0
    ink = "#dfe6ff" if dark else "#241d3a"
    pale = "#5c5a8c" if dark else "#b9b2c9"
    out = signs_ring(cx, cy, R0, R1, asc, w * .058, dark=dark)
    if lines:
        for a, kind, b, orb in c["aspects"]:
            col, dash = {"trine": ("#2f7d5b", ""), "sextile": ("#2f7d5b", "1.4 1"), "square": ("#b3392f", ""), "opposition": ("#b3392f", "1.4 1")}.get(kind, ("#8a83a0", ".5 .8"))
            out += line(ring_at(cx, cy, RA, c["at"][a]["lon"], asc), ring_at(cx, cy, RA, c["at"][b]["lon"], asc), extra=f'fill="none" stroke="{col}" stroke-width=".4" stroke-dasharray="{dash}"')
    if houses:
        for i, v in enumerate(c["cusps"]):
            main = i % 3 == 0
            out += line(ring_at(cx, cy, RH, v, asc), ring_at(cx, cy, R0, v, asc), extra=f'stroke="{ink if main else pale}" stroke-width="{.55 if main else .25}"')
            n = c["cusps"][(i + 1) % 12]
            x, y = ring_at(cx, cy, RH + w * .021, v + ((n - v) % 360) / 2, asc)
            out += f'<text x="{x:.2f}" y="{y + 1:.2f}" font-size="{w * .024:.2f}" style="fill:#7d7594">{i + 1}</text>'
        for v, t in ((c["asc"], "Rising"), (c["mc"], "Top")):
            x, y = ring_at(cx, cy, R1 + 2.4, v, asc)
            rot = f' transform="rotate(-90 {x:.2f} {y:.2f})"' if t == "Rising" else ""
            out += f'<text x="{x:.2f}" y="{y + 1:.2f}" font-size="3.1"{rot} style="fill:{ink}">{t}</text>'
    out += f'<circle cx="{cx}" cy="{cy}" r="{RH:.2f}" fill="none" stroke="{pale}" stroke-width=".25"/>'
    for b, shown, true in spread([(b, c["at"][b]["lon"]) for b in TEN], gap):
        out += line(ring_at(cx, cy, R0, true, asc), ring_at(cx, cy, R0 - w * .018, true, asc), extra=f'stroke="{ink}" stroke-width=".5"')
        x, y = ring_at(cx, cy, RG, shown, asc)
        out += f'<text x="{x:.2f}" y="{y + w * .02:.2f}" font-size="{w * .058:.2f}" class="g" style="fill:{ink}">{BODY[b]}</text>'
        x, y = ring_at(cx, cy, RG - w * .052, shown, asc)
        out += f'<text x="{x:.2f}" y="{y + 1:.2f}" font-size="{w * .023:.2f}" style="fill:#7d7594">{int(c["at"][b]["deg"])}°</text>'
    return f'<svg class="fig chart" viewBox="-3 -3 {w + 6} {w + 6}" style="width:{w}mm">{out}</svg>'


def pair_ring(d, w=22):
    """Two signs so many steps apart, for the page about angles."""
    c = w / 2
    a, b = ring_at(c, c, c * .72, 15), ring_at(c, c, c * .72, 15 + 30 * d)
    return f'<svg class="tiny" viewBox="0 0 {w} {w}" style="width:{w}mm">{signs_ring(c, c, c * .8, c * .98, 0, 0.01, only={0, d})}{line(a, b, extra="class=l")}{dot(*a, 1.1)}{dot(*b, 1.1)}</svg>'


def venus_flower():
    p = [(r * math.cos(math.radians(v)), -r * math.sin(math.radians(v))) for v, _, r in SKY["venusFlower"]]
    k = 31 / max(math.hypot(*q) for q in p)
    return svg(100, 66, line(*[(50 + k * x, 33 + k * y) for x, y in p], extra='class="l thin"') + dot(50, 33, 1.1, 'class="b"') + text(50, 37.4, "you", 3), 92)


def mars_loop():
    p = [(-v if v > 180 else -v, -b) for v, b, _ in SKY["marsLoop"]]
    x0, x1 = min(q[0] for q in p), max(q[0] for q in p)
    k = 92 / (x1 - x0)
    y = [k * q[1] * 1.6 for q in p]
    mid = (min(y) + max(y)) / 2
    pts = [(4 + k * (q[0] - x0), 13 + v - mid) for q, v in zip(p, y)]
    return svg(100, 27, line(*pts, extra='class="l thin"') + "".join(dot(*q, .5, 'class="b"') for q in pts) + text(98, pts[0][1] - 3, "October 2026", 2.9, 'style="text-anchor:end"') + text(9, pts[-1][1] + 5, "July 2027", 2.9))


def moons():
    out = ""
    for i in range(8):
        x, r = 8 + 12 * i, 4.6
        lit = math.cos(math.radians(45 * i))              # 1 at new, -1 at full
        out += f'<circle cx="{x}" cy="7" r="{r}" class="b"/>'
        if i:
            side = 1 if i <= 4 else 0
            bulge = r * abs(lit)
            sweep = (1 if lit < 0 else 0) if side else (1 if lit < 0 else 0)
            out += f'<path class="w" d="M{x} {7 - r}A{r} {r} 0 0 {side} {x} {7 + r}A{bulge:.3f} {r} 0 0 {(1 if lit < 0 else 0) if side else (0 if lit < 0 else 1)} {x} {7 - r}Z" stroke="none"/>'
            out += f'<circle cx="{x}" cy="7" r="{r}" class="o thin"/>'
    return svg(100, 18, out + "".join(text(8 + 12 * i, 16.4, t, 2.8) for i, t in ((0, "new"), (2, "half"), (4, "full"), (6, "half"))))


def jupiter_years():
    out = ""
    for i in range(12):
        x, y = ring_at(50, 17, 13, 30 * i + 15)
        out += dot(x, y, 1.9 if i == 0 else 1.2, 'class="b"') + text(*[a + b for a, b in zip(ring_at(50, 17, 8.6, 30 * i + 15), (0, 1))], i + 1, 2.8)
    return svg(100, 34, out)


def saturn():
    return svg(100, 24, '<ellipse cx="50" cy="12" rx="19" ry="5" class="o"/><ellipse cx="50" cy="12" rx="16.6" ry="4.2" class="o thin"/><circle cx="50" cy="12" r="8" class="on"/><path d="M31 12A19 5 0 0 0 69 12" class="o"/><path d="M33.4 12A16.6 4.2 0 0 0 66.6 12" class="o w"/>')


def wobble():
    """Two skies: the signs, and the shapes with the same names, which have slid."""
    out, w = "", 92 / 12
    for i in range(12):
        x = 4 + w * i
        s = SIGNS[i]
        out += f'<rect x="{x:.2f}" y="6" width="{w - .5:.2f}" height="7" class="o thin"/>' + text(x + w / 2 - .2, 11.2, GLYPH[s], 4.6, 'class="g"')
    off = SKY["ayanamsa"]["2026"] / 30
    for i in range(12):
        x = 4 + w * ((i + off) % 12)
        out += f'<rect x="{x:.2f}" y="17" width="{min(w - .5, 96 - x):.2f}" height="7" class=""/>' + (text(x + w / 2 - .2, 22.2, GLYPH[SIGNS[i]], 4.6, 'class="g w"') if x + w < 97 else "")
        if x + w > 96.5:
            out += f'<rect x="4" y="17" width="{x + w - 96 - .5:.2f}" height="7" class=""/>' + text(4 + (x + w - 96.5) / 2, 22.2, GLYPH[SIGNS[i]], 4.6, 'class="g w"')
    return svg(100, 31, out + text(4, 4.4, "by the seasons", 3.1, 'style="text-anchor:start"') + text(4, 28.6, "by the stars", 3.1, 'style="text-anchor:start"'))


def rises():
    """How long each sign takes to come up, in Leeds and in Perth."""
    out = ""
    for j, (town, name) in enumerate((("leeds", "in Leeds"), ("perth", "in Perth, Australia"))):
        for i, s in enumerate(SIGNS):
            m = SKY["rise"][town][s]
            x = 2 + 50 * j + 3.9 * i
            out += f'<rect x="{x:.2f}" y="{20 - m * .095:.2f}" width="2.9" height="{m * .095:.2f}" class="{"on" if s == "Pisces" else ""}"/>' + text(x + 1.45, 23.8, GLYPH[s], 3, 'class="g"')
        out += text(25 + 50 * j, 28.6, name, 3.1)
    return svg(100, 30, out)


def blank_wheel(w=112):
    c = w / 2
    out = signs_ring(c, c, w * .395, w * .47, 0, w * .058) + f'<circle cx="{c}" cy="{c}" r="{w * .235:.2f}" class="o thin"/>'
    out += "".join(line(ring_at(c, c, w * .235, 30 * i), ring_at(c, c, w * .395, 30 * i), extra='stroke="#cfc9da" stroke-width=".25"') for i in range(12))
    return f'<svg class="fig chart" viewBox="-3 -3 {w + 6} {w + 6}" style="width:{w}mm">{out}</svg>'


def cover(k=""):
    """All twelve, in a ring, in the order that the Sun goes round them, over a sky of the brighter stars."""
    W, H = 148, 210
    out = [f'<defs><linearGradient id="cg{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NIGHT}"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient><radialGradient id="cs{k}"><stop offset="0" stop-color="#ffd970" stop-opacity=".9"/><stop offset=".25" stop-color="#ffb84d" stop-opacity=".35"/><stop offset="1" stop-color="#ffb84d" stop-opacity="0"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#cg{k})"/>']
    cx, cy = 74, 120
    for ra, dec, mag in STARS.values():             # the whole northern and southern sky, folded flat round the ring
        a, r = math.radians(ra), (90 - dec) * .92
        x, y = cx + r * math.cos(a), cy - r * math.sin(a)
        if 0 < x < W and 0 < y < H and mag < 5.2 and not (18 < x < 130 and 17 < y < 50) and not (44 < x < 104 and 184 < y < 196):
            out.append(dot(x, y, size(mag, .62), 'fill="#dfe6ff" opacity=".45"'))
    out.append(f'<circle cx="{cx}" cy="{cy}" r="50" fill="{NIGHT}" opacity=".55"/><circle cx="{cx}" cy="{cy}" r="17" fill="url(#cs{k})"/><circle cx="{cx}" cy="{cy}" r="4.6" fill="#ffe9a8"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="none" stroke="#ffd970" stroke-width=".25" stroke-dasharray="1.1 1.5" opacity=".7"/>')
    for i, s in enumerate(SIGNS):
        x, y = ring_at(cx, cy, 50, 30 * i + 15)
        at, keys, _ = view(s, W, H, 19, 19, x, y)
        out += [line(at(*star(s, a)[:2]), at(*star(s, b)[:2]), extra=f'fill="none" stroke="{COLOUR[s][0]}" stroke-width=".32" opacity=".85"') for a, b in joins(s)]
        out += [dot(*at(*star(s, n)[:2]), size(star(s, n)[2], .5) + .12, 'fill="#fff"') for n in keys]
        gx, gy = ring_at(cx, cy, 27, 30 * i + 15)
        out.append(f'<text x="{gx:.2f}" y="{gy + 2:.2f}" font-size="6" text-anchor="middle" class="g" style="font-size:6px" fill="{COLOUR[s][0]}">{GLYPH[s]}</text>')
    return f'<svg class="sky" viewBox="0 0 {W} {H}" aria-hidden="true">{"".join(out)}</svg>'
