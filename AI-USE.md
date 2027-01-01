# How AI was used to make ASTRON

This page says what generative AI models did in this project, what I did, and how the work is checked. It covers the web app, the desktop app, the command line, the front page and the beginner's book, up to 2027-01-01. The small [ASTRON for the Atari 2600](https://github.com/retroverse-studios/astron-2600) has a page of its own.

## What generative AI models did

- **The plan.** Wrote it from what I asked for: [`docs/PLAN.md`](docs/PLAN.md).
- **The code.** Wrote most of it: the chart engine, the list of towns and old clocks, the drawing of the wheels, the web app, the desktop app, the command line and the front page.
- **The words.** Wrote most of them: the readings put together from parts, the fluent paragraphs that come with the app, the 27 short readings for the nakshatras, and the ten voices. The app says which kind of reading you are looking at.
- **The beginner's book.** Wrote its words, in [`book/signs.txt`](book/signs.txt) and [`book/pages.py`](book/pages.py), and the programs that work out its places and dates, draw its pictures and lay out its pages. No image model was used. The star maps are drawn by a program from a list of real stars.
- **The tests.** Wrote them, and ran them.

The app can also ask an AI model for a reading while you use it. That is off until you put in a key of your own, and the app says first what it will send.

## What I did

I had the idea for ASTRON and direct the work. I approved the plan and chose the order it was built in. I asked for the bunch of flowers in place of a score, and for the three levels of reading, with each one labelled. I asked for text that people can change and get back, and for the voices. I sent back the first desktop app, which showed only one kind of chart. I asked for the nakshatras and the old Western way to be added. I asked for a clear statement of what is private, and for a beginner's book that covers the different styles. I review and approve what is published.

I am not an expert on astrology, on astronomy or on web pages.

## What AI did not make

- **The Swiss Ephemeris**, by [Astrodienst](https://www.astro.com/swisseph/), which says where everything is. It also comes with the list of stars used for the maps in the book. Its licence is why ASTRON is under the AGPL.
- **The list of towns**, from [GeoNames](https://www.geonames.org), and the time zones, from the IANA database.
- **The tools:** [React](https://react.dev/), [Vite](https://vite.dev/), [Vitest](https://vitest.dev/), [Tauri](https://tauri.app/), [Luxon](https://moment.github.io/luxon/) and TypeScript. The lettering is IBM Plex.
- **Astrology.** It is an old tradition with many authors. Jyotisha and Chinese astrology belong to living traditions of their own.

## How the work is checked

- I check the work by using it. I do not review the code line by line; the automated checks below do that job.
- `pnpm test` checks the sums, the words, the drawings and the command line on every change. The first chart was checked against Einstein's published one.
- `node book/sky.mjs --check` works out every place and date in the book again with the app's engine and compares them. The program that makes the book stops if a sentence about the two example people no longer agrees with them.
- That program also stops if a page does not fit or if any of its words are missing. A model looked at a picture of every page.
- A model checked the names, gods, pictures and planets of the 27 nakshatras against Wikipedia's list, and the rules for day and night charts and for the lord of the year against pages about them.
- A model checked the book's history and astronomy against Wikipedia. What could not be found was left out, and is listed in [`book/TO-CHECK.md`](book/TO-CHECK.md).

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/astron/issues) or send a pull request.

## The project history

Most commits carry a co-author line for the model that helped. A few are not marked. Treat the whole project as made with AI help. [The journal](JOURNAL.md) tells how it came about.

More of this kind of work is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the way of working is the subject of the book [_Design the Game, Direct the AI_](https://michael-borck.github.io/design-the-game-direct-ai/).
