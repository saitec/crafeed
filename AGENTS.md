# For agents

The Crafeed website: one static page full of see-through plastic machines. They are pictures until you touch one, then WebGL 2 paints it live. `main` publishes itself, so a merge is a release.

## Commands

| | |
|---|---|
| Build | `npm run build` writes `apps/web/dist` |
| Look | `npm run dev` serves it on port 5173 and rebuilds on change |
| Check | `npm run check`, or part of it: `node packages/site-checks/check.cjs scroll weight` |
| Screenshots | `npm run shots`, or part: `node packages/site-checks/shots.cjs phone-home` |
| Films and GIFs | `npm run film` (needs ffmpeg, about ten minutes), or one: `node packages/site-checks/film.cjs laptop-top` |
| Share picture | `node packages/site-checks/share.cjs` |

## Where things are

- `apps/web/words.py`: every word, number, quote and customer. `reading/`: blog posts, privacy, terms.
- `apps/web/build.py`: the markup. `M('petsy')` is a machine, `logo('petsy')` is a customer's logo at a fair size. The page is one f-string, so literal braces are doubled (`{{ }}`).
- `apps/web/site/app.js`: pages (`.view` elements switched by the address hash), the sheet that turns the pages (`turn`), the typing headline, the button that grows into an email box, the three machines on one shaft, the table you can throw things on, every choice and switch. `machine.js`: swaps a picture for a live machine when you touch it.
- `apps/web/site/machines/`: `workshop.js` is the one shared WebGL canvas, `customers.js`, `crafeed.js` and `icons.js` say how each machine moves, `sheets.json` is written by `packages/forge/pack.py`. Do not edit that one.
- `packages/forge`: where the machines are moulded and filmed. Read its README before making one. After any change to a sheet or to how a machine looks at rest, run `NODE_PATH=$(npm root -g) node packages/forge/stills.cjs name`, or the page keeps showing the old picture.
- `docs/map.md`: every page and every state.
- `apps/web/dist`: generated. Do not edit or commit.

## Never

- Invent or alter a number, a quote, a customer or a result. If a fact is missing, leave it out and ask.
- Raise a limit in `check.cjs` to get a pass. Fix the cause.
- Call a brand's own product picture (`img/b_*`) our work. Our ads are `img/ad_*`.
- Use client logos, ads or portraits outside this site. Never edit the portraits.
- Add a secret, a tracker, a framework or a runtime dependency.
- Load anything from another host.
- Push to `main` directly. Branch, open a pull request, let the checks run.

## How the machines behave

- Press winds it up, letting go overshoots, then it settles. Every machine does something of its own.
- Nothing runs until somebody touches it (the headline's last word is the one exception, and it stops when it's out of view), nothing follows the scroll or the pointer (each part of a page glides in once, the first time you get there, and that is all), and a machine that has settled costs nothing. `check.cjs rest` holds you to that.
- Everything is screwed to the page: a case never floats, tilts or drifts. Only the parts inside move.
- Every machine has a day picture and a night picture, painted by the same code as the live one, so waking it up shifts nothing. They are what you see on slow connections, without WebGL and when the graphics card is lost.
- A customer's logo is the brand's own current one, in its real colour, from its own site. No tile and no coin round it. Black logos use `T.SMOKE`; the painter turns them pale at night so they stay readable.
- The feed's phone is a hollow gray frame with a little blue on its edges. The page shows through it, the colour comes from what is in the posts, and it stays airy. Its stories are customers: the symbol from their own logo.
- One quiet switch in the header does light and sound together: lights on, the buttons click, lights off, all quiet. Until it is pressed the device decides. Keep it small.
- Metal is silver. Gold only if it is a brand's own colour.
- Never change the page's height while someone scrolls. Respect `prefers-reduced-motion`.
- Type is Inter Tight: headings at 250 and lowercase on screen, words at 370, a hairline above every section, and title, words, picture side by side on a laptop. On a phone the words come first, then the machine.
- Look: one light from the top left, coloured light through the plastic onto the page, small flaws. In the dark the plastic glows, the page doesn't.

## Words

Short, casual, a bit funny, true. No em dashes, no hype, no counting things for the reader. Don't mention in-house tools.

## Done means

1. `npm run check` says `all good`.
2. You took a screenshot of what changed, on phone and laptop, light and dark, and looked at it.
3. If the look changed, the pictures in `docs/screenshots`, the films in `docs/film` and the GIFs in `docs/gifs` are new. Every release gets all of them.
4. You said what you could not check. Real phones and sound always belong on that list.
