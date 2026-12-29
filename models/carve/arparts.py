# every part of an ar style rifle in a file of its own, so any of them can be swapped on the page. they all share one set of
# coordinates, so a part fits whichever rifle it goes on. use: python arparts.py folder [names]
import sys

import ar
import ddm4
import magpul
import superduty
from plain import glue, write


def body(m, **more):
    ar.upper(m, **more)
    ar.lower(m)
    ar.charging(m)
    ar.buffer(m)
    superduty.barrel(m)


PARTS = {
    "ar-body": body,
    "ar-body-dd": lambda m: body(m, panels=((369.6, 36.4),)),
    "rail-mk16": superduty.guard, "rail-mfr": ddm4.guard,
    "stock-sopmod": ar.sopmod, "stock-dd": ddm4.stock,
    "grip-geissele": ar.grip, "grip-dd": ddm4.grip,
    "muzzle-geissele": superduty.muzzle, "muzzle-dd": ddm4.muzzle,
    "stock-moe": magpul.stock, "grip-k2": magpul.grip, "pmag30": magpul.magazine,
}


class Parts(dict):
    # makes room for a kind of part the first time it shows up
    def __missing__(self, k):
        self[k] = []
        return self[k]


if __name__ == "__main__":
    for name in sys.argv[2:] or PARTS:
        m = Parts()
        PARTS[name](m)
        write(f"{sys.argv[1]}/{name}.glb", {k: glue(*v) for k, v in m.items()})
        print(name, flush=True)
