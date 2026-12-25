# Flower renderer

Grows and films every flower on the site: the daisies at the top, the blossom at the end, the meadows in between, the bunches on the brand cards and the little ones dotted around the pages. One renderer and one light, so they all look like they came from the same field.

Each picture is drawn many times with the lens and the sun moved a little, then averaged. That's where the soft shadows and the focus come from. The sun stands behind the flowers and shines through the petals.

```bash
pip install -r requirements.txt
```

```bash
./bake.sh
```

It writes the pictures and `fieldset.js` straight into `apps/web/site`. **Without a graphics card this takes a good hour.** For a quick look, film one set small: `node run.cjs garden 760 6`, then `python3 meadow.py garden draft`, and open `out/garden.jpg`. For the daisies: `node run.cjs daisy 600 8`, then `python3 comp.py daisy look.jpg`.

| File | Does |
|---|---|
| `src/plant.js`, `src/tree.js` | grow the petals, stems, grass, lilies and twigs |
| `src/engine.js`, `src/film.js` | light them and film them |
| `src/main.js` | sets the first screen, and picks the set |
| `src/meadow.js`, `src/layout.js` | the meadows, and where every photo flower stands in them |
| `src/bunch.js` | card bunches, single flowers, the bud, loose petals |
| `comp.py` | tones the layers like film |
| `pack.py` | the first screen and the blossom: trims them onto one sheet and writes the map |
| `meadow.py` | the meadows: sky, haze, water that mirrors the bank, and how near everything is |
| `pieces.py`, `sky.py` | cut out the small things, paint the first sky |

`layout.js` and the site's `places.js` have to agree. Move a flower in one and the photo on it will miss.

Run `npm run check` after. New flowers are the easiest way to break the weight limit.
