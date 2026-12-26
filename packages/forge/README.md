# The forge

Where every see-through machine on the site is made. You describe a part in Python as flat shapes with heights, it's moulded in 3D, lit by one window, filmed, and packed into a small sheet of moving pieces.

```
toys.py        the kit: shells, solids, screws, springs, wires, letters
customers.py   every customer's logo and what's inside it
crafeed.py     our own: the coin, the three layers, the computer, the ball machine, chai
trace.py       turns a logo file into clean outlines
drawn.py       the ones that had to be redrawn by hand
render.py      films one machine with Blender Cycles
pack.py        cuts the film into a sheet, a small sheet and a still
full.sh        all of the above for the names you give it
logos/         the customers' logo files
```

How each one moves lives with the site: `apps/web/site/machines/customers.js` and `crafeed.js`. The places those files use (`at.…`) are written down by the forge, so never type a coordinate over there.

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

## A new customer

1. Put the logo in `logos/name.svg`, one colour.
2. Add a function to `customers.py`. Copy a short one. Use the brand's real colour, from its own site.
3. Add its reaction to `customers.js`. Wind up, let go, overshoot, settle.
4. Add the name to `NAMES`, `WALL` and `AISLE` in `apps/web/words.py`.
5. `npm run check`. It presses every machine for you.

The method, the first machines, the shaders and the moulding code come from merins-corner.
