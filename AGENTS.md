# For agents

The Crafeed website: one static page full of see-through plastic machines, painted with WebGL 2. `main` publishes itself, so a merge is a release.

## Commands

| | |
|---|---|
| Build | `npm run build` writes `apps/web/dist` |
| Look | `npm run dev` serves it on port 5173 and rebuilds on change |
| Check | `npm run check`, or part of it: `node packages/site-checks/check.cjs scroll weight` |
| Screenshots | `npm run shots`, or part: `node packages/site-checks/shots.cjs phone-home` |

## Where things are

- `apps/web/words.py`: every word, number, quote and customer. `reading/`: blog posts, privacy, terms.
- `apps/web/build.py`: the markup. `M('petsy')` is a machine, `coin('petsy')` is a customer's logo in its coin. The page is one f-string, so literal braces are doubled (`{{ }}`).
- `apps/web/site/app.js`: pages (`.view` elements switched by the address hash), the ad you look inside, every choice and switch. `machine.js`: ties each `.m` element to the painter.
- `apps/web/site/machines/`: `workshop.js` is the one shared WebGL canvas, `customers.js`, `crafeed.js` and `icons.js` say how each machine moves, `sheets.json` is written by `packages/forge/pack.py`. Do not edit that one.
- `packages/forge`: where the machines are moulded and filmed. Read its README before making one.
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
- A machine at rest, off screen or covered costs nothing. Keep it that way.
- Every machine has a still picture under it with the same framing. It shows on slow connections, without WebGL and when the graphics card is lost.
- Customers' logos always sit in the white coin, so none gets cropped and dark ones stay readable in the dark. The plastic is the brand's real colour, taken from its own site. If the logo is black, use `T.SMOKE`.
- Never change the page's height while someone scrolls. Respect `prefers-reduced-motion`.
- Look: one light from the top left, coloured light through the plastic onto the page, small flaws. In the dark the plastic glows, the page doesn't.

## Words

Short, casual, a bit funny, true. No em dashes, no hype, no counting things for the reader. Don't mention in-house tools.

## Done means

1. `npm run check` says `all good`.
2. You took a screenshot of what changed, on phone and laptop, light and dark, and looked at it.
3. If the look changed, the pictures in `docs/screenshots` are new.
4. You said what you could not check. Real phones and sound always belong on that list.
