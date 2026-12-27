# Crafeed

The Crafeed website. Crafeed is a performance marketing agency, and everything here is see-through: a phone with a feed you can roll and like, a computer with a disk in it, a machine full of balls, and every customer's logo rebuilt in clear plastic. Press things. They all do something.

![Somebody likes a post, saves it and rolls the feed on to the next one](docs/gifs/laptop-top.gif)

**Hosted version: [saitec.github.io/crafeed](https://saitec.github.io/crafeed/).** Change a line, push it, and it's live a few minutes later. That's the whole idea of this repo. The rest of this page is how to keep it that way.

**Rather watch?** [The tour](https://saitec.github.io/crafeed/tour/) has the films, on a laptop and on a phone.

| Read this | If you are |
|---|---|
| This page | anyone |
| [CONTRIBUTING.md](CONTRIBUTING.md) | a person about to change something |
| [AGENTS.md](AGENTS.md) | an AI agent about to change something |
| [docs/tour.md](docs/tour.md) | here for the pictures |
| [docs/map.md](docs/map.md) | looking for a page, or wondering what happens when you press something |
| [docs/quality-bar.md](docs/quality-bar.md) | wondering if something is good enough |

## What happens when you press things

| | |
|---|---|
| ![Strategy, creative and sales on one shaft](docs/gifs/laptop-layers.gif) | ![Balls falling through pegs](docs/gifs/laptop-sorter.gif) |
| Strategy, creative and sales share one shaft. Start one and the rest follow. | Most ads miss. Pour some in and see. |
| ![A computer loading a customer's results](docs/gifs/laptop-results.gif) | ![Customer logos being thrown around a table](docs/gifs/laptop-customers.gif) |
| Pick a customer and the computer loads what happened. | Every customer's logo, loose on a table. Yes, you can throw them. |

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
  words.py                    every word, number and quote on the site
  reading/                    the blog posts, privacy, terms
  build.py                    turns those into one page
  site/                       styles, pictures, sounds, and the code that runs
    machines/                 every machine: how it's painted, how it moves
  dist/                       what gets published (made by the build, never edited)
packages/
  forge/                      where the machines are moulded, lit and filmed
  site-checks/                opens the site like a visitor would and complains, takes the pictures, shoots the films
skills/go-live/               the recipe for doing all this to another repo
docs/                         screenshots, films, GIFs, the tour, the map, the quality bar
.github/workflows/site.yml    checks every push, then puts main live
```

It's one repo because these things change together. A new customer means a new logo to mould, a new way for it to move, and a check that it works when you press it. Keeping them in one place means one pull request tells the whole story.

There's no framework. The build is one Python file that writes one HTML page. The machines are plain JavaScript files that the browser loads as they are. You can open any of them and read what will really run.

## The things you'll actually want to change

| I want to change | Go to |
|---|---|
| A headline, a sentence, a question and answer | `apps/web/words.py`, and `build.py` for section headings |
| A number, like the average ROAS | search for it in `apps/web` |
| A case study | `CASES` in `apps/web/words.py` |
| A founder's quote | `QUOTES` in `apps/web/words.py` |
| A blog post | `apps/web/reading` |
| A customer | [the forge](packages/forge/README.md) has the steps |
| A product picture | `apps/web/site/img/b_brand.webp`, then `SHELF` in `words.py` |
| An ad on the wall | the file in `apps/web/site/img`, then `ADS` in `words.py` |
| Colours, spacing, type | the top of `apps/web/site/site.css` |
| How a machine moves | `customers.js`, `crafeed.js` or `icons.js` in `apps/web/site/machines` |

![Every customer's logo in clear plastic, loose on one table](docs/screenshots/laptop-home-customers.jpg)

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

To use your own domain, type it in on that same screen and follow what GitHub says about DNS. Then change the address in `apps/web/words.py`, `apps/web/site/404.html` and `packages/site-checks/verify.cjs`.

### Undo

Something bad went live? Don't fix it in a panic. On GitHub, open the pull request that caused it and press **Revert**, then merge. The old version is back as soon as the checks pass.

## What keeps it good

The checks open the site in a real browser on a phone-sized and a laptop-sized screen. Here's what each one protects.

| Check | It fails when |
|---|---|
| `files` | the page names a file that isn't there, or a picture is over 600 KB |
| `words` | an em dash or a word we don't use sneaks in |
| `weightPhone`, `weightLaptop` | too much has to load before the first machine runs |
| `machines` | a machine is missing, comes up empty, or never settles after a press |
| `layers` | a push on the first of the three machines stops reaching the others |
| `dark` | the light switch forgets, ignores your device, or moves the page |
| `turns` | going from page to page gets stuck, or back forgets where you were |
| `pagesPhone`, `pagesLaptop` | anything scrolls sideways, text is tiny, a button is too small, or a link goes nowhere |
| `form` | the form stops writing the right email |
| `noWebGL` | a browser without 3D sees empty boxes |
| `lessMotion` | things move for someone who asked for less motion |
| `lostCard` | losing the graphics card leaves holes in the page |
| `scroll` | something blanks, pops in or shifts while a thumb flicks down the page |

You can run only what you need:

```bash
npm run check && echo "safe to push"
```

```bash
node packages/site-checks/check.cjs scroll weight
```

**Weight is the one to watch.** The first machine runs after about 608 KB on a phone and 710 KB on a laptop. The limits are 700 KB and 1,100 KB. The rest arrives as you scroll near it. One careless picture can undo that, so when the weight check fails, make the picture smaller. Don't raise the limit.

**What the checks can't tell you.** They run on a machine without a graphics card. They'll catch a broken page, never a choppy one. After any change to a machine, scroll the page on a real phone, ideally an old one.

![The same page in the dark](docs/screenshots/laptop-dark-top.jpg)

## How agents read this repo

Agents like Claude Code open `AGENTS.md` first (`CLAUDE.md` just points to it). It tells them where things are, what they must never do, and how to prove a change works. A few habits get much better work out of them:

- **Say what you want to see, not which file to edit.** "Make the gears in the feed turn slower" is enough.
- **Ask for a screenshot.** `npm run shots` takes every picture in this repo again. An agent that hasn't looked at the page is guessing.
- **Let the checks argue for you.** An agent that says "done" with a failing check isn't done.
- **When you correct it twice, write it down.** Put the rule in `AGENTS.md`, in one line. That's how it learns for good.
- **Keep `AGENTS.md` short.** A long list of rules gets followed badly. If a rule can be a check instead, make it a check.

## How people should treat it

- **`main` is the live site.** Treat a merge like pressing publish, because it is.
- **Small pull requests.** One idea each. They're easy to read and easy to undo.
- **Look at it.** Open the page on your phone before you open the pull request. It merges itself when the checks pass, unless it's a draft. The pictures are the product.
- **The words matter as much as the plastic.** Short, casual, true. If you wouldn't say it over chai, don't put it on the site.

## Keep these in mind

1. **Every number and quote is real.** They came from Crafeed and its customers. Never round up, never tidy a quote into something the person didn't say, and never invent one to fill a gap.
2. **The logos, ads and portraits belong to other people.** They're here because Crafeed works with those brands. Ask before using them anywhere else. This repo is public, so everything you add can be seen and copied by anyone, and old versions stay in the history. [THIRD-PARTY.md](THIRD-PARTY.md) has the list.
3. **No secrets in here, ever.** The site doesn't need any. If you add something that does, use GitHub's repository secrets.
4. **Pictures are WebP.** They stay under 600 KB each.
5. **Don't edit `dist/`.** It's thrown away on every build.
6. **Don't edit `sheets.json` by hand.** It says where every small part sits. The forge writes it.
7. **The site must work without the magic.** No 3D, no motion: it should still read well and still be able to take an email.

## A little care, now and then

**Every month or so.** Open the live site on your phone. Send yourself a message through the form. Check that the numbers are still true and that every customer on the wall is still happy to be there.

**Every few months.** Update the browser that does the checking, and the steps GitHub runs:

```bash
npm install --workspace packages/site-checks playwright@latest
```

Run the checks after, and look for newer versions of the `actions/…` lines in `.github/workflows/site.yml`.

**When the look changes.** Take the screenshots again and shoot the films again, so this page stays honest. The films need `ffmpeg` and about ten minutes:

```bash
npm run shots
```

```bash
npm run film
```

If the top of the page changed, so should the picture people see when they share the link:

```bash
node packages/site-checks/share.cjs
```

**When you win a new customer.** See [packages/forge](packages/forge/README.md).

## Do this to your other repos

The way this repo is set up is a skill you can reuse. It lives in [skills/go-live](skills/go-live/skills/go-live/SKILL.md). Give the folder to Claude, open another project, and say "take this repo live".

## Still not perfect

- Nobody has measured how smooth it is on real phones, or listened to the button sounds.
- Several logos were rebuilt from small files from the old site. If a brand has a better file, put it in `packages/forge/logos` and mould it again.
- The ads and portraits are small files from the old site too. They go a bit soft on very large screens.
- "We promise outcomes" is a promise. Make sure the contracts say the same.
