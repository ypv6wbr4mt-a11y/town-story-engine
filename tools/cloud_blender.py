#!/usr/bin/env python3
"""Stand-in for the `blender` command in the cloud workspace, using the bpy package (pip install bpy).
Handles: -b/--background, --factory-startup, --python/-P <file>, --python-expr <code>, -- <script args>."""
import runpy
import sys

args = sys.argv[1:]
rest = []
if "--" in args:
    i = args.index("--")
    args, rest = args[:i], args[i:]
todo = []
j = 0
while j < len(args):
    a = args[j]
    if a in ("--python", "-P"):
        todo.append(("file", args[j + 1])); j += 2; continue
    if a == "--python-expr":
        todo.append(("expr", args[j + 1])); j += 2; continue
    if a in ("-v", "--version"):
        import bpy
        print("Blender", bpy.app.version_string); sys.exit(0)
    j += 1   # -b, --factory-startup, -noaudio etc.: nothing to do

import bpy  # noqa: E402,F401
sys.argv = ["blender"] + sys.argv[1:]
for kind, what in todo:
    if kind == "file":
        sys.argv = ["blender"] + args + rest
        runpy.run_path(what, run_name="__main__")
    else:
        exec(compile(what, "<expr>", "exec"), {"__name__": "__main__"})
