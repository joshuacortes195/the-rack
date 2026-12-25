# colors for wood, worked out from where a spot sits in the block it was cut from
import numpy as np

from paint import Grain
from solid import ramp

grain = Grain(4)


# soft noise in a few sizes at once
def cloud(a, b, size, size_b, layers=3):
    out, k = 0, 1.0
    for i in range(layers):
        out = out + k * grain.read(np.asarray(a) + 31.7 * i, np.asarray(b) + 17.3 * i, size / 2 ** i, size_b / 2 ** i)
        k *= 0.55
    return out / 1.35


# oiled walnut: dark lines along the grain, stripes of flame across it, and tiny open pores.
# figure is how strong the flame is, plain grades have almost none
def walnut(x, y, z, figure=1.0):
    wave = 7 * cloud(x, z * 0.6 + y * 0.3, 90, 50, 2)
    ring = y + 0.55 * np.abs(z) + wave
    vein = cloud(x, ring, 160, 7.0, 3)
    flame = cloud(x + 0.35 * y + 0.3 * wave, y + z * 0.4, 5.5, 34, 2) * (0.55 + 0.45 * np.clip(cloud(x, y, 60, 40, 2) + 0.6, 0, 1.6))
    fine = cloud(x + 0.5 * y + 0.4 * wave, y + z * 0.4, 1.7, 16, 2)
    t = np.clip(0.46 + 0.17 * figure * flame + 0.12 * vein + 0.13 * fine, 0, 1)[:, None]
    dark, mid, light = np.array([0.026, 0.0055, 0.0032]), np.array([0.120, 0.0235, 0.0088]), np.array([0.255, 0.066, 0.022])
    c = np.where(t < 0.5, dark + (mid - dark) * t * 2, mid + (light - mid) * (t * 2 - 1))
    line = ramp(0.75, 1.7, cloud(x, ring, 210, 3.4, 2))[:, None]
    c = c * (1 - 0.62 * line)
    pore = ramp(1.3, 2.3, grain.read(x, ring * 1.0 + z * 0.8, 3.6, 0.24))
    return c * (1 - 0.45 * pore)[:, None], pore


# shedua: golden brown with straight darker stripes running the long way
def shedua(along, across, deep):
    wave = 5 * cloud(along, across * 0.4 + deep * 0.3, 120, 60, 2)
    ring = deep + 0.35 * across + wave
    stripe = cloud(along, ring, 260, 5.0, 3)
    fine = cloud(along, ring + across * 0.7, 26, 1.1, 2)
    t = np.clip(0.55 + 0.2 * stripe + 0.12 * fine, 0, 1)[:, None]
    dark, mid, light = np.array([0.045, 0.014, 0.0055]), np.array([0.205, 0.075, 0.024]), np.array([0.40, 0.175, 0.062])
    c = np.where(t < 0.5, dark + (mid - dark) * t * 2, mid + (light - mid) * (t * 2 - 1))
    line = ramp(0.8, 1.7, cloud(along, ring, 300, 2.6, 2))[:, None]
    c = c * (1 - 0.55 * line)
    pore = ramp(1.4, 2.4, grain.read(along, ring + across, 5.0, 0.3))
    return c * (1 - 0.4 * pore)[:, None], pore


# birch or beech stained brown: an even color, thin growth lines and tiny flecks
def birch(x, y, z, color=(0.285, 0.108, 0.040)):
    wave = 9 * cloud(x, y * 0.7 + z * 0.4, 110, 60, 2)
    ring = np.abs(((y * 0.8 + z * 0.9 + wave * 2.2 + 0.02 * x) / 7.5) % 1 - 0.5) * 2
    line = ramp(0.86, 1.0, ring) * np.clip(0.55 + 0.6 * cloud(x, y, 40, 25, 2), 0, 1)
    fleck = grain.read(x, y + z * 0.6, 2.6, 0.5)
    t = 1 + 0.15 * cloud(x, y + z, 70, 24, 3) + 0.10 * fleck + 0.09 * cloud(x, y + z * 0.6, 14, 0.5, 2)
    c = np.array(color) * np.clip(t, 0.4, 1.6)[:, None]
    # darker parts go redder, not just darker
    c = c * (1 - np.array([0.16, 0.22, 0.27]) * line[:, None])
    return c, ramp(1.2, 2.2, fleck)


# gray laminate: thin sheets glued side by side, so cutting through them leaves wavy bands like lines on a map
SHADES = np.random.default_rng(12).random(64)


GRAY = ((0.030, 0.030, 0.036), (0.125, 0.123, 0.130), (0.42, 0.375, 0.295))
ROSE = ((0.020, 0.0115, 0.010), (0.078, 0.033, 0.021), (0.185, 0.080, 0.046))


def laminate(x, y, z, shades=GRAY):
    # the sheets are almost flat, so the bands come from how the stock is carved through them
    k = (z + 0.16 * cloud(x, y, 80, 34, 2) + 0.05 * cloud(x, y, 12, 5, 2)) / 1.5
    i = np.floor(k).astype(int)
    pick = SHADES[i % 64]
    # every sheet has its own grain: hair thin threads, wider streaks and soft patches where the dye took less
    thread = cloud(x * 1.0 + 40 * i, y + 13 * i, 16, 0.34, 2)
    streak = cloud(x + 71 * i, y + 0.02 * x + 29 * i, 46, 1.6, 3)
    patch = cloud(x + 25 * i, y - 19 * i, 26, 8, 3)
    coal, ash, cream = (np.array(s) for s in shades)
    t = np.clip(0.40 + 0.34 * (pick - 0.5) + 0.13 * thread + 0.14 * streak + 0.15 * patch, 0, 1)[:, None]
    c = np.where(t < 0.55, coal + (ash - coal) * t / 0.55, ash + (cream - ash) * (t - 0.55) / 0.45)
    # dye soaks into the edges of each sheet, and the glue is a thin line in the middle of that
    edge = np.abs(k - np.round(k))
    soak = np.clip(1 - edge / 0.24, 0, 1) ** 1.5
    glue = np.clip(1 - edge / 0.05, 0, 1)
    return c * (1 - 0.5 * soak - 0.3 * glue)[:, None], np.clip(thread - 0.9, 0, 1)
