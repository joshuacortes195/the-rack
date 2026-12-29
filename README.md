# The Rack

Modern rifles, shotguns, pistols and bows in 3D. Every one starts bare, with a label and a line for each spot you can change. Pick the parts, turn it around and see the numbers the makers publish.

See it live: https://joshuacortes195.github.io/the-rack/

- `web/` the site: React, three.js and Vite. No server and no accounts, a build lives in its link
- `models/carve/` the scripts that make the 3D models

## run it

```
cd web
npm install
npm run dev
```

## the models

Each one starts as a side view measured in millimetres off a picture, scaled with a number the maker publishes. The parts are carved out of a block of tiny cubes where every shape is a distance, so edges and fillets come out the way machined and cast parts look. A cube grid chews up sharp corners, so `sharp.py` finds the flat faces again and pulls every edge back to a clean line. Wood gets its grain and checkering baked into pictures. Everything else is a plain named part that the page paints, so finishes can change. A small shader gives each finish its own fine marks: belt lines on stainless, oil on blued steel, grain in rubber, twist in a string, and stamped letters.

```
cd models/carve
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python bow.py ../../web/public/models
.venv/bin/python trad.py ../../web/public/models
.venv/bin/python atfex.py ../../web/public/models
.venv/bin/python apex.py ../../web/public/models
.venv/bin/python rifle.py ../../web/public/models
.venv/bin/python ruger1022.py ../../web/public/models
.venv/bin/python marlin1895.py ../../web/public/models
.venv/bin/python citori.py ../../web/public/models
.venv/bin/python remington870.py ../../web/public/models
.venv/bin/python revx.py ../../web/public/models
.venv/bin/python glock19.py ../../web/public/models
.venv/bin/python mini14.py ../../web/public/models
.venv/bin/python rpr.py ../../web/public/models
.venv/bin/python arparts.py ../../web/public/models
.venv/bin/python kit.py ../../web/public/models
.venv/bin/python sights.py ../../web/public/models
.venv/bin/python atx.py ../../web/public/models
.venv/bin/python python357.py ../../web/public/models
.venv/bin/python gunparts.py ../../web/public/models
.venv/bin/python rifleparts.py ../../web/public/models
.venv/bin/python bowparts.py ../../web/public/models
.venv/bin/python optic.py ../../web/public/models
.venv/bin/python ../shade.py ../../web/public/models
```

The last line follows rays of light around every model to work out its real shading.

`models/far.py` runs once more over the grips and other rough parts. Carved bumps smaller than a dot on the screen turn into noise, so it stores what they look like on average and the page blends over to that from farther away.

The gun wall behind everything is made of the same models. `models/blender/wall.py` hangs them up in Blender and takes the picture, and the page lights the piece with that same room. The small pictures in the list use a photo of a real studio, [Studio Small 08](https://polyhaven.com/a/studio_small_08) from Poly Haven (CC0). `models/room.py` packs it small.

This is about looks and catalog numbers only. Every number links to the page it came from. Brand names belong to their owners, and none of them have anything to do with this site.
