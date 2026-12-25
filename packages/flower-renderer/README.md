# Flower renderer

Films the daisies at the top of the page and the blossom at the end of it. Each layer is drawn about 180 times with the lens, the light and the shutter moved a little, then averaged. That's where the soft shadows and the focus come from.

```bash
pip install -r requirements.txt
```

```bash
./bake.sh
```

It writes the pictures and `fieldset.js` straight into `apps/web/site`. **Without a graphics card this takes hours.** For a quick look, film one set small: `node run.cjs daisy 600 8`, then `python3 comp.py daisy look.jpg`.

| File | Does |
|---|---|
| `src/plant.js`, `src/tree.js` | grow the plants |
| `src/engine.js`, `src/film.js` | light them and film them |
| `src/main.js` | sets the scene and the camera |
| `comp.py` | tones the layers like film |
| `pack.py` | trims them onto one sheet and writes the map |

Run `npm run check` after. New flowers are the easiest way to break the weight limit.
