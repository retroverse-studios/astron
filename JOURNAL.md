# ASTRON: the journal

How ASTRON came about: what was asked for, what was built, what was sent back, and what went wrong.

This journal was put together on 2026-12-25, from the commit history and from Michael's own messages, which were saved from July on. The full conversations were not kept, so some of the reasons and most of the discussion are missing. His words are quoted with the typing tidied. From here on it is kept as the work happens.

## 2026-07-13: a plan first

**The question.** Michael asked whether an astrology program was possible, with charts, as a command line tool, a web page and a desktop app for each common system. He asked for a plan in phases, was happy to use free and open-source libraries, and wanted to know what was already out there and its pros and cons. He pointed at NUMERON as a possible pattern. Work began once he had approved the plan, which is in [`docs/PLAN.md`](docs/PLAN.md).

**The sums.** The first commit works out a birth chart with the Swiss Ephemeris, checked against Einstein's published chart, the equinox of 2000 and a known Mercury retrograde. That library's licence is why ASTRON is under the AGPL.

**Places and old clocks.** Before standard time, each town kept its own. Berlin's clock was put on Einstein, who was born in Ulm, 14 minutes away, and that moved his rising sign by 3 degrees. ASTRON now notices dates that early and uses the birthplace's own time. The first list of cities was also swapped the same night for a smaller one without its junk spellings.

**Something to look at.** Michael asked to have a chart opened so he could see it: "Look good to my eye." The web version followed, with everything worked out in the browser. He then chose the order: transits and returns next, and the desktop app left for phase 6.

**The bouquet.** For two people compared, Michael did not want only tables: "could we use an icon, perhaps an arrow and dart board, closer to the bull's eye the better the compatibility, or a bunch of flowers, the bigger the bunch the higher the compatibility." It became the flowers: blooms for easy links, thorns for difficult ones, and buds for the rest. There is no score.

**The desktop app, sent back.** Michael opened the first one and found that it seemed to make only one chart. The engine could do far more than the page showed. The same afternoon the page gained tabs for transits, returns, progressions and relationships, and charts that can be saved. He asked whether it could run fully offline. It can, and the README has said so since.

**Level with the web.** That evening he asked whether the desktop and web versions could do the same things. They share one page, so they could, but some of what the command line did was missing from both. The missing panels went in, along with a search for good dates and a way to estimate an unknown birth time.

## 2026-07-14: words

**Readings.** Michael asked whether there was any text or just charts. There were only charts. The first readings were put together from named parts, with the parts shown.

**Three levels.** He then asked for more fluent paragraphs, and set out how: the plain parts, a set written once with AI and shipped, and new text made on request with the user's own key. "I want to be transparent, so even the set we initially provide, the user is aware it was AI generated." Each reading says which kind it is.

**Make it yours, and make it a pirate.** He wanted people to be able to edit the text and get the original back, and "for some fun", to have it talk like a pirate or Shakespeare. The text library and ten voices came from that. The voices needed the user's own key at first.

**Releases.** The first release build failed twice: once on a list of packages that had not been kept up to date, and once on a missing permission. The landing page went up that evening.

## 2026-07-15 and 16: voices for everyone

- Michael wanted the voices to work offline too. Four were written and shipped, then he asked whether all of them would be added, "or just the four + plain shown". The other six followed.
- To him the choice of voice "felt more like a setting", and he asked whether it would show when a chart was loaded. It moved to the top of the page, and the reading now shows as soon as a chart is loaded.
- He noticed the desktop app had a disclaimer to accept at the start and asked for the same everywhere, reports included.
- He asked for light and dark themes. Version 0.1.4 has both.

## 2026-10-31: an audit

The whole code was gone through, and [`AUDIT.md`](AUDIT.md) lists what was found. Among the faults: some planetary periods, the lines drawn between two people's charts, and years before 100. The command line had no tests and now has some. In all there were 110 tests before and 126 after.

The audit also made a mistake. It took out a library that looked unused, and the desktop build of 0.1.5 failed on every system. Nothing of 0.1.5 was published. The library went back, with a note saying why, and 0.1.6 followed the same evening.

## November and December 2026

- Changes to how releases are signed and built.
- 2026-12-09: the README and the landing page say how AI was used.
- 2026-12-23 to 25: a small [ASTRON for the Atari 2600](https://astron-2600.retroverse.studio/) was made, with this app's sums as its source. It has [its own journal](https://astron-2600.retroverse.studio/journal.html). Michael asked for quiet links between the two sites.
- 2026-12-26: a birthday, or two, can be handed on from the Atari version in the part of a link after the #. The app then asks for the place and the time, which the cartridge never knew. The controls at the top and the finished chart also ran off the side of a phone, and no longer do.
- 2026-12-27: Michael asked for the privacy to be said clearly. The front page now names the one exception, the AI reading with your own key.
- 2026-12-27: a birthday from the Atari version arrives scrambled, so that nobody reads it from the link at a glance, and is taken out of the address bar. It is not a lock: whoever has the link can open it.
- 2026-12-28: **a book for beginners.** Michael asked whether there were beginner's books to download for NUMERON and ASTRON, "again beginner level on each of the" styles. NUMERON's came first, and this one is its pair: 112 pages, with the same two friends, and this time she reads for him. Every place and date in it comes from the app's own engine. The Moon can be found with a pencil, and that is right on about three days in four. A first rule of thumb for the rising sign was right only one time in three in Leeds, so the book has tables by the hour in its place. Seven facts could not be found in the sources used, and Michael asked for them in a file so that he can look into them: [`book/TO-CHECK.md`](book/TO-CHECK.md). None of them is in the book.
- 2026-12-30: Michael wanted it to be plain in every Fortune Machine that this is for fun, and said in the same way in all of them. He asked if the box that makes you agree was "a bit harsh", and if it came up every time. It came up once in each browser. The box is gone, and a line under the name says it instead.
- 2027-01-01: **nakshatras and the old Western way.** Michael asked whether a Chinese horoscope belonged in ASTRON, or would be confusing, or should be an app of its own. It has no wheel, planets or houses, so it gets its own, BESTION, and ASTRON got two more ways of reading the chart it already draws. The beginner's book had explained both, and the app showed neither. The nakshatra had been worked out all along to start the dashas, and nobody was told what it was. The readings for the 27 are the same in every voice, because a pirate should not make jokes about a living tradition. The old Western tab takes no notice of the choices at the top of the page, since the old way is one fixed set of them. George from the book is the test: the app gives him the same nakshatra, and the same day birth, that the book does.
