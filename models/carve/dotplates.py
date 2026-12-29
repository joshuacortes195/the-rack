# what fills the slide around a red dot once the factory plate with the rear sight comes off.
# the dot itself is dot507 out of gunparts.py, the page moves it onto each gun
import sys

import numpy as np

import k2k11 as kim
import operator1911 as op
import prodigy as pro
import staccatop as p
from plain import glue, skin, write
from solid import Block, both


# seat is the flat bed under the dot, then a filled in piece behind it and one in front if there's room left
def deck(crown, side, move, seat, *fills, stuff="receiver"):
    out = []
    for i, (x0, x1, low, high) in enumerate([seat, *fills]):
        b = Block((x0 + move - 1, low - 1, -13), (x1 + move + 1, high + 1, 13), 0.25)
        f = both(np.maximum(np.abs(b.x - (x0 + x1) / 2 - move) - (x1 - x0) / 2, np.maximum(low - b.y, b.y - high)), np.abs(b.z) - side, 0.3)
        out.append(skin(b, both(f, crown(b) - 0.2, 0.3), 5000 if i else 3000))
    return {stuff: glue(*out)}


# the kimber's slide is flat on top with one slant down each side. its plate is black, not the color of the slide
kimber = lambda b: np.maximum(b.y - kim.TOP, kim.edge(b, (6.3, kim.TOP), (kim.SIDE, 6.9)))

PLATES = {
    "staccatop": lambda: deck(p.crown, p.SIDE, 0, (43.2, 88.6, 5.4, 7.1), (33.4, 42.9, 7.1, 12.6)),
    "staccatocs": lambda: deck(p.crown, p.SIDE, -3.7, (43.2, 88.6, 5.4, 7.1), (33.4, 42.9, 7.1, 12.6)),
    "operator1911": lambda: deck(op.crown, op.SIDE, 0, (33.2, 84.8, 3.9, 6.4), (28.6, 32.9, 6.3, 12.6), (79.4, 84.8, 6.0, 12.6)),
    "prodigy": lambda: deck(pro.crown, pro.SIDE, 0, (34.5, 86.7, 4.2, 6.7), (29.8, 34.2, 6.6, 12.6), (80.9, 86.7, 6.3, 12.6)),
    "k2k11": lambda: deck(kimber, kim.SIDE, 0, (31.2, 88.5, 6.65, 8.2), (31.2, 35.2, 8.1, 12.6), (81.2, 88.5, 8.1, 12.6), stuff="hard"),
}

if __name__ == "__main__":
    for name in sys.argv[2:] or PLATES:
        write(f"{sys.argv[1]}/{name}-deck.glb", PLATES[name]())
