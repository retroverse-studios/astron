"""The words of the book, page by page, except for the twelve signs, which are in signs.txt.

Each page is (id, class, html). `@id@` in the text becomes the number of that page. Every place, date and count
comes from sky.json, which ASTRON's own engine wrote, and the asserts stop the book if a sentence no longer fits it.
"""
from figures import (BODY, CREATURE, GLYPH, SIGNS, SKY, TEN, THIRTEEN, blank_wheel, chart, f_virgo, jupiter_years, mars_loop,
                     moons, pair_ring, rises, saturn, venus_flower, wobble)

G, N = SKY["george"], SKY["nell"]
g = lambda t: f'<span class="g">{t}</span>'
sign = lambda s: f'{g(GLYPH[s])}&nbsp;{s}'
place = lambda c, b: f'{int(c["at"][b]["deg"])}° {c["at"][b]["sign"]}'
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LONG = "January February March April May June July August September October November December".split()
STEPS = ["Twins", "Neighbours", "Good friends", "Sparks", "In tune", "A puzzle", "Opposites"]
apart = lambda a, b: min((SIGNS.index(a) - SIGNS.index(b)) % 12, (SIGNS.index(b) - SIGNS.index(a)) % 12)

# what the words below say about these two
assert [G["at"][b]["sign"] for b in TEN] == "Libra Capricorn Scorpio Libra Virgo Aquarius Scorpio Sagittarius Capricorn Scorpio".split()
assert [N["at"][b]["sign"] for b in TEN] == "Taurus Virgo Taurus Gemini Aquarius Taurus Capricorn Capricorn Capricorn Scorpio".split()
assert (G["rising"], N["rising"]) == ("Pisces", "Gemini") and [G["at"][b]["house"] for b in ("sun", "venus", "mars", "pluto", "moon", "mercury")] == [7, 7, 7, 7, 11, 8]
assert SKY["risingLater"]["17:00"] == "Pisces" and SKY["risingLater"]["17:15"] == "Aries"
assert ["moon", "sextile", "mercury", 2.2] in G["aspects"] and ["mars", "sextile", "saturn", 1.8] in G["aspects"] and not any(a[0] == "sun" or a[2] == "sun" for a in G["aspects"])
PAIRS = {b: STEPS[apart(G["at"][b]["sign"], N["at"][b]["sign"])] for b in TEN[:5]}
assert PAIRS == {"sun": "A puzzle", "moon": "In tune", "mercury": "Opposites", "venus": "In tune", "mars": "A puzzle"}
assert SKY["flowers"] == {"blooms": 12, "thorns": 17, "buds": 6}
assert SKY["mansion"]["number"] == 20 and [d[0] for d in SKY["dashas"][:5]] == ["venus", "sun", "moon", "mars", "rahu"]
assert SKY["georgeStars"]["at"]["sun"]["sign"] == "Libra" and SKY["georgeStars"]["at"]["moon"]["sign"] == "Sagittarius" and SKY["georgeStars"]["rising"] == "Aquarius" and SKY["nellStars"]["at"]["sun"]["sign"] == "Aries"
assert SKY["visit"]["transits"][1] == ["neptune", "opposition", "venus", 0.5] and SKY["returns"]["saturn"][0] == "2014-11-25" and SKY["returns"]["sun2027"].startswith("2027-10-19T19:53")
assert 74 < SKY["moon"]["right"] < 77 and SKY["moon"]["near"] > 99.5 and 21 < SKY["keepsSign"] < 22 and 30 <= SKY["join"] <= 31
assert SKY["away"]["mercury"]["far"] < 28 and 50 < SKY["away"]["mercury"]["same"] < 52 and 47 < SKY["away"]["venus"]["far"] < 48
assert SKY["rise"]["leeds"]["Pisces"] == 47 and SKY["rise"]["leeds"]["Libra"] == 176
assert all(v[0] > 71 for k in ("north", "middle") for v in SKY["rising"][k]["right"].values()) and SKY["rising"]["south"]["right"]["Sydney"][0] > 72


def arrival(i):
    """The days on which the Sun arrives, leaving nothing out."""
    d = sorted(int(k) for k in SKY["arrives"][i])
    return f"{d[0]} to {d[-1]} {LONG[(i + 2) % 12]}"


def surely(i):
    """The days on which it is certain, wherever you were born: one day clear of the change at each end."""
    first, last = max(map(int, SKY["arrives"][i])) + 2, min(map(int, SKY["arrives"][(i + 1) % 12])) - 2
    return f"{first} {LONG[(i + 2) % 12]}", f"{last} {LONG[(i + 3) % 12]}"


def less(v):
    return v - 82 if v > 82 else v - 55 if v > 55 else v - 27 if v > 27 else v


def pencil(y, m, d):
    a, b = SKY["moon"]["year"][str(y)], SKY["moon"]["month"][m - 1]
    return a, b, a + b + d, less(a + b + d), SIGNS[SKY["moon"]["strip"][less(a + b + d) - 1]]


PG, PN = pencil(1985, 10, 19), pencil(1988, 4, 26)
assert PG == (3, 26, 48, 21, "Capricorn") and PN[4] == "Virgo"


def stays(body):
    """For each sign, from when a slow planet came in to stay until it first went on to the next one."""
    raw, steps = SKY["stays"][body], []
    for s, day in raw:                          # count the signs on and on, so that the second time round is another number
        i = SIGNS.index(s)
        steps.append((i if not steps else steps[-1][0] + (1 if (steps[-1][0] + 1) % 12 == i else -1), day))
    out = []
    for n in range(steps[0][0], max(k for k, _ in steps) + 1):
        came = [d for (k, d), before in zip(steps, [(n - 1, 0)] + steps) if k == n and before[0] == n - 1]
        went = [d for k, d in steps if k == n + 1]
        assert came and (not went or came[-1] < went[0]), (body, n)
        out.append((SIGNS[n % 12], came[-1], went[0] if went else None))
    return out


when = lambda d: f"{MONTHS[int(d[5:7]) - 1]} {d[:4]}"


def stay_table(body, name, only=None):
    rows = [(s, a, b) for s, a, b in stays(body)]
    said = lambda a, b: ("before 1930" if a == "1930-01-01" else when(a)) + " to " + (when(b) if b else "after 2035")
    return f'<h3>{g(BODY[body])} {name}</h3><ul class="stays">' + "".join(f"<li><b>{g(GLYPH[s])}</b> {said(a, b)}</li>" for s, a, b in rows) + "</ul>"


def rising_table(which):
    t = SKY["rising"][which]["table"]
    return '<table class="hours"><tr><th></th>' + "".join(f"<th>{h}</th>" for h in range(24)) + "</tr>" + "".join(f'<tr><th>{g(GLYPH[s])}</th>' + "".join(f"<td>{g(GLYPH[SIGNS[v]])}</td>" for v in row) + "</tr>" for s, row in zip(SIGNS, t)) + "</table>"


def pair_table():
    kind = lambda d: {2: "easy", 4: "easy", 0: "easy", 3: "sparky", 6: "sparky"}.get(d, "odd")
    return '<table class="twelve-by"><tr><th></th>' + "".join(f"<th>{g(GLYPH[s])}</th>" for s in SIGNS) + "</tr>" + "".join(f"<tr><th>{g(GLYPH[a])}</th>" + "".join(f'<td class="{kind(apart(a, b))}">{apart(a, b)}</td>' for b in SIGNS) + "</tr>" for a in SIGNS) + "</table>"


FIRE = {"Fire": (0, 4, 8), "Earth": (1, 5, 9), "Air": (2, 6, 10), "Water": (3, 7, 11)}
RULER = ["Mars", "Venus", "Mercury", "the Moon", "the Sun", "Mercury", "Venus", "Mars, or Pluto", "Jupiter", "Saturn", "Saturn, or Uranus", "Jupiter, or Neptune"]


def before(means):
    glance = "".join(f'<li class="s{SIGNS.index(s)}"><b>{g(GLYPH[s])}</b> {s} <em>{t}</em><span>page @n{s}@</span></li>' for s, t in means.items())
    start = '<table class="plain start"><tr><th></th><th>Surely, if born from</th><th>The Sun arrives</th></tr>' + "".join(f"<tr><th>{sign(s)}</th><td>{surely(i)[0]} to {surely(i)[1]}</td><td>{arrival(i)}</td></tr>" for i, s in enumerate(SIGNS)) + "</table>"
    return [
        ("cover", "cover", '<h1>ASTRON</h1><p class="sub">Looking people up</p><p class="by">A book for beginners</p>'),
        ("mine", "mine", '<div><h2>This book belongs to</h2><p class="line"></p><h2>whose Sun was in</h2><p class="box"></p><p>If you do not know yet, it will take you one minute. Turn to page @start@.</p></div>'),
        ("contents", "contents", "<h2>What is in it</h2>@CONTENTS@"),
        ("start", "", f"""<h2>One minute</h2><p>In a year, the Sun goes once round the sky. People long ago cut its road into twelve equal parts, and gave each one the name of the stars that were there. Your <b>sign</b> is the part that the Sun was in on the day you were born.</p>
{start}<p>That is all there is to being "a Leo". Now look on the next page.</p>
<h3>If you fall in the gap</h3><p>Then you were born near a change, and page @join@ is for you.</p>"""),
        ("glance", "glance", f"<h2>What you are, apparently</h2><ul>{glance}</ul><p>Each of them has four pages of its own, where it says these things at more length.</p>"),
        ("wheel", "", f"""<h2>There is more of you than that</h2><p>The Sun is one of ten. On the day you were born, the Moon was somewhere too, and so was Mars. A <b>chart</b> is a drawing of where they all were. This is one.</p>{chart(N, 88)}
<p>The outer ring is the twelve signs. You are in the middle, looking out. The marks inside are the Sun, the Moon and the planets, and they each have a page.</p>
<ul class="keys">{"".join(f"<li><b>{g(BODY[b])}</b> {b.capitalize()}</li>" for b in TEN)}</ul>
<p>So when somebody says "that is not like me at all", it is always possible to say "ah, but where was your Moon?" This has kept astrology going for a very long time.</p>"""),
        ("read", "", """<h2>How to read a sign</h2><p>In this book, each sign has three sides.</p>
<p><b>Light</b> is what it is good at. <b>Truth</b> is what it stands for, in the old tradition. <b>Shadow</b> is the same good thing when there is too much of it. That is the part your friends will read aloud.</p>
<h3>How to read a chart</h3><p>There are only three things to look up, and then you join them together.</p>
<table class="plain"><tr><th>A planet</th><td>is <b>what</b>. The Moon is how you feel.</td></tr><tr><th>A sign</th><td>is <b>how</b>. Capricorn does it slowly, and in private.</td></tr><tr><th>A room</th><td>is <b>where</b> in your life. The eleventh is your friends.</td></tr></table>
<p>So the Moon in Capricorn in the eleventh room is somebody who feels things slowly and in private, about friends. You have just read a bit of a chart. It was George’s, and you will meet him later.</p>
<h3>Try it on</h3><p>Read it as you would try on a coat. Some of it fits, and some of it was made for a much taller person. If a line makes you cross, read it twice. If something is missing, then you have said something about yourself, and nobody had to look at the sky.</p>
<p>There are no bad signs, and there is no best one. People do ask.</p>"""),
        ("not", "", """<h2>What it will not do</h2><p>It will not tell you what is going to happen. There is no scientific evidence that the sky on your birthday says anything about who you are, or about next Thursday. It has been tested. See page @works@.</p>
<p>The places in this book are real. If it says that Mars was in Virgo, then that is where Mars was. What it <i>means</i> is a tradition. People made it up, over more than two thousand years, and some of them were very good at it.</p>
<p>So do not use this book to choose a house, a doctor, a job or a husband. Do not use it to get rid of one either.</p>
<h3>What it is good for</h3><ul><li>It is a way to start talking. "It says here that you never tell anyone when you are hurt" is easier than saying it yourself.</li><li>It makes you think about other people’s sides, as there are always eleven others.</li><li>It gets you to look up. The real sky begins on page @outside@.</li></ul>
<h3>If somebody is really worried</h3><p>Shut the book. Ask how they are, and listen. If it is serious, help them to find a person whose job it is.</p>"""),
        ("families", "", f"""<h2>Families</h2><p class="part">Part one: the signs</p><p>You do not need to learn twelve things. You need to learn four, and then three.</p>
<table class="grid"><tr><th></th><th>Starts it</th><th>Keeps it</th><th>Changes it</th></tr>{"".join(f"<tr><th>{e}</th>" + "".join(f"<td>{g(GLYPH[SIGNS[i]])}<br>{SIGNS[i]}</td>" for i in sorted(ii, key=lambda i: i % 3)) + "</tr>" for e, ii in FIRE.items())}</table>
<h3>Four kinds of stuff</h3><ul class="tight"><li><b>Fire</b> &nbsp;Wants to. It gets things going and gets warm.</li><li><b>Earth</b> &nbsp;Makes it. It likes what you can put on a table.</li><li><b>Air</b> &nbsp;Says it. It likes people and ideas, and a window open.</li><li><b>Water</b> &nbsp;Feels it. It gets in everywhere.</li></ul>
<h3>Three ways to go about it</h3><p>Each season has three signs. The first <b>starts</b> it, the second is the middle, and <b>keeps</b> it, and the third is there when it <b>changes</b>. Books call them cardinal, fixed and mutable.</p>
<p>So Taurus is earth that keeps, and will not be moved. Virgo is earth that changes, and will not leave it alone. If you forget what a sign is like, work it out from these two, and you will be about as right as anybody.</p>"""),
        ("join", "", f"""<h2>Born on the join</h2><p>Every month the Sun leaves one sign and goes into the next. It does it at a certain minute, and that minute comes at a different time of day each year. So the date moves about by a day or two.</p>
<p>About one birthday in thirty is on a day when it changed. If yours is, then the date alone cannot tell you. You need the time you were born, and the place.</p>
<h3>How to find out</h3><p>Put the date, the time and the town into ASTRON, at <a href="https://astron.retroverse.studio/">astron.retroverse.studio</a>. It works on your own computer or phone, and nobody gets your birthday.</p>
<h3>Are you a bit of both?</h3><p>Not by the rules. The Sun is in one sign or the other, as you are in one room or the other, even if you are standing in the door.</p>
<p>But read both. If you have been told all your life that you are a Leo, and it comes out as Virgo, you do not have to change. You may have grown into it.</p>
<h3>Newspapers</h3><p>They print fixed dates, because there is only room for one. In about half the years, somebody born on the first or the last of them has been reading the wrong paragraph.</p>
<h3>South of the Equator</h3><p>The signs are the same, but the seasons are not. Where this book says midwinter, you were on the beach. Most of the people who made this up had never been there. You are allowed to be amused by that.</p>"""),
        ("twelve", "twelve", """<div><h2>The signs</h2><p class="part">Twelve of them, from March to March</p><p>Each one opens with its real stars, joined up as people have joined them. North is at the top. The dotted line is the road that the Sun takes.</p><p>The first page of words is what it means. The next is what it means when something else is there, and the last is about the stars themselves. That part is true.</p></div>"""),
    ]


def after():
    ten = [("sun", "Who you are", "A month"), ("moon", "How you feel", "Two days and a bit"), ("mercury", "How you think and talk", "About three weeks"), ("venus", "What you love", "About four weeks"), ("mars", "What you do about it", "About two months"), ("jupiter", "Where you want more", "A year"), ("saturn", "What you have to learn", "Two and a half years"), ("uranus", "Where you will not be told", "Seven years"), ("neptune", "What you dream of", "Fourteen years"), ("pluto", "What gets turned over", "Twelve to thirty years")]
    back = SKY["back"]
    return [
        ("ten", "", f"""<h2>Ten wanderers</h2><p class="part">Part two: the planets</p><p>Nearly everything in the night sky stays in its pattern. These do not. <i>Planet</i> comes from a Greek word for a wanderer. Astrology counts the Sun and the Moon in with them, because from here they wander too.</p>
<table class="plain ten"><tr><th></th><th></th><th>It is said to be</th><th>In each sign for</th></tr>{"".join(f"<tr><td>{g(BODY[b])}</td><th>{b.capitalize()}</th><td>{w}</td><td>{t}</td></tr>" for b, w, t in ten)}</table>
<h3>The quick ones are you</h3><p>The first five move fast, so where they were belongs to your birthday, or to your week. These are the ones to read first, and there is a line for each of them in every sign.</p>
<h3>The slow ones are your class at school</h3><p>From Jupiter on, you share them with people of your age. Pluto was in the same sign for everybody you were in the playground with. So the signs have one line for all the slow ones, and it is about an age-group. It is not about you, however much it hurts.</p>"""),
        ("sun", "", f"""<h2>{g(BODY["sun"])} The Sun</h2><p class="part">Who you are</p><p>This is the one that people mean by "my sign". It is what you are like with the curtains open: what you are for, and what you would do if nobody needed you to do anything else.</p>
<p>It is also the one that most people have read about since they were nine. So they may have grown a bit like it on purpose.</p>
<h3>What to ask</h3><p>What do you do that makes you lose track of the time?</p>
<h3>Where it is</h3><p>It moves about one degree each day, and there are 360 of them. That is probably why there are 360. The year was near enough, and it divides nicely.</p>
<p>The Sun does not really go round us, of course. We go round it. But if you walk round a lamp-post, it passes in front of one house after another, and you could call that the lamp-post moving. Astrology is about what it looks like from here.</p>
<h3>It is not all in a hurry</h3><p>The Earth’s path is not quite a circle. In early July we are furthest away, and going slowest, so the Sun takes 31 and a half days to get through Cancer. It is through Capricorn in 29 and a half. If you want a sign with more people in it, Cancer has two extra days to do it in.</p>
<h3>What is really there</h3><p>It is a star. All the others are the same sort of thing, a long way off. More than a hundred Earths would fit across it.</p>"""),
        ("moon", "", f"""<h2>{g(BODY["moon"])} The Moon</h2><p class="part">How you feel</p><p>The Moon is what you are like at home, with your shoes off. It is what you need when you are tired, and what makes you feel safe. The people you live with know your Moon better than your Sun.</p>
<p>If your sign has never seemed to fit you, read the line for your Moon. It is often the one that makes people go quiet.</p>
<h3>What to ask</h3><p>When you were small and upset, what helped? What do you do now instead?</p>
<h3>It is quick</h3><p>It gets round the whole zodiac in 27.3 days, so it is only in each sign for a little over two. The date may not be enough. If it changed sign on your day, then you need the time as well. Or read both, and see which one your sister laughs at.</p>
{moons()}<p>That is how it looks from the north. From the south it is the other way round, and from the Equator it lies on its back. It takes 29.5 days from new to new. That is two more than it takes to go round, as the Sun has moved on in the meantime and has to be caught up.</p>
<h3>What is really there</h3><p>Dust, and footprints. It keeps the same face to us all the time. It looks almost exactly as wide as the Sun, and that is luck, and it is why there are eclipses.</p>"""),
        ("pencil", "", f"""<h2>Find your Moon with a pencil</h2><p>You will need the page opposite. It takes three numbers and some taking away.</p>
<ol><li>Find the number for your <b>year</b>.</li><li>Find the number for your <b>month</b>.</li><li>Add them together, and add the <b>day</b>.</li><li>If it is more than 82, take away <b>82</b>. If not, but it is more than 55, take away <b>55</b>. If not, but it is more than 27, take away <b>27</b>. Do this once.</li><li>Look up what is left.</li></ol>
<h3>George, for example</h3><p>He was born on 19 October 1985.</p>
<table class="sum"><tr><th>The year, 1985</th><td>{PG[0]}</td></tr><tr><th>The month, October</th><td>{PG[1]}</td></tr><tr><th>The day</th><td>19</td></tr><tr><th>All together</th><td>{PG[2]}</td></tr><tr><th>Take away 27</th><td>{PG[3]}</td></tr><tr class="all"><th>And {PG[3]} is</th><td>{sign(PG[4])}</td></tr></table>
<h3>Is it right?</h3><p>About three times in four. We tried it on every day from 1930 to 2035. When it is wrong, the Moon was in the sign next door, so read those too. It is quite easy to tell which side: if it is wrong, then it will be the one that you like less.</p>
<h3>Why does it work?</h3><p>The Moon comes back to the same place in a little over 27 days. The numbers are how far through its round it was, counted in days. It wobbles on the way, and a table this small cannot keep up. ASTRON can, but it is not nearly as satisfying.</p>"""),
        ("moontable", "", f"""<h2>The Moon table</h2><h3>The year</h3><table class="years"><tr><th></th>{"".join(f"<th>{n}</th>" for n in range(10))}</tr>{"".join(f"<tr><th>{d}_</th>" + "".join(f"<td>{SKY['moon']['year'].get(str(d * 10 + n), '')}</td>" for n in range(10)) + "</tr>" for d in range(193, 204))}</table>
<h3>The month</h3><table class="years"><tr>{"".join(f"<th>{m}</th>" for m in MONTHS)}</tr><tr>{"".join(f"<td>{v}</td>" for v in SKY["moon"]["month"])}</tr></table>
<h3>What is left</h3><ul class="left">{"".join(f"<li><b>{', '.join(str(k + 1) for k, v in enumerate(SKY['moon']['strip'][:28]) if v == i)}</b> {sign(s)}</li>" for i, s in enumerate(SIGNS))}</ul>
<p>For 1985, look along the row 198_ until you are under the 5. It says {PG[0]}.</p>"""),
        ("mercury", "", f"""<h2>{g(BODY["mercury"])} Mercury</h2><p class="part">How you think and talk</p><p>Mercury is the messenger. It is your voice, your jokes, your handwriting, and whether you read the instructions. It is how you learn, and how you argue.</p>
<h3>What to ask</h3><p>Do you know what you think before you say it, or after?</p>
<h3>Where it is</h3><p>It is closer to the Sun than we are, so from here it never gets far away from it. It is always in <b>your Sun’s sign, or the one next door</b> on either side. About half of us have the two together. So if you do not know yours, you have only three to read.</p>
<h3>When it goes backwards</h3><p>You will have heard about this. Three or four times a year, for about three weeks, Mercury seems to go the wrong way. People say that it is why the train was late, and why they wrote to their old boyfriend.</p>
<p>It is backwards for about one day in five. So one person in five was born with it like that, and they learned to talk just the same. It is not really going backwards, either. Page @backwards@ is about that.</p>
<h3>What is really there</h3><p>A small, grey, battered world, with no air to speak of. A year there is 88 of our days long. From one sunrise to the next is 176. So every day lasts for two years, and it is over 400 degrees by lunch. Nobody has ever been on time.</p>"""),
        ("venus", "", f"""<h2>{g(BODY["venus"])} Venus</h2><p class="part">What you love</p><p>Venus is what you like, and how you go about getting nearer to it. That is people, and it is also wallpaper, music, puddings and money.</p>
<h3>What to ask</h3><p>How would somebody know that you liked them?</p>
<h3>Where it is</h3><p>Never more than <b>two signs</b> from your Sun. If somebody tells you that they are an Aries with Venus in Libra, one of you has made a mistake.</p>
{venus_flower()}<p>This is the path of Venus as it goes round you for eight years. We did not draw it to be pretty. In eight of our years it goes round the Sun thirteen times, almost exactly, and so it ends up nearly where it began, and does it again.</p>
<h3>What is really there</h3><p>It is the brightest thing in the sky after the Sun and the Moon, and it is lovely. It is also over 460 degrees, all day and all night, under a sky of thick cloud. Do not go there with anybody you are fond of.</p>"""),
        ("mars", "", f"""<h2>{g(BODY["mars"])} Mars</h2><p class="part">What you do about it</p><p>Mars is how you go and get things. It is your temper, and your energy, and what you are like in a queue. Everybody has one. In some people it is wearing a cardigan.</p>
<h3>What to ask</h3><p>When you are angry, who finds out first?</p>
<h3>Where it is</h3><p>It can be in any sign, wherever your Sun is. It stays for less than two months as a rule. But about every two years it slows down, turns, and loops the loop, and then it may be in one sign for half a year. There was one early in 2027, in Leo and Virgo:</p>
{mars_loop()}<p>There are five days between the dots. This loop gave astronomers a great deal of trouble for two thousand years. In 1609 Johannes Kepler worked out from it that planets do not go in circles. He also did horoscopes, for the money.</p>
<h3>What is really there</h3><p>A cold desert. The red is rust. A day there is 24 hours and 39 minutes, so you would get a short lie-in every morning. It has a mountain nearly 22 kilometres high, and nobody to be cross with.</p>"""),
        ("jupiter", "", f"""<h2>{g(BODY["jupiter"])} Jupiter</h2><p class="part">Where you want more</p><p>Jupiter is said to be your luck. It is where you are generous, and where you think that one more will not hurt. It is faith, travel, and second helpings. The word <i>jovial</i> comes from him.</p>
<h3>What to ask</h3><p>What have you never regretted spending money on?</p>
<h3>Where it is</h3><p>It takes nearly twelve years to get round, so it spends about a year in each sign. Everybody in your class had one of the same two.</p>{jupiter_years()}
<p>It comes back to where it was when you are nearly 12, nearly 24, nearly 36, and so on. Books say that those are years when a door opens. They are also the year you change schools, and the year you leave college, so it may have had some help.</p>
<h3>What is really there</h3><p>It is the big one. It weighs about two and a half times as much as all the other planets put together, and it is mostly gas. In 1610 Galileo saw that it had four moons of its own, going round <i>it</i> and not us. That was awkward for a number of people. You can see them yourself with good binoculars, if you lean on a wall.</p>"""),
        ("saturn", "", f"""<h2>{g(BODY["saturn"])} Saturn</h2><p class="part">What you have to learn</p><p>Saturn is the teacher whom you thanked twenty years later. It is work, time, rules, and the word no. Where it sits is where things do not come easily, and where you end up being good at it because you had to.</p>
<h3>What to ask</h3><p>What did you find hard, that people now ask you to help them with?</p>
{saturn()}<h3>The one at 29</h3><p>Saturn takes 29 and a half years to get round. So a little before you are 30, it comes back to where it was. It is called the <b>Saturn return</b>. You are supposed to grow up, all at once.</p>
<p>Everybody gets one, at the same age. It is also when people get married, get divorced, look at their job, and have a birthday with a nought in it. George’s was on 25 November 2014, and he bought a proper coat. There is another at 59, when you are allowed to take it off.</p>
<h3>What is really there</h3><p>It has the best rings in the business. They are made of ice, in pieces. It is lighter than water, so it would float, if you had the bath. For thousands of years it was the last planet there was, and the end of everything. That may be how it got its reputation.</p>"""),
        ("outer", "", f"""<h2>The three late ones</h2><p>No ancient astrologer had a word to say about these, because nobody knew that they were there. So their meanings are modern. You could say that they were made up. You could say that about the others too, but it was longer ago.</p>
<h3>{g(BODY["uranus"])} Uranus <small>Where you will not be told</small></h3><p>William Herschel found it from his garden in Bath, on 13 March 1781. It was the first new planet that anybody had ever found. He wanted to call it after King George. It rolls round the Sun lying on its side, and it takes 84 years. So it stands for surprises, rebels and inventions.</p>
<h3>{g(BODY["neptune"])} Neptune <small>What you dream of</small></h3><p>This one was found with a pencil. Uranus was not keeping to its path, and Urbain Le Verrier worked out where something must be pulling at it. In Berlin, in September 1846, Johann Galle pointed a telescope there, and it was within one degree. It takes 165 years. It stands for dreams, the sea, and mist, and not for sums, which seems ungrateful.</p>
<h3>{g(BODY["pluto"])} Pluto <small>What gets turned over</small></h3><p>Clyde Tombaugh found it in 1930. It takes 248 years, so nobody has ever had theirs come back. It stands for power, endings, and what is under the ground.</p>
<p>In 2006 astronomers decided that it was not a proper planet. Astrologers kept it. In 2015 a spacecraft went past, and it turned out to have a large pale patch in the shape of a heart.</p>"""),
        ("slow", "", f"""<h2>Where the slow ones were</h2><p>Find your birthday. If it is in a gap between two lines, the planet was going back and forth over the join, and you will need ASTRON to tell you.</p>
{stay_table("saturn", "Saturn")}{stay_table("uranus", "Uranus")}{stay_table("neptune", "Neptune")}{stay_table("pluto", "Pluto")}
<p>Then look up the last line on the "somewhere else" page for that sign. It is about you and everybody else in the photograph.</p>"""),
        ("jupitertable", "", f"""<h2>Where Jupiter was</h2><p>It is in a new sign about once a year. As before, a gap means that it was going back and forth.</p>{stay_table("jupiter", "Jupiter")}"""),
        ("backwards", "", f"""<h2>Going backwards</h2><p>Every planet does it, except the Sun and the Moon. For a few weeks or months it slows down, stops, and goes the other way against the stars. Then it stops again and carries on. The word is <b>retrograde</b>.</p>
<h3>It is you</h3><p>You are in a fast car on the inside of a bend, and you overtake a slow one. For a moment it seems to slide backwards past your window. It has not. It is only that you were passing. We do that to Mars about every two years, and to Jupiter every year. Mercury does it to us.</p>
<table class="plain"><tr><th></th><th>Going backwards for</th></tr>{"".join(f"<tr><th>{g(BODY[b])} {b.capitalize()}</th><td><span class='bar' style='width:{back[b]:.0f}mm'></span> {back[b]:.0f} days in 100</td></tr>" for b in TEN[2:])}</table>
<h3>What it is said to mean</h3><p>If one was going backwards when you were born, then that side of you is said to work inwards. Mercury backwards thinks before it talks. Venus backwards is slow to say that it likes you.</p>
<p>Look at the bottom of the table. The far ones are backwards for four days in ten. If it meant that something was wrong with you, then something would be wrong with nearly everyone. That may well be so, but it would not be Neptune’s fault.</p>
<h3>Should you sign a contract?</h3><p>Read it first. That goes for all the other weeks as well.</p>"""),
        ("homes", "", f"""<h2>At home, and away</h2><p>Each sign belongs to a planet, which is called its <b>ruler</b>. When a planet is in its own sign, it is at home, and can put its feet up. When it is in the sign opposite, it is away from home, and has to ask where things are.</p>
<table class="plain"><tr><th>The sign</th><th>Belongs to</th><th></th><th>The sign</th><th>Belongs to</th></tr>{"".join(f"<tr><th>{sign(SIGNS[i])}</th><td>{RULER[i]}</td><td></td><th>{sign(SIGNS[i + 6])}</th><td>{RULER[i + 6]}</td></tr>" for i in range(6))}</table>
<p>Each row is a pair of opposites. So Mars is at home in Aries, and away in Libra. Where there are two names, the first is the old one. The second was moved in after the late planets were found, and the first has not been asked how it feels about it.</p>
<h3>Honoured guests</h3><p>There is also one sign for each of the old seven where they are said to be a guest of honour. The Sun has Aries, the Moon Taurus, Mercury Virgo, Venus Pisces, Mars Capricorn, Jupiter Cancer, and Saturn Libra. In the sign opposite to that, nobody has heard of them.</p>
<h3>Is it bad to be away?</h3><p>No. It is more work. George has his Sun in Libra, opposite the place where it is honoured. The old word for it is that it is in its <i>fall</i>. He says that he has not noticed. The Moon in Capricorn is not at home either, but he would not mention that.</p>
<h3>Your chart has a ruler too</h3><p>It is the planet that your rising sign belongs to. That is on the next page.</p>"""),
        ("rising", "", f"""<h2>What was coming up</h2><p class="part">Part three: the time and the place</p><p>The whole sky goes round once a day. So at any moment, one of the twelve signs is just coming up over the eastern edge of the world. The one that was doing it when you were born is your <b>rising sign</b>. Books call it the Ascendant.</p>
<p>It is said to be your front door. It is how you come into a room, and what people think you are like until they know you. Your Sun is who opens it.</p>
<h3>You need the time</h3><p>Try the birth certificate, though in many places it does not say. Then try your mother. A sign takes about two hours to come up, on average, so "just before lunch" is a good deal better than nothing.</p>
<h3>They are not all the same</h3><p>Some signs come up at a slant and are soon done. Others take ages. It depends on how far you are from the Equator.</p>{rises()}
<p>In Leeds, Pisces is up in 47 minutes, and Libra takes nearly three hours. So there are not many people from Leeds with Pisces rising, and George is one of them. In Australia it is the other way about.</p>
<h3>A quick way</h3><p>Around sunrise, your rising sign is the same as your Sun sign. Around sunset it is the one opposite. For the rest of the day, use the tables on the next page.</p>"""),
        ("risingtable", "", f"""<h2>The rising table</h2><p>Your Sun sign is down the side, and the hour you were born is along the top. 0 is midnight and 13 is one in the afternoon. <b>If the clocks were on summer time, take off an hour first.</b></p>
<h3>Northern Europe, Canada <small>made for 52° north</small></h3>{rising_table("north")}
<h3>The United States, Southern Europe, Japan <small>38° north</small></h3>{rising_table("middle")}
<h3>Australia, New Zealand, South Africa <small>34° south</small></h3>{rising_table("south")}
<p>It is right about three times in four, and otherwise it is the sign next door. It does less well where the clocks are far from the Sun, as in Argentina.</p>"""),
        ("rooms", "", """<h2>Twelve rooms</h2><p>The last thing that the time gives you is the <b>houses</b>. The sky is cut into twelve again, and this time it is not by the stars. It is by where things were when you were born: coming up, high overhead, going down, or under the floor. Each part is about a piece of your life. We think of them as rooms.</p>
<dl class="rooms"><dt>1 &nbsp;The front door</dt><dd>You, as you arrive. Your looks, your manner, your hat.</dd><dt>2 &nbsp;The larder</dt><dd>What you have. Money, things, and what you think you are worth.</dd><dt>3 &nbsp;The street</dt><dd>Brothers, sisters, neighbours, errands, and talk over the wall.</dd><dt>4 &nbsp;The kitchen</dt><dd>Home, and the home that you came from. Your parents are in here.</dd><dt>5 &nbsp;The garden</dt><dd>Play. Children, romance, hobbies, showing off.</dd><dt>6 &nbsp;The shed</dt><dd>Work that has to be done every day. Health, habits, and the dog.</dd></dl>
<p>If there is nothing in one of yours, it does not mean that you will have no money, or no children. There are twelve rooms and only ten planets, so everybody has some empty ones. It is just quiet in there.</p>"""),
        ("rooms2", "", f"""<h2>And the other six</h2>
<dl class="rooms"><dt>7 &nbsp;The other chair</dt><dd>The other person. Wives, husbands, partners, best friends, and enemies whom you have kept up with.</dd><dt>8 &nbsp;The cellar</dt><dd>What you share and do not discuss. Debts, wills, sex, death, and trust.</dd><dt>9 &nbsp;The road out</dt><dd>Far away. Journeys, college, belief, and foreign food.</dd><dt>10 &nbsp;The roof</dt><dd>What people can see from the street. Your job, and your name.</dd><dt>11 &nbsp;The long table</dt><dd>Friends, clubs, and what you hope for.</dd><dt>12 &nbsp;The attic</dt><dd>Being alone. Dreams, secrets, and boxes that nobody has opened.</dd></dl>
<h3>How to read one</h3><p>Say the planet, then the sign, then the room. <i>Venus, in Gemini, by the front door:</i> she loves talking, and she does it as soon as she arrives. That is Nell. She does.</p>
<h3>The four corners</h3><p>Four edges matter more than the others. They are where the first room begins (what was <b>rising</b>), the seventh (what was going down), the tenth (the <b>top</b> of the sky), and the fourth (the bottom). If a planet is close to one of them, it is said to be loud.</p>
<p>George has four of his ten in the other chair. He is a man who is always waiting to see what somebody else would like.</p>"""),
        ("cutting", "", f"""<h2>Seven ways to cut a cake</h2><p>Everybody agrees that there are twelve rooms. Nobody agrees where the walls go. ASTRON will do it in seven ways, and here are three.</p>
<h3>Whole signs</h3><p>The oldest, as far as anyone knows. The sign that was rising is the first room, all of it. The next sign is the second. You cannot get it wrong, and you do not need the exact minute.</p>
<h3>Equal</h3><p>Every room is 30 degrees, but they start from the exact degree that was rising.</p>
<h3>Placidus</h3><p>The walls go by <i>time</i>, and so the rooms are of different sizes. It is named after a monk in the 1600s, who had not invented it. It is the one that most Western astrologers use now. It breaks down near the poles, where some signs never come up. If you were born in the north of Norway, choose another.</p>
<table class="plain"><tr><th>George’s</th><th>Whole signs</th><th>Equal</th><th>Placidus</th></tr>{"".join(f"<tr><th>{g(BODY[b])} {b.capitalize()}</th>" + "".join(f"<td>{SKY['systems'][k]['houses'][b]}</td>" for k in ("wholeSign", "equal", "placidus")) + "</tr>" for b in TEN[:5])}</table>
<p>So his Sun is in the other chair or in the cellar, depending on whom you ask. ASTRON’s others are Koch, Campanus, Regiomontanus and Porphyry.</p>
<h3>Which should you use?</h3><p>On paper, whole signs, as you can do it on your fingers. On the screen, ASTRON gives you Placidus unless you change it, and that is what Nell uses. Pick one before you look, and not the one where you are rich.</p>"""),
        ("notime", "", """<h2>If nobody knows the time</h2><p>A lot of people never find out. It was busy, and nobody wrote it down. You can still do most of it.</p>
<h3>What you keep</h3><ul><li>The Sun, unless you were born on a join.</li><li>Mercury, Venus, Mars and all the slow ones, nearly always.</li><li>The angles between them, which are on the next pages.</li><li>The Moon, more often than not. If it changed sign on your day, read both.</li></ul>
<h3>What you lose</h3><p>The rising sign, and all the rooms. ASTRON leaves them out if you do not give it a time. Some other programs put in noon without telling you, and then read you your front door. It is somebody else’s.</p>
<h3>Ask sideways</h3><p>Nobody remembers "ten past four". They do remember other things. Was it dark? Had the others gone to school? What was on the radio? Did Dad miss his dinner? You can get a birth time to the nearest hour out of most families with cake.</p>
<h3>Guessing backwards</h3><p>Some astrologers take the big days in your life, and look for the birth time that fits them best. It is called <b>rectification</b>. ASTRON can do that as well, and it says plainly that it is a guess. If you try enough times of day, something is bound to fit. That is worth remembering about a good many things.</p>
<h3>Adopted, or not sure of the day?</h3><p>Then choose one. Plenty of people have a birthday that was given to them with love, and it works just as well as the others. This book means that kindly, and also exactly.</p>"""),
        ("angles", "", f"""<h2>How they get on</h2><p class="part">Part four: the angles</p><p>The planets in your chart are not alone. Some of them are on good terms, and some are not speaking. It goes by how far apart they are on the wheel. Books call this an <b>aspect</b>.</p>
<p>The easy way is to count signs, the short way round. There are only seven answers.</p>
<div class="rings">{"".join(f'<div>{pair_ring(d)}<b>{d}. {n}</b><small>{old}</small></div>' for d, n, old in ((0, "Twins", "Conjunction"), (1, "Neighbours", "Semi-sextile"), (2, "Good friends", "Sextile"), (3, "Sparks", "Square")))}</div>
<h3>0. Twins</h3><p>In the same sign. They do everything together, and cannot tell which of them had the idea.</p>
<h3>1. Neighbours</h3><p>Next door, with nothing in common but the fence. They nod.</p>
<h3>2. Good friends</h3><p>It works, if you ring them up. If you do not, they will not mind, and nothing will happen.</p>
<h3>3. Sparks</h3><p>They get in each other’s way. It is uncomfortable, and it is where most of the energy comes from. People with no sparks at all are said to be very peaceful, and to have a half-built boat.</p>"""),
        ("angles2", "", f"""<div class="rings three">{"".join(f'<div>{pair_ring(d)}<b>{d}. {n}</b><small>{old}</small></div>' for d, n, old in ((4, "In tune", "Trine"), (5, "A puzzle", "Quincunx"), (6, "Opposites", "Opposition")))}</div>
<h3>4. In tune</h3><p>The same kind of stuff: fire with fire, water with water. It comes so easily that you may never have noticed you were good at it.</p>
<h3>5. A puzzle</h3><p>They have no language in common. You can live with it for years, and be very fond of it, and never once explain it to a guest.</p>
<h3>6. Opposites</h3><p>Two ends of one see-saw. Each of them has what the other needs. It is not a quarrel. It only sounds like one through a wall.</p>
<h3>Signs or degrees?</h3><p>Counting signs is the old way, and you can do it at a bus stop. Most astrologers now measure the angle in degrees, and only count it if it is close. The closer it is, the louder. How close is close enough is called the <b>orb</b>, and it is a matter of taste. ASTRON allows 8 degrees for twins and opposites, 7 for in tune and for sparks, and 4 for good friends.</p>
<p>So a chart has a web of lines in the middle. Do not try to read them all. Find the closest two or three, and leave the rest. If you give everything a meaning, you will have said nothing, and it will have taken all evening.</p>
<h3>Which are the good ones?</h3><p>Old books say 2 and 4 are lucky, and 3 and 6 are not. But ask anybody how they got to be good at something. They will tell you about a 3.</p>"""),
        ("skies", "", f"""<h2>Other people’s skies</h2><p class="part">Part five: the styles</p><p>So far this has been the ordinary Western way. There are others. Here is one man on one afternoon, looked up in two of them.</p>
<table class="plain"><tr><th>George Ash</th><th>Western</th><th>Indian</th></tr>{"".join(f"<tr><th>{g(BODY[b])} {b.capitalize()}</th><td>{sign(G['at'][b]['sign'])}</td><td>{sign(SKY['georgeStars']['at'][b]['sign'])}</td></tr>" for b in TEN[:7])}<tr><th>Rising</th><td>{sign(G["rising"])}</td><td>{sign(SKY["georgeStars"]["rising"])}</td></tr></table>
<p>It is the same sky. Nobody has made a mistake. They have begun counting from different places, and the next page is about why.</p>
<h3>What there is</h3><ul><li><b>The newspaper</b> uses the Sun, and nothing else. Page @paper@.</li><li><b>Modern Western</b> has all ten, and it is about what you are like. That is most of this book.</li><li><b>Old Western</b> has seven, and whole signs. It was about what would happen to you. Page @older@.</li><li><b>Indian</b> goes by the stars, and by the Moon, and never stopped. Page @india@.</li><li><b>Chinese</b> goes by the year, and is another thing altogether. Page @older@.</li></ul>
<h3>Whose are they?</h3><p>The Indian and Chinese ways are part of living traditions. Two pages in a beginner’s book are a look in at the window. If somebody near you was brought up with one, ask them. There may be tea.</p>"""),
        ("seasons", "", f"""<h2>By the seasons, or by the stars?</h2><p>When the signs were first drawn up, there was no difference. The part of the sky called Aries was where the stars of Aries were. But the Earth wobbles, and since then they have slid apart, by one degree every 72 years. It is now {SKY["ayanamsa"]["2026"]:.0f} degrees, by the count that is used most in India.</p>{wobble()}
<h3>By the seasons</h3><p>Aries starts at the March equinox, whatever stars are behind it. The signs are parts of the <i>year</i>. Western astrology does this. The word is <b>tropical</b>, and it has nothing to do with palm trees.</p>
<h3>By the stars</h3><p>Aries starts where the stars do. The signs are parts of the <i>sky</i>. Most Indian astrology does this. The word is <b>sidereal</b>, from the Latin for a star.</p>
<h3>What happens to you</h3><p>If you go by the stars, about four people in five move back by one sign. Nell is a Taurus here and an Aries there. George was born late in Libra, and he stays where he is.</p>
<h3>But which am I really?</h3><p>On the day you were born, the Sun was in one place, and nobody disagrees about that place. You are asking what it is called. Taurus is the name of a month of blossom on one side, and the name of a patch of stars on the other. You can be both.</p>"""),
        ("india", "", f"""<h2>The Indian way</h2><p class="part">Jyotisha</p><p>The name comes from a word for light. It is very old, it is still in daily use, and it has a great many books in it. These are the parts that a beginner will notice.</p>
<h3>It goes by the stars</h3><p>Take about 24 degrees off everything on the last few pages. In ASTRON, choose <b>Sidereal</b>, and then Lahiri, which is the starting point named after the astronomer N. C. Lahiri.</p>
<h3>The Moon comes first</h3><p>If you ask an Indian friend for their sign, they may well tell you their Moon’s. George is a Libra in London. In Delhi he would say Sagittarius.</p>
<h3>Whole signs</h3><p>The rooms are simply counted from the sign that was rising. The chart is drawn as a square, or as a diamond with corners, and not as a wheel.</p>
<h3>Nine, and not ten</h3><p>There are the seven that you can see, and then <b>Rahu</b> and <b>Ketu</b>. You cannot see those. They are the two points where the Moon’s path crosses the Sun’s, and eclipses happen near them. The late planets are usually left out.</p>
<h3>Charts inside charts</h3><p>Each sign can be cut into smaller parts, and each part is given a sign of its own. So you get a second chart, and a third. The best known cuts each sign into nine, and it is looked at for marriage. In that one, George’s Sun is in Libra again. He has now been a Libra three times, and still cannot decide where to have lunch.</p>"""),
        ("india2", "", f"""<h2>The Moon’s 27 houses</h2><p>The Moon takes 27 days and a bit to get round. So in India the sky is also cut into 27, and the Moon sleeps in a new place each night. They are called the <b>nakshatras</b>, and each of them has its own stars, its own god, and its own picture.</p>
<p>George’s Moon was in the 20th, which is called Purva Ashadha. Its picture is a fan, or an elephant’s tusk, and it belongs to Venus.</p>
<h3>Your life in nine parts</h3><p>That is where the clever part begins. The house that your Moon was in says which planet looks after the first part of your life. Then the others take their turns, always in the same order. All nine of them come to 120 years, which is a polite length for a life.</p>
<table class="plain"><tr><th>Looked after by</th><th>For</th><th>George</th></tr>{"".join(f"<tr><th>{n}</th><td>{y} years</td><td>{when(a) if k else 'he was born in it'} to {when(b)}</td></tr>" for k, ((_, a, b), n, y) in enumerate(zip(SKY["dashas"], ("Venus", "The Sun", "The Moon", "Mars", "Rahu"), (20, 6, 10, 7, 18))))}</table>
<p>After those come Jupiter for 16, Saturn for 19, Mercury for 17, and Ketu for 7. The first one is cut short, as the Moon was already part of the way through.</p>
<p>So the question in India is not only "what am I like?" It is "what time is it?" That is a good question whoever is asking.</p>
<h3>A thing to try</h3><p>Do yours, in ASTRON. Look at the dates when one hands over to another, and ask what else was happening. You will find something. Then try it with the dates of somebody you do not know, and see if you find something there too.</p>"""),
        ("paper", "", """<h2>The one in the newspaper</h2><p>This is the only astrology that most people ever see, and it is the youngest.</p>
<p>In August 1930 the <i>Sunday Express</i> in London wanted something about the new Princess Margaret, who was three days old. A famous fortune teller was not free, so his assistant did it. His name was R. H. Naylor. He wrote about the princess, and then added a few words for everybody else with a birthday that week.</p>
<p>The readers wrote in for more. So it had to work for all of them, every week, in one column. You cannot ask a million people what time they were born. But they all know their birthday. So it goes by the Sun, and there are twelve little paragraphs.</p>
<h3>How it is done</h3><p>The writer pretends that your Sun sign was rising. Then the sign that comes after it is your second room, and so on, and they see which of today’s planets is where. So "money is on your mind" may be there because something has gone into the second room from your sign. It is a real method. It is just a very big net.</p>
<h3>A twelfth of everybody</h3><p>If the paper says that a Gemini will meet a tall stranger on Tuesday, that is nearly seven hundred million people. There are not enough strangers.</p>
<h3>Try this</h3><p>Cut out all twelve, and cut off the names. Ask somebody to find the one that was meant for them, last week. By luck alone they will be right one time in twelve.</p>
<p>It is still worth reading. For a quarter of a minute, over breakfast, somebody asked you how things were going.</p>"""),
        ("older", "", """<h2>An older one, and a different one</h2><h3>The old Western way</h3><p>For most of its life, Western astrology was not about your personality. It was about what would happen to you, and if the ship would come in. Kings paid for it.</p>
<p>It has made a come-back lately. If you want to try it, you should</p>
<ul><li>use only the seven that you can see, and leave out the late three;</li><li>use whole signs for the rooms;</li><li>give Scorpio back to Mars, Aquarius to Saturn, and Pisces to Jupiter;</li><li>ask if you were born by <b>day or by night</b>. By day, the Sun, Jupiter and Saturn are said to be on your side. By night, it is the Moon, Venus and Mars.</li></ul>
<p>George was born with the Sun still up, so he is a day person. He is asleep by ten.</p>
<h3>The Rat, the Ox and the others</h3><p>The twelve Chinese animals are not signs in the sky. They go by the <b>year</b>, one each, and then round again: Rat, Ox, Tiger, Rabbit, Dragon, Snake, Horse, Goat, Monkey, Rooster, Dog, Pig.</p>
<p>The year does not begin on 1 January. It begins at the Chinese New Year, which can be from 21 January to 20 February. So if you were born in the first weeks of the year, you may be the animal before the one in the list.</p>
<p>George is an Ox and Nell is a Dragon. There is a great deal more in it than the year. There are five elements as well, and the month, the day and the hour have animals too. ASTRON does not do it, but there is a machine beside it that does. It is called BESTION, and it is at <b>bestion.retroverse.studio</b>.</p>"""),
        ("now", "", f"""<h2>What is it doing now?</h2><p>Your chart is a photograph. But they did not stop when it was taken. The planets of today go over the places in your photograph, and when one of them gets to one of yours, it is called a <b>transit</b>.</p>
<h3>How to read one</h3><p>Today’s planet is the visitor. The one in your chart is the person who opens the door. The angle says how it goes.</p>
<p>Here is George on 6 March 2027. Neptune was at 3 degrees of Aries. His Venus is at 3 degrees of Libra. That is straight across the wheel, and only half a degree out. So a dream is on the step, and what he loves has gone to see who it is. An old book would tell him that he may not be seeing somebody quite as they are.</p>
<p>It could be said on most days about most people. But he did sit and think about it.</p>
<h3>Quick ones and slow ones</h3><ul><li><b>The Moon</b> goes over everything you have every month. If you write down your mood for a month, you can see if it follows. Hardly anybody ever does this.</li><li><b>The Sun</b> comes to each of your planets on the same day every year.</li><li><b>Saturn and beyond</b> may stay for a year. These are the ones that books are written about.</li></ul>
<h3>The trouble with it</h3><p>On any day there will be about ten visitors at your door. Some are easy and some are not. If you look at what happened first, and then go through the list, you will always find one to blame. To do it fairly, write down what you expect <b>before</b>. Put it in an envelope.</p>"""),
        ("returns", "", f"""<h2>Birthdays, and a day for a year</h2><h3>Your real birthday</h3><p>On your birthday the Sun comes back to exactly where it was. But a year is not a whole number of days, so it is not at the same time, and it may not be on the same date. George’s in 2027 is on 19 October, at six minutes to nine in the evening. He had better not cut the cake at lunch.</p>
<p>You can draw a chart for that minute, and read it as the weather for your year. It is called a <b>solar return</b>. Some people travel, so as to be in a luckier town when it happens. The airlines have no opinion.</p>
<h3>Everything comes back</h3><table class="plain"><tr><th>{g(BODY["moon"])} The Moon</th><td>every 27 days</td></tr><tr><th>{g(BODY["mars"])} Mars</th><td>about every two years</td></tr><tr><th>{g(BODY["jupiter"])} Jupiter</th><td>when you are nearly 12, 24, 36, 48</td></tr><tr><th>{g(BODY["saturn"])} Saturn</th><td>at 29, and at 59</td></tr><tr><th>{g(BODY["uranus"])} Uranus</th><td>at 84. You are half way at about 42, and may buy a motorbike</td></tr></table>
<h3>A day for a year</h3><p>This one is odd, and a lot of people love it. Look at the sky <i>one day</i> after you were born, and it is said to be about when you were one. Look twenty days after for when you were twenty. So your whole life is folded up in your first three months. It is called a <b>progression</b>.</p>
<p>George was 41 in March 2027. So you look at the sky 41 days after he was born, and by then the Sun had got to Sagittarius, two signs on. He has been a Sagittarius underneath for seven years or so, and has never told anybody. He did buy a map.</p>
<h3>Is there any reason for it?</h3><p>No. It is a rhyme between a day and a year. But it is one of the prettier ones.</p>"""),
        ("choose", "", """<h2>Which one is right?</h2><p>People ask this. Two astrologers with the same birthday in front of them may use different signs, different rooms and different angles, and tell you different things. They cannot all be right.</p>
<p>Nobody has found a way to choose between them, because that would mean checking what they say against what happens. When people have done that, none of them came out ahead.</p>
<h3>How to choose, then</h3><p>Choose before you see the answer. Once you have seen it, you will like the one that says you are deep.</p>
<ul><li>If you are starting, do what this book does: Western, and by the seasons. For the rooms, use whole signs if you are counting, and Placidus if the computer is.</li><li>If your family has a way of its own, use that. It has your grandmother in it.</li><li>If you like the real sky, and it annoys you that Aries is not in Aries, go by the stars.</li><li>If you like things to be old, use the seven, with day and night.</li></ul>
<h3>In ASTRON</h3><p>All of these are a click apart: tropical or sidereal, and seven kinds of rooms. It is made that way so that you can see for yourself how much is the sky, and how much is the way of counting. The places never move. Only the names do.</p>
<h3>A thing to try</h3><p>Read yourself both ways, seasons and stars, without looking at which is which. Get somebody else to cover up the names. Decide which is more like you. Then ask the person who covered them up. You may not get the same answer, and that is worth more than either of the signs.</p>"""),
        ("two", "", f"""<h2>You and somebody else</h2><p class="part">Part six: more than one of you</p><p>"Are a Taurus and a Libra all right together?" is what everybody asks. It is about two Suns. There is more to both of you than that.</p>
<p>Put your chart and theirs side by side. Take your Sun and theirs, and count the signs between them, as on page @angles@. Then do the Moons, and so on.</p>
<table class="plain"><tr><th></th><th>Nell</th><th>George</th><th></th></tr>{"".join(f"<tr><th>{g(BODY[b])} {b.capitalize()}</th><td>{N['at'][b]['sign']}</td><td>{G['at'][b]['sign']}</td><td><b>{apart(N['at'][b]['sign'], G['at'][b]['sign'])}</b> {PAIRS[b]}</td></tr>" for b in TEN[:5])}</table>
<ul class="tight five"><li><b>Suns</b> What you are each about. Nell stays and George weighs it up. It is a puzzle why they get on.</li><li><b>Moons</b> Living together. Both of them tidy up instead of crying.</li><li><b>Mercuries</b> Talking. They say the same thing from two ends of the table.</li><li><b>Venuses</b> What you like. They could share a flat, or a cake.</li><li><b>Marses</b> Getting things done. Do not let them put up a tent.</li></ul>
<p>So of five, two are easy, one has sparks, and two are odd. They have been friends for years.</p>
<h3>It is for friends too</h3><p>Do it with your sister, your boss, or the person who shares your wall. It was never only about romance.</p>
<h3>It is not a score</h3><p>There is no such thing as 83 per cent. Do not break up with anybody over this. Do not get back together with anybody over it either.</p>"""),
        ("pairs", "", f"""<h2>Every pair</h2><p>Find one sign along the top and the other down the side. The number is how many signs there are between them.</p>{pair_table()}
<table class="plain key"><tr><td class="easy">0, 2, 4</td><td><b>Easy.</b> Twins, good friends, in tune</td></tr><tr><td class="sparky">3, 6</td><td><b>Sparks.</b> Sparks, opposites</td></tr><tr><td class="odd">1, 5</td><td><b>Odd.</b> Neighbours, a puzzle</td></tr></table>
<h3>What to do with one</h3><ul><li><b>If it is easy</b>, find something hard to do together, or you will never notice how good you are at it.</li><li><b>If it sparks</b>, agree on whose turn it is.</li><li><b>If it is odd</b>, stop explaining, and show them.</li></ul>
<p>Look along any row, and you will see that everybody has the same number of each. So nobody has a sign that is hard to get on with. If you know somebody like that, it is only them.</p>"""),
        ("bouquet", "", f"""<h2>A bunch of flowers</h2><p>Most programs give the two of you a percentage. Nobody knows what it is a percentage of. Michael asked if ASTRON could give you a bunch of flowers instead. So it does. This is Nell and George.</p>
<div class="flowers">{SKY["bouquet"].replace('width="420" height="480" viewBox="0 0 420 480"', 'viewBox="0 95 420 300"')}</div>
<p>It takes every planet of hers with every planet of his, and looks at the angles in degrees. Each easy one is a <b>flower</b>. Each hard one is a <b>thorn</b>. When two are in the same place, it is a <b>bud</b>, as that could go either way. The close ones are bigger, and so are the ones with the Sun or the Moon.</p>
<p>They have {SKY["flowers"]["blooms"]} flowers, {SKY["flowers"]["buds"]} buds and {SKY["flowers"]["thorns"]} thorns. That is a lot of thorns for two people who have never had a row. It is a rose bush. They like roses.</p>
<h3>One chart for both</h3><p>There are two ways to make a chart of the friendship itself. A <b>composite</b> takes the point half way between each of your planets and the same one of theirs. A <b>Davison</b> takes the moment half way between your two birthdays, and the place half way between your two towns, and draws the sky there. For Nell and George that is somewhere in the English Midlands, in January 1987. It was probably raining.</p>"""),
        ("steps", "", """<h2>How to read a whole chart</h2><p class="part">Part seven: a whole reading</p><p>There are ten planets, twelve signs, twelve rooms and a web of lines. If you begin at the beginning you will never get to the end. Do it in this order, and stop whenever you like.</p>
<ol class="big"><li><b>Ask what they want to know.</b> Write it at the top. If they say "nothing really", wait.</li><li><b>The big three.</b> Sun, Moon and rising. Read all of those pages before you say anything about any other.</li><li><b>Where is the crowd?</b> Look at the wheel from across the room. If four things are in one sign or one room, that is what this chart is about. If one is all by itself, look at that as well.</li><li><b>Mercury, Venus and Mars.</b> How they talk, what they like, and what they do about it.</li><li><b>The closest angle.</b> Find the two planets that are nearest to an exact one. Take the Moon’s or the Sun’s first, if you have the choice.</li><li><b>Leave the slow ones for last.</b> They belong to a whole age-group. They only count if one is very close to something quick.</li><li><b>Say one sentence.</b> You have about nine words now: <i>slow, private, fair, waits, deep</i>. The reading is the sentence that you make out of them, and it is yours. No book can do that for you.</li></ol>
<h3>Look for the argument</h3><p>In most charts, two things do not fit together. One part wants to go out and another wants to stay in. Do not smooth it over. Ask about it. That is nearly always where the talking starts.</p>
<p>Now watch Nell do it.</p>"""),
        ("georgechart", "georgechart", f"""<h2>George Ash</h2><p class="part">19 October 1985, a quarter to five, Leeds</p>{chart(G, 108)}
<table class="plain two-up"><tr>{"".join(f"<th>{g(BODY[b])} {b.capitalize()}</th><td>{place(G, b)}</td><td>{G['at'][b]['house']}</td>" + ("</tr><tr>" if k % 2 else "") for k, b in enumerate(x for p in zip(TEN[:5], TEN[5:]) for x in p))}</tr></table>
<p class="small">The last number is the room. Green lines are easy, and red ones are not. By the seasons, with Placidus rooms.</p>"""),
        ("tale1", "tale", """<h2>A letter</h2><p class="part">Told from start to finish</p><p>It is a Saturday in March, and George has come round to Nell’s with a cake. If you have read the book about numbers, you have met them. Last time, he did hers.</p>
<p>"It is your turn," says Nell. "What time were you born?"</p>
<p>He has no idea. So he rings his mother.</p>
<p>"The football results were on," she says. "Your father was in the corridor with a radio. He missed Leeds because of you, and he has never mentioned it more than twice a year."</p>
<p>It was a Saturday, so it would be about a quarter to five. Nell writes it down. Half an hour later, and another sign would have been coming up.</p>
<p>"And what do you want to know?"</p>
<p>"Nothing really," says George.</p>
<p>Nell cuts the cake. She gives him a piece, and does not say anything.</p>
<p>"I had a letter," says George. "In January. From Owen."</p>
<p>Nell knows about Owen. There was a van that they had bought between them, and then there was not. It was nine years ago.</p>
<p>"Should I write back?" says George.</p>"""),
        ("tale2", "tale", """<p>She writes it at the top. Then she starts with the big three.</p>
<p>"Pisces rising. <i>You look as if you were thinking of something lovely. It was whether you had locked the door.</i>"</p>
<p>"I did lock it," says George.</p>
<p>"So people think that you are easy, and that nothing bothers you. Did you tell Owen that it bothered you?"</p>
<p>"I said that these things happen."</p>
<p>She finds the Sun. It is in Libra, in the seventh room, the other chair, and there are three more in there with it. "That is the crowd," says Nell. "This whole chart is about the other person. <i>You will decide soon. You have been saying so since lunch.</i>"</p>
<p>"Since January," says George. "I made a list. Then I made one for the other side."</p>
<p>"And here is your Moon. It is in Capricorn. <i>You have set aside some time for feelings. It is a Thursday, in March.</i>"</p>
<p>They both look at the calendar on the wall. It is March.</p>
<p>"It is a Saturday, though," says George.</p>
<p>"It is in with your friends," says Nell. "The eleventh room. So you do have feelings, and they are about friends, and you keep them in a box. The Sun says that you are being fair. I think the Moon is just sad."</p>
<p>George has some more cake.</p>"""),
        ("tale3", "tale", """<p>"Now the closest angles," says Nell. She runs her finger round. "There are two that are nearly exact. One of them has your Moon in it, so we will have that. The Moon and Mercury. Two signs apart. They are <b>good friends</b>."</p>
<p>"What does that mean?"</p>
<p>"That what you feel and what you can say are on speaking terms. It is said to work if you ring them up. If you do not, nothing happens." She turns to Mercury. It is in Scorpio. "<i>You ask one question. It is the one they were hoping you would not think of.</i> So what is it? If you could ask Owen one thing."</p>
<p>George does not have to think. "Why it took him nine years."</p>
<p>"Then ask him that."</p>
<p>"It sounds rude."</p>
<p>"It sounds like somebody who counted," says Nell.</p>
<p>He goes out to his coat, and comes back with an envelope. It has Owen’s name on the front, and a stamp. It is quite worn at the corners.</p>
<p>"I wrote it on the second of February," he says. "It is mostly about the weather."</p>
<p>He opens it, and borrows her pencil, and writes something at the bottom. It is one line. Then he looks for some tape.</p>
<p>"So the stars say to post it," he says.</p>
<p>"The stars have not said a thing," says Nell. "You bought the stamp."</p>"""),
        ("did", "", """<h2>What Nell did</h2><p>She did not tell him anything that he did not know. It is worth seeing how.</p>
<ul class="steps"><li><b>She got the time without asking for the time.</b> His mother remembered the football.</li><li><b>She waited for the question.</b> She gave him cake, and said nothing. That was most of the reading.</li><li><b>She looked for the crowd.</b> Four in the other chair. After that she did not have to look at everything.</li><li><b>She read him the shadow, and let him argue.</b> He said it was since January. She had not known that.</li><li><b>She found the two that did not fit.</b> The Sun was being fair and the Moon was sad, and she said so.</li><li><b>She used one angle.</b> There are eight lines on that chart. She left the other seven alone.</li><li><b>She gave it back to him.</b> It was his stamp.</li></ul>
<h3>What she did not do</h3><p>She did not say that Owen would answer. She does not know. She did not do Owen’s chart either, as he was not there to say whether he minded.</p>
<h3>And if it had been another chart?</h3><p>With the Moon in Aries, she would have read out <i>you are furious, and then you are fine</i>, and he would have said "I was never furious", and then stopped. There is a way in from any of them. It is not the sign that does it. It is that somebody asked, and then looked as if they had all day.</p>"""),
        ("others", "", """<h2>Reading for other people</h2><p>Sooner or later somebody will see the book and say "do me". This is how to do it and stay friends.</p>
<h3>Say it with a question mark</h3><p>"Do you find it hard to let people help?" is something they can answer. "You find it hard to let people help" is something they have to put up with.</p>
<h3>Do not</h3><ul><li>tell anybody what is going to happen. You do not know.</li><li>say "that is because you are a Scorpio". It is a way of not listening.</li><li>do a chart for somebody who is not there, and then report back.</li><li>say anything at all about whether anyone is ill, or expecting, or being cheated on.</li><li>choose who to employ, or to go out with, by their birthday. For a job, it may well be against the law.</li></ul>
<h3>If they are frightened</h3><p>Some people have been told by somebody, once, that there was something terrible in their chart. Tell them that there is not. There is a planet in a sign, as there is for everybody, and somebody was unkind about it.</p>
<h3>Mind the birthday</h3><p>A name, a date, a time and a town are private. If you write somebody’s down, give them the paper afterwards.</p>
<h3>And when it goes well</h3><p>They will say, "how did it know that?" It did not. They told you, and you were listening. It is nice to say so.</p>"""),
        ("outside", "", f"""<h2>Go outside</h2><p class="part">Part eight: the real sky</p><p>All this began with people looking up from a field. Try it.</p>
<h3>You cannot see your own sign on your birthday</h3><p>It is right behind the Sun, and sets with it. Wait for half a year, and it will be up all night. These are for about nine in the evening.</p>
<table class="plain"><tr><th>Look for</th><th>At nine, in</th><th>The clue</th></tr>{"".join(f"<tr><th>{sign(s)}</th><td>{m}</td><td>{c}</td></tr>" for s, m, c in (("Aries", "December", "Three stars, slightly bent"), ("Taurus", "January", "A red eye, and a small smudge"), ("Gemini", "February", "Two bright ones, side by side"), ("Cancer", "March", "Between Gemini and Leo. Good luck"), ("Leo", "April", "A backwards question mark"), ("Virgo", "May", "One bright star on its own"), ("Libra", "June", "Two, in front of the Scorpion"), ("Scorpio", "July", "It looks like one"), ("Sagittarius", "August", "The teapot"), ("Capricorn", "September", "A large, faint, smiling mouth"), ("Aquarius", "October", "A small Y"), ("Pisces", "November", "Hardly anything")))}</table>
<p>In the north, face south. In the south, face north, and they will be upside down. From Australia, Scorpio goes right overhead. From Scotland, he never gets his tail out of the ground.</p>
<h3>Find a wanderer</h3><p>If a bright one near the Sun’s road does not twinkle, it is a planet. Venus is only ever near sunset or sunrise. Mars is orange. Go out again next month, and see that it has moved.</p>
<p>That was all there was to go on. The rest of this book is what people said to each other afterwards.</p>"""),
        ("thirteen", "", f"""<h2>There are thirteen</h2><p>The twelve <b>signs</b> are all the same size. The <b>constellations</b>, the shapes that they were named after, are not. In 1930 astronomers drew proper lines round all of them, as if they were counties. If you go by those, the Sun passes in front of thirteen. The dates move by a day or so from year to year.</p>
<table class="plain"><tr><th>The Sun is really in front of</th><th>From</th><th>To</th><th>Days</th></tr>{"".join(f"<tr><th>{n}</th><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for n, a, b, d in THIRTEEN)}</table>
<h3>The man with the snake</h3><p>Ophiuchus is a large man holding a large snake, and he has one foot on the Sun’s road. Every few years a newspaper finds out about him, and tells everybody that their sign has changed.</p>
<p>It has not. Ptolemy listed him among the shapes in the sky some 1,900 years ago, and still used twelve signs. The signs were always twelve equal parts, like the hours on a clock. The shapes were only what the parts were called after.</p>
<p>Scorpios may like to know that they have a week.</p>"""),
        ("slip", "", """<h2>Why it all slid</h2><p>Spin a top, and it leans. While it spins, the point of it goes slowly round in a circle. The Earth does that as well. It takes about 26,000 years.</p>
<p>So the North Pole points at different stars at different times. The place where the Sun stands at the March equinox moves as well, one degree every 72 years, backwards along the zodiac. In a lifetime it goes about as far as the width of your little finger, if you hold it out at arm’s length.</p>
<h3>Who noticed?</h3><p>A Greek called Hipparchus, some 2,100 years ago. He measured where Spica was, and compared it with a note that somebody had made about 150 years earlier. It was two degrees out. He could have said that the other man had been careless. He said that the sky had moved.</p>
<h3>Did it catch the astrologers out?</h3><p>People often say so. But Ptolemy, who wrote the textbook, knew about it. He counted the signs from the equinox and let the stars go their own way. In India they mostly went with the stars. Ptolemy made his choice some 1,900 years ago, so it is late to write to the paper.</p>
<h3>So is Aries really Pisces?</h3><p>On 1 April the Sun is in the sign Aries, and it is in front of the stars of Pisces. Both are true. It is like saying that it is spring, and also that you are in Yorkshire.</p>"""),
        ("old", "", """<h2>Where it comes from</h2><h3>Babylon</h3><p>People in what is now Iraq wrote down the sky every night for hundreds of years. At first it was for the king: if this happens up there, that will happen to the harvest. At the end of the fifth century BC, they cut the Sun’s road into twelve equal signs. It made the sums easier. After that you could say where anything was, and so you could do it for a baby.</p>
<h3>Alexandria</h3><p>The Greeks in Egypt added the rising sign, the rooms and the angles. In the second century AD, Claudius Ptolemy put it all in a book called the <i>Tetrabiblos</i>, and people were still using it well over a thousand years later.</p>
<h3>Everywhere</h3><p>It went to India, and to Baghdad, and came back to Europe. For a long time astronomy and astrology were one job. Kepler, who found out how planets move, did calendars and horoscopes, and one for a general called Wallenstein.</p>
<h3>In your mouth</h3><p>You have been talking it all your life. A <i>disaster</i> has a bad star in it. <i>Lunatic</i> comes from the Moon, <i>martial</i> from Mars, and <i>saturnine</i> from Saturn. A <i>mercurial</i> person is quick to change. And the days of the week are the seven wanderers. Sunday, Monday and Saturday have not even changed their names.</p>
<h3>In your body</h3><p>Doctors used to give each sign a part of you, from the head for Aries to the feet for Pisces. They are at the top of each sign’s page, for fun. If your knees hurt, see a doctor. Do not ring a Capricorn.</p>"""),
        ("works", "", """<h2>Does it work?</h2><p>It has been tested. The best known test was run by a physicist, Shawn Carlson, and came out in <i>Nature</i> in 1985. Astrologers helped to plan it, and agreed that it was fair. They were given birth charts, and for each of them three descriptions from a personality test. One belonged to the right person. If they could tell, they would do better than one in three. Twenty-eight astrologers did it. They did no better than chance.</p>
<h3>Then why does it feel true?</h3><p>In 1948 a psychologist, Bertram Forer, gave 39 students a private description each, and asked how well it fitted, from 0 to 5. The average was 4.3. They had all been given the same page. He had put it together from an astrology book from a news-stand.</p>
<p>It is called the <b>Barnum effect</b>. The sentences are kind and wide, and somebody has told you that they are yours. We are good at finding ourselves in things.</p>
<h3>And this book?</h3><p>This book does it too. Look at the Moon in Cancer. <i>You can feel the weather change in another person, from the next room, with the door shut.</i> Is there anybody who would say that they could not?</p>
<h3>So why do it?</h3><p>Because it gave George an excuse. He had been carrying that letter about for a month, and nobody asked him about it until there was a wheel on the table.</p>
<p>And because of where it makes you look. For a few thousand years, people have been so sure that they mattered to the stars that they went out every night and wrote down exactly where those were. They were wrong about the first part. They were extremely good at the second.</p>"""),
        ("games", "", """<h2>Games</h2><h3>The wrong page</h3><p>For two. Ask for somebody’s sign, and read them the light and the truth from a different one, as if it were theirs. Watch them nod. Tell them afterwards, and pour them something.</p>
<h3>Whose is it?</h3><p>For four or more. Everybody writes their sign on a slip and puts it in a hat. Take one out, read its shadow aloud, and everybody points at somebody. The one who is pointed at most must read out their own.</p>
<h3>Guess the front door</h3><p>For a party. Write down what you think somebody’s rising sign is, from how they came in. Then ask what time they were born, and use the table on page @risingtable@. By luck you will get one in twelve.</p>
<h3>Catch the computer out</h3><p>For one. Venus is never more than two signs from the Sun, and Mercury never more than one. Try to find a birthday where it is. Try leap days. Try your aunt.</p>
<h3>Follow the Moon</h3><p>For a month. Each night that you can see it, write down which bright stars it is near. After 27 days it will be back by the same ones. You will have done what the Babylonians did, and it takes four minutes a night.</p>
<h3>The dinner table</h3><p>For any number. Give everybody at the table a room, from page @rooms@, and let them only talk about that until the pudding. Somebody will get the cellar.</p>"""),
        ("words", "", """<h2>Long words</h2><dl class="words"><dt>Ascendant</dt><dd>The rising sign, or its exact degree.</dd><dt>Aspect</dt><dd>An angle between two planets.</dd><dt>Ayanamsa</dt><dd>How far the signs and the stars have slid apart.</dd><dt>Cusp</dt><dd>The line where a room or a sign begins.</dd><dt>Dignity</dt><dd>Whether a planet is at home, a guest, or lost.</dd><dt>Ecliptic</dt><dd>The road that the Sun takes round the sky.</dd><dt>Ephemeris</dt><dd>A list of where everything is on each day.</dd><dt>House</dt><dd>What we have called a room.</dd><dt>Midheaven</dt><dd>The top of the sky, where the tenth room often begins.</dd><dt>Natal chart</dt><dd>The one for when you were born.</dd><dt>Nodes</dt><dd>Where the Moon’s path crosses the Sun’s. In India, Rahu and Ketu.</dd><dt>Orb</dt><dd>How far from exact an angle may be.</dd><dt>Progression</dt><dd>A day for a year.</dd><dt>Retrograde</dt><dd>Seeming to go backwards.</dd><dt>Sidereal, tropical</dt><dd>By the stars, and by the seasons.</dd><dt>Synastry</dt><dd>Putting two people’s charts together.</dd><dt>Transit</dt><dd>One of today’s planets, visiting one of yours.</dd></dl>"""),
        ("blank", "", f"""<h2>Room for one</h2><p>Turn the page until the rising sign is on your left. That is the first room. Count the rest <b>downwards</b>, against the clock. Then put in the planets.</p>{blank_wheel(116)}
<table class="blank"><tr><th>Who</th><td></td><th>Born</th><td></td></tr><tr><th>Sun</th><td></td><th>Moon</th><td></td></tr><tr><th>Rising</th><td></td><th>Ask about</th><td></td></tr></table>"""),
        ("own", "own", """<h2>People I have looked up</h2><table class="people"><tr><th>Who</th><th>Born</th><th>Sun</th><th>Moon</th><th>Rising</th></tr>""" + "<tr><td></td><td></td><td></td><td></td><td></td></tr>" * 16 + "</table><p>Ask them first. They may not want their age in it.</p>"),
        ("about", "", """<h2>About this book</h2>
<p>ASTRON is made by RetroVerse Studios with the help of generative AI models, under the direction of Michael Borck. The models wrote the words of this book, and the program that lays out its pages and draws its pictures. Michael had the idea for ASTRON, and asked for a beginner’s book. The full account is at <a href="https://github.com/retroverse-studios/astron/blob/main/AI-USE.md">github.com/retroverse-studios/astron</a>.</p>
<p>Mistakes may remain. If you find one, please <a href="https://github.com/retroverse-studios/astron/issues">open an issue or send a pull request</a>.</p>
<p>ASTRON draws all of these charts for you, at <a href="https://astron.retroverse.studio/">astron.retroverse.studio</a>. No account is needed, and no server gets your birthday. There is a small one for the Atari 2600 at <a href="https://astron-2600.retroverse.studio/">astron-2600.retroverse.studio</a>, and both belong to <a href="https://fortune.retroverse.studio/">the Fortune Machines</a>. George and Nell are also in <a href="https://numeron.retroverse.studio/numeron-book.pdf">the book about numbers</a>.</p>
<p>The places and dates were worked out by ASTRON’s own engine, which uses the <a href="https://www.astro.com/swisseph/">Swiss Ephemeris</a> by Astrodienst. The stars on the dark pages are from the list that comes with it. The history and the astronomy were checked against Wikipedia, and the newspaper story and the two tests are also in <a href="https://astron-2600.retroverse.studio/manual.html">the Atari version’s manual</a>.</p>
<p>Astrology belongs to the many people who have looked up, and written about it. Jyotisha and Chinese astrology belong to living traditions, and a few pages cannot do them justice.</p>
<p>This book is under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. You may print it, share it and change it, if you say where it came from, share it the same way and do not sell it. The pages are A5, so two fit on a sheet of A4.</p>
<p>It is all for fun.</p>"""),
        ("back", "back", ""),
    ]


CONTENTS = [("start", "One minute"), ("read", "How to read a sign"), ("families", "Part one: the signs"), ("ten", "Part two: the planets"), ("rising", "Part three: the time and the place"), ("angles", "Part four: the angles"), ("skies", "Part five: the styles"), ("two", "Part six: you and somebody else"), ("steps", "Part seven: a whole reading"), ("outside", "Part eight: the real sky"), ("works", "Does it work?"), ("games", "Games"), ("words", "Long words"), ("blank", "Room for one"), ("own", "People I have looked up")]
