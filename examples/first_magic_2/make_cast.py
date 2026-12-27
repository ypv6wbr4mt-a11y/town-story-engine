"""New looks for "The First Magic, Part 2": Orion (the headmaster in his white and gold robe) and Mordren (the ancient
wizard from the end of part 1, now masked, black robe). Everyone else comes from part 1. Run: python examples/first_magic_2/make_cast.py"""
import importlib.util, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("fm_cast", os.path.join(HERE, "..", "first_magic", "make_cast.py")); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)


def mask(col, dark):
    """A smooth mask in front of the face, with two eye slits and a ridge."""
    f = lambda u, v: [(u - .5) * 1.34 * (1 - .32 * max(0, v - .55)), .50 - 1.06 * v, -.70 - .15 * np.sin(np.pi * u) - .05 * np.exp(-((u - .5) * 14) ** 2)]  # noqa: E731
    out = [C.sheet(f, 24, 14, col, "Head", "Mask")]
    for s in (-1, 1):
        out.append(C.sheet(lambda u, v, s=s: [s * (.11 + .34 * u), .10 + .16 * u - .15 * v * (1 - .5 * u), f(.5 + s * (.11 + .34 * u) / 1.34, .4)[2] - .02], 10, 2, dark, "Head", "Eye slit"))
        out.append(C.sheet(lambda u, v, s=s: [s * (.20 + .05 * v + .06 * u), -.06 - .42 * v, f(.5 + s * .24 / 1.34, .6)[2] - .02], 2, 8, dark, "Head", "Mask line"))
    return out


W = "#b4b9c8"
C.robe("fm_orion", "#E9BE98", "#f1ede2", "#cfc6b0", "#e8b53a", "Orion, the headmaster, in his white and gold robe", acc=C.cape("#f6f2e8", trim="#e8b53a") + C.hat("#f1ede2", "#e8b53a") + C.beard(W) + C.longhair(W), height=1.2)
C.robe("fm_mordren", "#b9b3a6", "#15101c", "#0c0a10", "#7a2cd0", "Mordren, the ancient wizard, masked", acc=C.cape("#0e0a14", trim="#7a2cd0") + C.crown("#8a7a3a") + C.beard("#c9c6cc", 2.1) + C.longhair("#c9c6cc") + mask("#cfc8d8", "#0a0612"), height=1.25)
