# Crafeed

The Crafeed website. You land in a field of daisies, go underground, come back up through the brands, and end at night by the water. Every flower on it was made here, in code.

![The home page, with daisies in the sun](docs/screenshots/laptop-home-daisies.jpg)

**It's live at [saitec.github.io/crafeed](https://saitec.github.io/crafeed/).** Change a line, push it, and it's live a few minutes later. That's the whole idea of this repo. The rest of this page is how to keep it that way.

| Read this | If you are |
|---|---|
| This page | anyone |
| [CONTRIBUTING.md](CONTRIBUTING.md) | a person about to change something |
| [AGENTS.md](AGENTS.md) | an AI agent about to change something |
| [docs/tour.md](docs/tour.md) | here for the pictures |
| [docs/quality-bar.md](docs/quality-bar.md) | wondering if something is good enough |

## Start here

You need [Node](https://nodejs.org) 22 or newer and [Python](https://www.python.org) 3.12 or newer. Nothing else, and no accounts or keys.

```bash
npm install
```

```bash
npm run dev
```

That builds the site and serves it at `http://localhost:5173`. Open that in your browser. Change a file, wait a second, refresh the page.

Before you push, run the checks. The first time, they need a browser to look with:

```bash
npx playwright install chromium
```

```bash
npm run check
```

## What's in the box

```
apps/web/                     the website
  build.py                    every word and every number on the site
  site/                       the moving parts: styles, scenes, pictures, sounds
  loader.js                   the opening, with the logo
  dist/                       what gets published (made by the build, never edited)
packages/
  site-checks/                opens the site like a visitor would and complains
  flower-renderer/            grows and films every flower
  scene-archive/              how the other scenes were made, kept for reference
skills/go-live/               the recipe for doing all this to another repo
docs/                         screenshots, the tour, the quality bar
.github/workflows/site.yml    checks every push, then puts main live
```

It's one repo because these things change together. New flowers mean new pictures, a new map of where they stand, and a new check on how heavy they are. Keeping them in one place means one pull request tells the whole story.

There's no framework. The build is one Python file that writes one HTML page. The scenes are plain JavaScript files that the browser loads as they are. You can open any of them and read what will really run.

## The things you'll actually want to change

| I want to change | Go to |
|---|---|
| A headline, a sentence, a question and answer | `apps/web/build.py` |
| A number, like the average ROAS | `apps/web/build.py`, near the top |
| A case study | `CASES` in `apps/web/build.py` |
| A founder's quote | `Q` and `FULL` in `apps/web/build.py` |
| A customer logo | the file in `apps/web/site/img/logos`, then `WALL` in `build.py` |
| An ad on the wall | the file in `apps/web/site/img`, then `ADS` in `build.py` |
| Colours, spacing, type | `apps/web/site/site.css` |
| How a scene moves or is lit | `apps/web/site/sets.js`, `flowers.js`, `dig.js` or `cards.js` |

Numbers and quotes live in one place each. If you find yourself typing the same number twice, something's off.

![The numbers, at sunset](docs/screenshots/laptop-home-numbers.jpg)

## How it goes live

```
you push  →  GitHub builds it  →  a real browser checks it  →  main goes live  →  every live file is compared with the build
```

- **On a branch or a pull request**, it builds and checks. Nothing goes live.
- **On `main`**, the same thing happens, and if everything passes it's published on GitHub Pages.
- **If a check fails, nothing changes for visitors.** The old site stays up. Open the Actions tab, read the line that starts with `FAIL`, and fix that one thing.

### Where it lives

**<https://saitec.github.io/crafeed/>**

GitHub Pages serves whatever is on the `gh-pages` branch. The robot writes that branch, so leave it alone. If the address ever goes blank, open **Settings**, then **Pages**, and check that it says **Deploy from a branch**, `gh-pages`, `/ (root)`.

To use your own domain, type it in on that same screen and follow what GitHub says about DNS. Then change the address in `apps/web/build.py` and `packages/site-checks/verify.cjs`.

### Undo

Something bad went live? Don't fix it in a panic. On GitHub, open the pull request that caused it and press **Revert**, then merge. The old version is back as soon as the checks pass.

### The Claude version

The site also exists as a Claude artifact, which is where it was made. **That copy does not update from GitHub.** If you want both the same, ask Claude to publish `apps/web/dist` to the artifact after you merge. Treat this repo as the truth.

## What keeps it good

The checks open the site in a real browser on a phone-sized and a laptop-sized screen. Here's what each one protects.

| Check | It fails when |
|---|---|
| `files` | the page names a file that isn't there, or a picture is over 600 KB |
| `words` | an em dash or a word we don't use sneaks in |
| `weightPhone`, `weightLaptop` | too much has to load before the page opens |
| `petals` | the loose petals stop flying, stop landing on the water, or don't survive losing the graphics card |
| `pagesPhone`, `pagesLaptop` | anything scrolls sideways, text is tiny, a button is too small, or a link goes nowhere |
| `form` | the form stops writing the right email |
| `noWebGL` | a browser without 3D sees an empty hero |
| `lessMotion` | things move for someone who asked for less motion |
| `brokenShader` | one broken scene takes the page down with it |
| `scroll` | something blanks, pops in or shifts while a thumb flicks down the page |

You can run only what you need:

```bash
npm run check && echo "safe to push"
```

```bash
node packages/site-checks/check.cjs scroll weight
```

**Weight is the one to watch.** The page opens after about 330 KB on a phone and 780 KB on a laptop. The limits are 700 KB and 1,100 KB. Everything else, about 3 MB on a phone, comes in quietly while you read the first screen. One careless picture can undo that, so when the weight check fails, make the picture smaller. Don't raise the limit.

**What the checks can't tell you.** They run on a machine without a graphics card. They'll catch a broken page, never a choppy one. After any change to a scene, scroll the page on a real phone, ideally an old one. Nobody can hear the button sounds from here either.

![A brand card on a phone](docs/screenshots/phone-home-card-two.jpg)

## How agents read this repo

Agents like Claude Code open `AGENTS.md` first (`CLAUDE.md` just points to it). It tells them where things are, what they must never do, and how to prove a change works. A few habits get much better work out of them:

- **Say what you want to see, not which file to edit.** "Make the ray of light underground softer" is enough.
- **Ask for a screenshot.** `npm run shots` takes every picture in this repo again. An agent that hasn't looked at the page is guessing.
- **Let the checks argue for you.** An agent that says "done" with a failing check isn't done.
- **When you correct it twice, write it down.** Put the rule in `AGENTS.md`, in one line. That's how it learns for good.
- **Keep `AGENTS.md` short.** A long list of rules gets followed badly. If a rule can be a check instead, make it a check.

## How people should treat it

- **`main` is the live site.** Treat a merge like pressing publish, because it is.
- **Small pull requests.** One idea each. They're easy to read and easy to undo.
- **Look at it.** Open the page on your phone before you merge. The pictures are the product.
- **The words matter as much as the flowers.** Short, casual, true. If you wouldn't say it over chai, don't put it on the site.

## Keep these in mind

1. **Every number and quote is real.** They came from Crafeed and its customers. Never round up, never tidy a quote into something the person didn't say, and never invent one to fill a gap.
2. **The logos, ads and portraits belong to other people.** They're here because Crafeed works with those brands. Ask before using them anywhere else. This repo is public, so everything you add can be seen and copied by anyone, and old versions stay in the history. [THIRD-PARTY.md](THIRD-PARTY.md) has the list.
3. **No secrets in here, ever.** The site doesn't need any. If you add something that does, use GitHub's repository secrets.
4. **Pictures are WebP.** They stay under 600 KB each.
5. **Don't edit `dist/`.** It's thrown away on every build.
6. **Don't edit the map files by hand.** `fieldset.js`, `places.js` and `digset.js` say where every flower stands. The scripts that make the pictures write them.
7. **The site must work without the magic.** No 3D, no motion, no sound: it should still read well and still be able to take an email.

## A little care, now and then

**Every month or so.** Open the live site on your phone. Send yourself a message through the form. Check that the numbers are still true and that every customer on the wall is still happy to be there.

**Every few months.** Update the browser that does the checking, and the steps GitHub runs:

```bash
npm install --workspace packages/site-checks playwright@latest
```

Run the checks after, and look for newer versions of the `actions/…` lines in `.github/workflows/site.yml`.

**When the look changes.** Take the screenshots again so this page stays honest:

```bash
npm run shots
```

**When you want new flowers.** See [packages/flower-renderer](packages/flower-renderer/README.md). Bring patience. Without a graphics card it films for a good hour.

## Do this to your other repos

The way this repo is set up is a skill you can reuse. It lives in [skills/go-live](skills/go-live/skills/go-live/SKILL.md). Give the folder to Claude, open another project, and say "take this repo live".

## Still not perfect

- Nobody has measured how smooth it is on real phones.
- Some brands only gave us one picture, so their cards have no smaller ads beside them.
- The ads and portraits are small files from the old site. They go a bit soft on very large screens.
- Underground, the chai and the moon can't be rendered again from this repo alone. [The archive](packages/scene-archive/README.md) says what's missing.
