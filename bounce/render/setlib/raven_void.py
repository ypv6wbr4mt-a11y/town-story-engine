"""Pure black, for the end card (saved set; metadata in raven_void.json). Built for "Every Child Is Born With a Curse"."""
import math
import random

import curse_fx as FX
import neon_kit as N
import proplib
import raven_kit as R
import sets as S
import sets_school as K
from sets import Batch, plane

def build(rng, lk):
    plane("rv_floor", -400, -400, 400, 400, -0.02, N.m("rv_floor", "#020104", 0.4))
    S.point((0, 7, 6), "#a878ff", 500, 2.0)
