# For agents

The Crafeed website: a static page with WebGL 2 scenes. `main` publishes itself, so a merge is a release.

## Commands

| | |
|---|---|
| Build | `npm run build` writes `apps/web/dist` |
| Look | `npm run dev` serves it on port 5173 and rebuilds on change |
| Check | `npm run check`, or part of it: `node packages/site-checks/check.cjs scroll weight` |
| Screenshots | `npm run shots`, or part: `node packages/site-checks/shots.cjs phone-home` |

## Where things are

- `apps/web/build.py`: all copy, numbers, quotes and markup. The page is one f-string, so literal braces are doubled (`{{ }}`).
- `apps/web/site/app.js`: starts everything. Pages are `.view` elements switched by the address hash.
- `meadow.js`: which scenes are awake and how big they are. `render.js`: the one shared WebGL context. `sets.js`, `flowers.js`, `dig.js`, `cards.js`, `moon.js`: one painter each. `petals.js`: every loose petal and the air that moves it, run on the graphics card. `loose.js` hands it to the meadows.
- `fieldset.js`, `places.js`, `digset.js`: written by bake scripts. Do not edit.
- `apps/web/dist`: generated. Do not edit or commit.

## Never

- Invent or alter a number, a quote, a customer or a result. If a fact is missing, leave it out and ask.
- Raise a limit in `check.cjs` to get a pass. Fix the cause.
- Use client logos, ads or portraits outside this site. Never edit the portraits.
- Add a secret, a tracker, a framework or a runtime dependency.
- Load anything from another host. Google Fonts is the one exception.
- Push to `main` directly. Branch, open a pull request, let the checks run.

## How the scenes behave

- The first screen opens as soon as the hero is ready. Everything else loads after, in scroll order. Don't add to what the hero waits for.
- Every scene has a still picture under it with the same framing. Keep it in step with the scene, because it shows on slow connections, without WebGL and if a shader fails.
- Never move a canvas from script, resize one without redrawing it in the same breath, or change the page's height while someone scrolls.
- Respect `prefers-reduced-motion` and a lost WebGL context.
- Look: one light you could point at, soft shadows, small flaws, fine grain. No colour fringes, halos or heavy glow.

## Words

Short, casual, a bit funny, true. No em dashes, no hype, no counting things for the reader. Don't mention in-house tools.

## Done means

1. `npm run check` says `all good`.
2. You took a screenshot of what changed, on phone and laptop, and looked at it.
3. If the look changed, the pictures in `docs/screenshots` are new.
4. You said what you could not check. Real phones and sound always belong on that list.
