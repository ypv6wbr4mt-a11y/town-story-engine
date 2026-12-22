"""key_city: neon_street with key signs and the Locksmith's key tower (one key, 2026-12-22). Golden hour by default
("city_dusk"); use the beat look "purple_storm" once the Locksmith arrives. Marks: see neon_street.py."""
import importlib.util
import os

import bpy

import neon_kit as N

_sp = importlib.util.spec_from_file_location("setlib_neon_street", os.path.join(os.path.dirname(os.path.abspath(__file__)), "neon_street.py"))
_ns = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_ns)


def build(rng, lk):
    lk["theme"] = "keys"
    N.BODY = "#3d5488"
    _ns.build(rng, lk)
    for o in bpy.data.objects:                       # small coloured fills: no shadows (much faster without a GPU)
        if o.type == "LIGHT" and o.data.type == "POINT":
            o.data.use_shadow = False
