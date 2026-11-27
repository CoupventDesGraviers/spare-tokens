#!/usr/bin/env python3
"""Verifier for the Tammes problem in 3D.

Score = minimum angular distance (degrees) between any two of the N points.
Higher is better. Standard library only, deterministic.

Usage:
  verify.py FILE.json            print the score of a candidate
  verify.py FILE.json --against BEST.json
                                 exit 0 only if FILE strictly beats BEST
"""
import argparse
import json
import math
import sys

NORM_TOL = 1e-9      # points must lie on the unit sphere
IMPROVE_EPS = 1e-9   # strict improvement threshold, in degrees


def load(path):
    with open(path) as f:
        data = json.load(f)
    n = int(data["N"])
    pts = [tuple(float(c) for c in p) for p in data["points"]]
    if len(pts) != n:
        raise ValueError(f"expected {n} points, got {len(pts)}")
    for i, p in enumerate(pts):
        if len(p) != 3 or not all(math.isfinite(c) for c in p):
            raise ValueError(f"point {i} is not a finite 3D vector")
        if abs(math.sqrt(sum(c * c for c in p)) - 1.0) > NORM_TOL:
            raise ValueError(f"point {i} is not on the unit sphere (tol {NORM_TOL})")
    return n, pts


def score(pts):
    best = -1.0
    for i in range(len(pts)):
        a = pts[i]
        for j in range(i + 1, len(pts)):
            b = pts[j]
            dot = a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
            if dot > best:
                best = dot
    return math.degrees(math.acos(max(-1.0, min(1.0, best))))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("candidate")
    ap.add_argument("--against", help="current best file; exit 1 unless candidate is strictly better")
    args = ap.parse_args()
    try:
        n, pts = load(args.candidate)
    except Exception as e:  # invalid candidate
        print(f"INVALID: {e}")
        return 2
    s = score(pts)
    print(f"N={n} score={s:.9f}")
    if args.against:
        n0, pts0 = load(args.against)
        if n0 != n:
            print(f"INVALID: N mismatch ({n} vs {n0})")
            return 2
        s0 = score(pts0)
        print(f"current best={s0:.9f}")
        if s > s0 + IMPROVE_EPS:
            print("IMPROVED")
            return 0
        print("NOT IMPROVED")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
