# The forge

Where every see-through machine on the site is made. You describe a part in Python as flat shapes with heights, it's moulded in 3D, lit by one window, filmed, and packed into a small sheet of moving pieces.

```
toys.py        the kit: shells, solids, screws, springs, wires, letters
kit.py         one look for everything: the plastics, white nylon, steel, gears that mesh
icons.py       the small ones beside words: megaphone, pencil, parcel, scooter, piggy bank and friends
customers.py   every customer's logo and what's inside it
crafeed.py     our own: the coin, the three layers, the computer, the ball machine, chai
trace.py       turns a logo file into clean outlines
drawn.py       the ones that had to be redrawn by hand
render.py      films one machine with Blender Cycles
dress.py       paints the plastic walls, the ribs in the floor and the screws, so they match everywhere
pack.py        dresses the film and cuts it into a sheet, a small sheet and a still
full.sh        all of the above for the names you give it
logos/         the customers' logo files
```

How each one moves lives with the site: `customers.js`, `crafeed.js` and `icons.js` in `apps/web/site/machines`. The places those files use (`at.…`) are written down by the forge, so never type a coordinate over there.

## Make or change one

```bash
pip install -r packages/forge/requirements.txt
```

```bash
cd packages/forge
```

```bash
python3 toys.py petsy
```

```bash
RES=512 python3 render.py out/petsy 24 all && python3 look.py out/look.png petsy
```

That last one is a quick look. When you like it, make the real thing:

```bash
bash full.sh petsy
```

Without a graphics card that takes two or three minutes for a logo and a quarter of an hour for a big one. `out/` is scratch and stays out of git.

## When something looks off

Put it beside the ones that look right, at the same size, before you change anything. These are the usual reasons:

- **The floor is muddy or dark.** Each plastic has its floor colour in `FLOORC` in `dress.py`. Change it there and everything in that colour follows.
- **It looks empty.** Real mouldings have ribs and posts. Add `ribs` and `bosses` to its `case(...)`. They are drawn after filming, so they stay sharp.
- **It feels like a sticker.** Too much of it is solid. Let more plastic show and give the solid part something to hang on: a rod, a spring, a post.
- **A part leaves its light behind when it moves.** Give it its own shadow with `.solo('name')`, and tell its reaction with `casts`.

Changed only the dressing? `python3 pack.py name` is enough. No need to film again.

## A new customer

1. Put the logo in `logos/name.svg`, one colour.
2. Add a function to `customers.py`. Copy a short one. Use the brand's real colour, from its own site.
3. Add its reaction to `customers.js`. Wind up, let go, overshoot, settle.
4. Add the name to `NAMES`, `WALL` and `AISLE` in `apps/web/words.py`.
5. `npm run check`. It presses every machine for you.

The method, the first machines, the shaders and the moulding code come from merins-corner.
