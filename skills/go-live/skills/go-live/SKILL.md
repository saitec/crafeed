---
name: go-live
description: Take a GitHub repo live, completely. Use when Sai says "take this live", "push this live", "going live", "set up the repo", "ship this site", "push everything", or asks for a repo others and agents can keep going. Sets up a tidy monorepo, browser checks, many screenshots, films and GIFs of the site in use, an easy 1,000 to 2,000 word README, one guide for people and one for agents, a filled-in About box, a tour page, and a deploy on every push. Also use it for every later push to a repo it set up: pictures, films and docs are remade each time.
---

# Go live

Live means: a stranger or an agent can clone the repo, change one line, push, and see it on the public site minutes later, without asking anyone. Everything below serves that.

## What Sai expects every time

1. A tidy monorepo.
2. Lots of real screenshots, laptop and phone.
3. A README of 1,000 to 2,000 words that's easy to read.
4. A guide for people (`CONTRIBUTING.md`) and one for agents (`AGENTS.md`).
5. The public site updates itself on every push to `main`.
6. Films and GIFs of the real site being used, laptop and phone, in `docs/film` and `docs/gifs`. GIFs in the README.
7. A tour page on the live site that plays them.
8. The repo's About box filled in: a description nobody else could use, the live address, a few topics.
9. GitHub Pages stays on.
10. No Claude credits anywhere: not in the README, the site, commits or pull requests. Commit as Sai, with their GitHub noreply address.

**This is for every push, not just the first.** If the look changed, all the screenshots, films and GIFs are taken again, and the README and tour still tell the truth.

Do all of it. Don't stop at "the code is pushed".

## Order of work

### 1. Look first
Read the project. Find how it builds, what is source, what is generated, where the facts live, and what's already live. If a site is live, save its built output: the new repo must build the same thing.

### 2. Clean copy
Work in a fresh folder, never on top of the original.

```
apps/web/          what gets published: source, and a build that writes dist/
packages/          tools the project needs: checks, renderers, shared code
docs/              screenshots, tour, quality bar
.github/workflows/ one file: check, then deploy
README.md  CONTRIBUTING.md  AGENTS.md  CLAUDE.md (one line: @AGENTS.md)  THIRD-PARTY.md
```

- Only make a package for something that really stands alone. One app and no packages is fine.
- Leave out scratch files, old versions, renders, logs and generated output. If something can't be rebuilt without them, say so in the docs.
- Make every path relative to the file it's in. Search for `/home/`, `/tmp/`, `/Users/` and `C:\`.
- **Prove the copy:** build it and compare with the live output, byte for byte where possible.

### 3. Scan before it leaves
Look for keys, tokens, `.env` files, personal emails, private links and names that shouldn't be public. List third-party work in `THIRD-PARTY.md` with whose it is. Don't invent a licence. If the repo holds client logos, faces or photos, start private and say why.

### 4. Checks that act like a visitor
Copy the shape of `templates/check.cjs`: build, serve, open in Chromium, fail with one plain sentence. Cover at least:

- every named file exists, none is too heavy
- no page errors
- nothing scrolls sideways at 360 pixels, no tiny text, no dead links
- how much loads before the page is usable, with a limit a little above today's number
- the one thing the site exists to do (a form, a signup, a purchase link)
- the bad day: no WebGL, less motion, whatever this project depends on

**Break something on purpose and watch the check fail.** A check that can't fail is decoration.

### 5. Screenshots
One script takes them all from the built site, so they can be taken again. Every page, laptop and phone, a few stops each. **Look at every one** before using it. Put the best in the README and all of them in `docs/tour.md`.

Then film it. Start from `templates/film.cjs`: it steps the page's clock one frame at a time, so the film is smooth on any computer. One scene per thing worth pressing. Keep each GIF under 3 MB and the films under 10 MB. No sound unless Sai supplies it. Look at frames from every scene.

`templates/tour.cjs` puts the films on a page of their own at `/tour/`. Run it after the checks and before the deploy, so the site itself never carries the weight.

### 6. Words
Short, casual, true. No em dashes, no hype.

**README, 1,000 to 2,000 words** (count them): what it is and one big picture, start in two commands, the folder map, "I want to change X, go to Y", how it goes live, how to switch it on, how to undo, what the checks protect, how agents read it, how people treat it, things to keep in mind, monthly care, what's still not perfect.

**CONTRIBUTING.md**: how to change words in the browser without installing anything, the proper way, the common jobs step by step, how to review, a "you see this, do that" table.

**AGENTS.md**, under one page: commands, where things are, what never to do, how the tricky parts behave, what done means. If a rule can be a check, make it a check.

### 7. Deploy
Start from `templates/site.yml`: check on every push and pull request, publish `main` only if it passes, then compare every live file with the build. Look up the newest version of each action (`git ls-remote --tags`), don't trust memory.

`templates/deploy.sh` puts the built folder on a `gh-pages` branch, one commit on top of the last, never a force-push. On a public repo that usually switches Pages on by itself, so nobody has to click anything. `templates/verify.cjs` compares every live file with the build. Add an empty `.nojekyll`, a `404.html`, and a 1200 by 630 share picture with its full address.

GitHub Pages suits static sites. It works on public repos for free, and on private repos with a paid plan. The published site is public either way. If the site needs a server, use the host the project already uses.

### 8. Rehearse
Copy the repo to an empty folder, follow the README word for word, and run everything. Serve the build under a sub-path too (`/repo-name/`), because that's where Pages puts it.

### 9. Push
- No repo yet? Offer Sai a new one (private unless they choose otherwise) and wait for them to create it.
- First push goes to `main` if the repo is empty. After that: branch, pull request, checks, merge.
- Never force-push `main`, change who can see the repo, or change its settings without asking.

### 10. The About box
Description, website (the live address) and topics, set with `gh repo edit` or the API. Many sessions aren't allowed to. Then don't fight it: put the live address at the top of the README and give Sai the exact text to paste, and where (the gear beside **About**).

### 11. Watch it land
Follow the first run to the end. Open the live address, laptop and phone, and look. If Pages isn't switched on, give Sai the exact clicks: **Settings, Pages, Deploy from a branch, `gh-pages`, `/ (root)`**. It isn't live until you've seen it live.

## Hand over

Tell Sai, in this order: the live address, how to change something, what they have to do themselves (if anything), and what you could not check. Real phones usually belong on that last list.
