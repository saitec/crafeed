# For people

You don't have to be a developer to change this site. Here's the easy way and the proper way.

## Change some words, without installing anything

1. On GitHub, open `apps/web/build.py` and press the pencil.
2. Find the sentence (Ctrl or Cmd + F) and change it. Leave the quotes, commas and brackets around it alone. If your sentence has an apostrophe, copy how a nearby line does it.
3. Press **Commit changes**, choose **Create a new branch**, and open the pull request.
4. Wait for the green tick. A red cross means something needs a look, and nothing has gone live.
5. Merge. It's live a few minutes later. Look at it on your phone.

## Change anything else

1. Make a branch: `git switch -c softer-sun`
2. Run `npm run dev` and work with the page open.
3. Run `npm run check`. Fix anything that says `FAIL`.
4. If it looks different, run `npm run shots` and commit the new pictures. Reviewers can then see the change without running it.
5. Open a pull request. Say what changed and what you looked at.

`npm run shots` takes a few minutes. For one page: `node packages/site-checks/shots.cjs phone-home`.

## Add a customer logo

1. Get an SVG in one colour, black. Ask the brand first.
2. Save it as `apps/web/site/img/logos/name.svg`.
3. Add `('name', 'Name', 0.7)` to `WALL` in `build.py`. The number is how wide it sits in its cell, from 0 to 1. Try a few until it feels the same size as its neighbours.

## Add an ad

1. Save it as WebP, about 700 pixels wide, in `apps/web/site/img/ad_xx.webp`.
2. Add a line to `ADS` in `build.py`, copying the shape of the one above it.
3. Run `npm run check`.

## Reviewing someone's change

- Does it say something true?
- Did you look at it on a phone?
- Is it one idea? If it's three, ask for three pull requests.
- Did a limit in `check.cjs` get raised? Ask why. The answer is usually "make the picture smaller".

## When it breaks

| You see | Do this |
|---|---|
| `python3: command not found` | Install Python 3.12 or newer |
| `Executable doesn't exist` from Playwright | `npx playwright install chromium` |
| A syntax error from `build.py` | A quote or comma went missing in the line you changed |
| `weightPhone` fails | Something new loads before the page opens, or a hero picture grew |
| Checks pass but nothing is live | Settings, Pages, and set it to deploy from the `gh-pages` branch |
| The flowers don't move | The browser has no WebGL, or it's set to less motion. You're seeing the still pictures, on purpose |
