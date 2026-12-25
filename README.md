# The Rack

Real rifles and bows in 3D. Turn them around, change the finish and the parts, and see the numbers the maker publishes.

- `web/` the site: React, three.js and Vite. No server and no accounts, a build lives in its link
- `models/carve/` the scripts that make the 3D models

## run it

```
cd web
npm install
npm run dev
```

## the models

Each one starts as a side view measured in millimetres off a picture, scaled with a number the maker publishes. The parts are carved out of a block of tiny cubes where every shape is a distance, so edges and fillets come out the way machined and cast parts look. Wood gets its grain and checkering baked into pictures. Everything else is a plain named part that the page paints, so finishes can change.

```
cd models/carve
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python bow.py ../../web/public/models
.venv/bin/python trad.py ../../web/public/models
.venv/bin/python apex.py ../../web/public/models
.venv/bin/python rifle.py ../../web/public/models
.venv/bin/python ruger1022.py ../../web/public/models
.venv/bin/python marlin1895.py ../../web/public/models
.venv/bin/python citori.py ../../web/public/models
.venv/bin/python python357.py ../../web/public/models
.venv/bin/python optic.py ../../web/public/models
```

This is about looks and catalog numbers only. Every number links to the page it came from. Brand names belong to their owners, and none of them have anything to do with this site.
