"""key_void: nothing but darkness (one key's last shot: a new key starts to glow)."""
import neon_kit as N
from sets import plane


def build(rng, lk):
    plane("kv_floor", -80, -80, 80, 80, 0.0, N.m("kv_floor", "#030206", 0.2, spec=0.4))
