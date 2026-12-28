"""Props for "Every Child Is Born With a Curse" (registered in proplib.BUILDERS; sizes in core/propinfo.py)."""


def _crystal(k, col, core, glow, dark=False):
    k.cyl(2.6, 0.5, (0, 0, 0.25), "#4a4468", sides=10)
    k.cyl(2.0, 0.6, (0, 0, 0.75), "#2b2744", sides=10)
    k.cyl(0.55, 1.6, (0, 0, 1.8), col, r2=1.55, sides=6, rough=0.12, emit=glow, bevel=0.02)
    k.cyl(1.55, 2.2, (0, 0, 3.7), col, r2=1.35, sides=6, rough=0.12, emit=glow, bevel=0.02)
    k.cyl(1.35, 3.0, (0, 0, 6.3), col, r2=0.04, sides=6, rough=0.12, emit=glow, bevel=0.0)
    for (x, y, r, h, tx, ty) in ((-1.7, 0.4, 0.42, 2.6, -8, -16), (1.7, -0.2, 0.5, 3.1, 6, 15), (0.7, 1.5, 0.3, 1.7, -18, 6),
                                 (-0.8, -1.5, 0.4, 2.2, 16, -8)):
        k.cyl(r, h, (x, y, 1.0 + h / 2), col, rot=(tx, ty, 0), r2=0.03, sides=6, rough=0.12, emit=glow, bevel=0.0)
    if dark:                                   # purple light bleeding out of the cracks
        for (x, z, r, L) in ((0.3, 3.4, 30, 1.5), (-0.45, 4.2, -35, 1.2), (0.1, 5.2, 20, 1.6), (0.55, 4.6, -20, 0.8), (-0.3, 2.6, 25, 0.9), (0.0, 6.4, -12, 0.9)):
            k.box((0.1, 0.12, L), (x, 1.34 - abs(x) * 0.35 - max(0, z - 4.8) * 0.42, z), core, rot=(max(0, z - 4.8) * 14 - 2, r, 0), emit=9.0, bevel=0)
    else:
        k.cyl(0.35, 3.8, (0, 0, 4.2), core, r2=0.1, sides=6, emit=glow * 2.5, bevel=0.0)


def crystal_clear(k): _crystal(k, "#8fa7d8", "#dbeafe", 0.35)
def crystal_blue(k): _crystal(k, "#38a3ff", "#dbeafe", 1.7)
def crystal_red(k): _crystal(k, "#ff2f4f", "#ffe4e6", 1.7)
def crystal_black(k): _crystal(k, "#0a0712", "#b45cff", 0.0, True)


def iron_gate(k):
    """Tall academy gates (closed), spiked, with a chain and a padlock (front +y)."""
    ir = "#2a2638"
    for sx in (-1, 1):
        k.box((1.8, 1.8, 11.0), (sx * 7.2, 0, 5.5), "#4a4468", bevel=0.1)
        k.cyl(1.4, 2.0, (sx * 7.2, 0, 12.0), "#241f3a", r2=0.05, sides=4, rot=(0, 0, 45))
        k.box((0.9, 0.9, 1.2), (sx * 7.2, 0.95, 8.4), "#a855f7", emit=5.0)
    for i in range(13):
        x = -6.0 + i
        k.box((0.16, 0.16, 8.4), (x, 0, 4.4), ir, rough=0.35, bevel=0.02)
        k.cyl(0.2, 0.7, (x, 0, 8.9), ir, r2=0.0, sides=4, bevel=0)
    for z in (0.7, 2.2, 7.6):
        k.box((12.4, 0.22, 0.26), (0, 0, z), ir, rough=0.35, bevel=0.02)
    k.box((1.0, 0.45, 1.1), (0, 0.25, 2.3), "#b08d3a", rough=0.3, bevel=0.08)


def cake(k):
    k.cyl(1.35, 0.9, (0, 0, 0.45), "#f3e8ff", sides=24, bevel=0.1)
    k.cyl(1.4, 0.18, (0, 0, 0.92), "#a855f7", sides=24, bevel=0.06)
    k.cyl(0.95, 0.7, (0, 0, 1.3), "#f3e8ff", sides=24, bevel=0.1)
    k.cyl(1.0, 0.15, (0, 0, 1.66), "#a855f7", sides=24, bevel=0.05)
    import math
    for i in range(5):
        a = 2 * math.pi * i / 5
        k.cyl(0.07, 0.55, (0.6 * math.cos(a), 0.6 * math.sin(a), 1.95), "#fde68a", sides=8, bevel=0)


def cake_lit(k):
    cake(k)
    import math
    for i in range(5):
        a = 2 * math.pi * i / 5
        k.cyl(0.11, 0.34, (0.6 * math.cos(a), 0.6 * math.sin(a), 2.4), "#ffb43a", r2=0.0, sides=8, emit=9.0, bevel=0)


def birthday_table(k):
    k.box((5.0, 3.0, 0.3), (0, 0, 2.55), "#5b3a5e", bevel=0.08)
    k.box((4.6, 2.6, 0.9), (0, 0, 2.0), "#7c3aed", bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.3, 0.3, 2.4), (sx * 2.1, sy * 1.1, 1.2), "#3a2540")


def school_desk(k):
    k.box((3.0, 1.9, 0.22), (0, 0, 2.55), "#6b4a3a", bevel=0.06)
    k.box((2.7, 1.5, 0.5), (0, -0.05, 2.2), "#3a2a35")
    for sx in (-1, 1):
        k.box((0.2, 1.5, 2.3), (sx * 1.35, 0, 1.15), "#1f1b2c")
    k.box((1.0, 0.7, 0.12), (0.5, 0.1, 2.72), "#e9d5ff", rot=(0, 0, 8))


def old_book(k):
    """The oldest book in the academy, open on its stone stand (pages face +y and up)."""
    k.box((2.0, 1.6, 0.4), (0, 0, 0.2), "#3b3654")
    k.box((0.9, 0.8, 2.6), (0, 0, 1.6), "#55506e")
    k.box((3.2, 2.0, 0.2), (0, 0.0, 3.0), "#3b3654", rot=(22, 0, 0))
    k.box((3.5, 2.3, 0.16), (0, 0.05, 3.18), "#4a1d2e", rot=(22, 0, 0))
    for sx in (-1, 1):
        k.box((1.62, 2.1, 0.22), (sx * 0.83, 0.05, 3.32), "#efe0bb", rot=(22, sx * -5, 0), bevel=0.04)
        for j in range(5):
            k.box((1.15, 0.09, 0.03), (sx * 0.83, 0.7 - j * 0.32, 3.44 + (0.7 - j * 0.32) * 0.40), "#7c3aed", rot=(22, sx * -5, 0), emit=2.5, bevel=0)


def dust_sheet(k):
    """The cloth over the painting."""
    k.box((9.6, 0.5, 11.6), (0, 0, 5.8), "#8d86a8", rough=0.95, bevel=0.2)
    for i in range(9):
        k.box((0.4, 0.35, 11.2 - (i % 3)), (-4.2 + i * 1.05, 0.3, 5.9), "#a49dc0" if i % 2 else "#79718f", rough=0.95, bevel=0.15)


def stone_coffin(k):
    k.box((5.4, 2.6, 8.8), (0, -0.6, 4.4), "#2b2744", bevel=0.12)
    k.box((4.0, 0.6, 7.6), (0, 0.75, 4.2), "#0d0a16", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.7, 0.9, 8.6), (sx * 2.35, 0.7, 4.3), "#4a4468", bevel=0.1)
        k.box((0.14, 0.1, 6.6), (sx * 2.35, 1.18, 4.4), "#a855f7", emit=5.0, bevel=0)
    k.box((5.6, 1.2, 0.9), (0, 0.5, 8.7), "#4a4468", bevel=0.1)


SIZES = dict(crystal_clear=(5.2, 5.2, 7.9), crystal_blue=(5.2, 5.2, 7.9), crystal_red=(5.2, 5.2, 7.9), crystal_black=(5.2, 5.2, 7.9),
             iron_gate=(16.2, 1.8, 13.0), cake=(2.8, 2.8, 2.2), cake_lit=(2.8, 2.8, 2.6), birthday_table=(5.0, 3.0, 2.7),
             school_desk=(3.0, 1.9, 2.8), old_book=(3.5, 2.4, 3.9), dust_sheet=(9.6, 0.8, 11.6), stone_coffin=(5.6, 3.0, 9.2))
BUILDERS = {k: globals()[k] for k in SIZES}
