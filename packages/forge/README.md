# The forge

Where every see-through machine on the site is made. You describe a part in Python as flat shapes with heights, it's moulded in 3D, lit by one window, filmed, photographed as real plastic, and packed into a small sheet of moving pieces.

```
toys.py        the kit: shells, solids, screws, springs, wires, letters
kit.py         one look for everything: the plastics, white nylon, steel, gears that mesh
icons.py       the small ones beside words: megaphone, pencil, parcel, scooter, piggy bank and friends
customers.py   every customer's logo and what's inside it
big.py         the big ones at the top of the page: shopping bag, knight, play button, price tag
crafeed.py     our own: the computer, the ball machine, the calendar, chai
trace.py       turns a logo file into clean outlines
drawn.py       the ones that had to be redrawn by hand
render.py      films one machine with Blender Cycles
dress.py       paints the plastic walls, the ribs in the floor and the screws, so they match everywhere
pack.py        takes the photograph (or the dressed film, when there is none) and cuts it into a sheet, a small sheet and a still
lettering.py   turns words into raised letters, like the ones on the logos
steel.py       turns gold in a photograph into steel
stills.cjs     paints the day and night pictures the page is made of. Run it last, always
mend.py        repairs a photograph: a hard seam, a rod whose shine breaks up, a white edge lost on white. Once per photograph
shoot.py       lays the loose pieces out on paper, ready to be photographed, and cuts the photograph up again
shells/        those layouts
photos/        the photographs, same layout, same size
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

## The photograph

A render knows where every piece is. It just never quite looks like something you could pick up. So each machine is moulded and filmed here first, and then its loose pieces are photographed as real plastic by an image generator, working from our own render. The shapes, the sizes and the motion stay ours. Only the surface comes from the photograph.

```bash
python3 shoot.py petsy
```

That writes `shells/petsy.webp`. Give the generator two pictures: that one, and a photograph of a family of parts whose finish you like (we use a sheet of merins-corner machines). Ask for the same parts, in the same place, at the same size, in thick see-through plastic with soft window light from the top left. For a logo, say that every letter keeps its exact outline and colour. Square in, square out, at 2048 pixels.

Save what comes back as `photos/petsy.webp` and run `python3 pack.py petsy`. The machine's own masks cut the pieces out, so a photograph that wandered a little can't blur an edge.

- **Hold every logo beside the real one.** The masks keep the outline honest and `pack.py` turns the colour back to the brand's own, but only you can see a letter that went odd.
- **White balls, sliced gears?** The photograph came back with its pieces nudged or resized. Lay it over `shells/` and move each piece back into its box before packing.
- **Changed the geometry?** Take the photograph again. The old one no longer fits.
- **One detail wrong?** Send the photograph back alone and ask for that one change, with everything else left as it is.
- **A straight cut across a rim, dark on one side and light on the other?** Add the spot to `SEAMS` in `mend.py` and run `python3 mend.py petsy` once. It spreads the jump out and keeps the shine.
- **Clear glass at night.** Coloured plastic glows in the dark. Glass with no colour of its own (the magnifier) should show the night behind it: add its circle to `CLEAR` in `pack.py`, which makes a dark layer called `night` that the page only draws in the dark.

## When something looks off

Put it beside the ones that look right, at the same size, before you change anything. These are the usual reasons:

The first two are about the film. Once there is a photograph, change that instead.

- **The floor is muddy or dark.** Each plastic has its floor colour in `FLOORC` in `dress.py`. Change it there and everything in that colour follows.
- **It looks empty.** Real mouldings have ribs and posts. Add `ribs` and `bosses` to its `case(...)`. They are drawn after filming, so they stay sharp.
- **It feels like a sticker.** Too much of it is solid. Let more plastic show and give the solid part something to hang on: a rod, a spring, a post.
- **A part leaves its light behind when it moves.** Give it its own shadow with `.solo('name')`, and tell its reaction with `casts`.

Changed only the dressing? `python3 pack.py name` is enough. No need to film again.

## A new customer

1. Put the logo in `logos/name.svg`, one colour.
2. Add a function to `customers.py`. Copy a short one. Use the brand's real colour, and the logo it uses today, from its own site.
3. Add its reaction to `customers.js`. Wind up, let go, overshoot, settle.
4. Add the name to `NAMES`, `WALL` and `AISLE` in `apps/web/words.py`.
5. Take its photograph, as above.
6. Paint its pictures: `NODE_PATH=$(npm root -g) node packages/forge/stills.cjs petsy`.
7. `npm run check`. It presses every machine for you.

The method, the first machines, the shaders and the moulding code come from merins-corner.
