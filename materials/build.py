#!/usr/bin/env python3
"""python3 materials/build.py [code ...]   builds the named sessions, or every session with a source file."""
import os, runpy, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import pagelib
codes = sys.argv[1:] or [c for c in pagelib.S if os.path.exists(f"{H}/src/{c}.py")]
for c in codes:
    try:
        print("wrote", pagelib.render(c, runpy.run_path(f"{H}/src/{c}.py")["PAGE"]))
    except pagelib.Fit as e:
        raise SystemExit(f"{c}: FIGURE TEXT DOES NOT FIT: {e}")
