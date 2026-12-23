"""Stills from free camera positions: SET=academy_hall CAMS="x,y,z,tx,ty,tz,fov;..." [LOOK=..] [PROPS="name,x,y,z,yaw;.."] python bounce/run.py bounce/scenes/camtest.py"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, propinfo  # noqa
from shots import path_cam  # noqa

def build():
    cams = [[float(v) for v in c.split(",")] for c in os.environ["CAMS"].split(";")]
    S = anim.Scene("camtest", duration=len(cams) / 24, set_name=os.environ["SET"])
    if os.environ.get("LOOK"):
        S.look = os.environ["LOOK"]
    for i, (n, x, y, w) in enumerate((("ac_hero", 0, 0, 0), ("ac_zoe", 4, -2, -20), ("ac_principal", -4, -2, 20))):
        S.actor("a%d" % i, avatar=n, x=x, y=y, yaw=w)
    for spec in filter(None, os.environ.get("PROPS", "").split(";")):
        nm, x, y, z, yaw = spec.split(",")
        S.props.append(dict(kind="lib", prop=nm, name=nm, pos=(float(x), float(y), float(z)), yaw=float(yaw), size=propinfo.size(nm)))
    for i, c in enumerate(cams):
        path_cam(S, i / 24, [[i / 24] + c])
    return S
