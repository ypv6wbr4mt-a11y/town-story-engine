"""Look at the academy uniforms: two rows of students, the hero and the principal in front."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C  # noqa

def build():
    S = anim.Scene("uniformtest", duration=2 / 24, set_name="baseplate")
    names = "remy kai milo mia nora zoe rosa dex lily jax tess theo mom ben".split()
    k = [S.actor("k%d" % i, avatar="ac_" + n, x=9 - 3 * (i % 7), y=-3 - 4 * (i // 7), yaw=0) for i, n in enumerate(names)]
    h, p = S.actor("h", avatar="ac_hero", x=2, y=2, yaw=0), S.actor("p", avatar="ac_principal", x=-2, y=2, yaw=0)
    C.shot(S, 0, k, size="medium", height="high", move="hold"); C.shot(S, 1 / 24, [h, p], size="medium", move="hold")
    return S
