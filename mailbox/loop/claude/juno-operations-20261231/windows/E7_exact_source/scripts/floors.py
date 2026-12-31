#!/usr/bin/env python3
"""floors.py - HARD MINIMUMS. PROTECTED FILE. usage: python scripts/floors.py  (prints the table)
FLOOR  = AT LEAST this, and it is STILL TRASH. Below it the run STOPS.
TARGET = what is expected: many times more. Between floor and target the line reads STILL TRASH.
The numbers live in code on purpose: config/user.json cannot lower them."""
import os
from common import *

#  key: (floor, target, "min"|"max", needs_material, text)
F = {
 "footage_minutes":   (5, 60, "min", True,  "minutes of source footage"),
 "source_short_side": (720, 1080, "min", True, "source resolution, short side px"),
 "source_fps":        (29, 59, "min", True,  "source frames per second"),
 "coverage_pct":      (99, 100, "min", False, "% of every footage file analysed"),
 "analysis_fps":      (30, 60, "min", False, "machine-analysed frames per second of footage"),
 "review_fps":        (2, 8, "min", False,   "frames per second of the FULL footage that the AI looks at (1 per 10 s is 20x too few)"),
 "keeps":             (40, 150, "min", True, "usable ranges marked while reviewing"),
 "kept_seconds":      (90, 600, "min", True, "seconds of usable footage marked (edit is ~24 s)"),
 "keep_intro":        (5, 20, "min", True,   "intro ranges (army / wide / establishing)"),
 "keep_third":        (8, 40, "min", True,   "hero ranges (character clearly visible)"),
 "keep_fight":        (15, 80, "min", True,  "fight ranges (hits / kills / explosions)"),
 "songs":             (3, 15, "min", True,   "songs analysed before choosing"),
 "variants":          (200, 1000, "min", False, "complete edit plans built and scored before one is chosen"),
 "title_candidates":  (30, 100, "min", False, "title / hook concepts written"),
 "shots_per_s":       (1.2, 1.8, "min", False, "shots per second of the edit"),
 "chorus_cuts_per_s": (1.3, 1.9, "min", False, "cuts per second after the chorus hits"),
 "distinct_moments":  (20, 30, "min", True,  "different footage moments in one edit"),
 "max_uses":          (2, 1, "max", True,    "times one moment is used"),
 "overlap_seconds":   (0.1, 0.0, "max", True, "seconds of source footage shown twice"),
 "adjacent_same":     (0, 0, "max", False,   "back-to-back shots of the same moment"),
 "longest_build":     (2.6, 2.0, "max", False, "longest shot before the chorus, s"),
 "longest_chorus":    (1.1, 0.8, "max", False, "longest shot after the chorus, s"),
 "junk_shots":        (0, 0, "max", False,   "shots containing menu / blank / near-black frames"),
 "unframed_shots":    (0, 0, "max", False,   "shots without a hand-made box on the subject"),
 "outside_range":     (0, 0, "max", False,   "shots that run outside the ranges you marked"),
 "character_pct":     (55, 80, "min", True,  "% of chorus shots that show a character big in frame"),
 "isolated_pct":      (50, 80, "min", True,  "% of chorus shots where the character is cleanly cut out from the background"),
 "hues":              (3, 5, "min", False,   "different solid background colours in the chorus"),
 "strip_fps":         (10, 60, "min", False, "frames per second of every chosen shot checked close-up"),
 "final_fps":         (6, 30, "min", False,  "frames per second of the finished video re-watched"),
 "twin_shots":        (0, 0, "max", False,   "back-to-back shots that look the same in the finished video"),
 "render_size":       (1080, 1080, "min", False, "output width px"),
 "render_fps":        (60, 60, "min", False, "output frames per second"),
}

def override():
    return bool((jload(os.path.join(WORK, "override.json")) or {}).get("owner_accepts_below_floor"))

INPUTS = ("songs", "footage_minutes", "source_short_side", "source_fps")   # what the owner supplies: too little always stops, unless the owner accepts it

def blind():
    return bool((jload(os.path.join(WORK, "override.json")) or {}).get("no_eyes"))

def judge(key, value):
    """-> (ok_to_continue, line)"""
    floor, target, kind, material, text = F[key]
    meets = value >= floor - 1e-9 if kind == "min" else value <= floor + 1e-9
    good = value >= target - 1e-9 if kind == "min" else value <= target + 1e-9
    if good:
        v = "OK"
    elif meets:
        v = "STILL TRASH (only the floor)"
    elif material and override():
        v = "BELOW FLOOR - TRASH (owner accepted)"
    elif material and blind() and key not in INPUTS:
        v = "BELOW FLOOR - TRASH (automatic pick)"   # --no-eyes: nobody can mark more ranges, so it is reported instead of stopping
    else:
        v = "FAIL - BELOW FLOOR"
    val = ("%.2f" % value).rstrip("0").rstrip(".")
    return (not v.startswith("FAIL")), "%-28s %s: %s  (%s %s, expected %s)" % (v, text, val, "at least" if kind == "min" else "at most", floor, target)

def check(pairs):
    """pairs = [(key, value)] -> (all_ok, lines, failed_keys)"""
    ok, lines, bad = True, [], []
    for k, v in pairs:
        good, ln = judge(k, v)
        lines.append(ln)
        if not good:
            ok = False; bad.append(k)
    return ok, lines, bad

def material_pairs(cfg):
    foot = jload(os.path.join(WORK, "footage.json")) or []
    if not foot:
        return []
    return [("footage_minutes", sum(f["duration"] for f in foot) / 60.0),
            ("source_short_side", min(min(f["width"], f["height"]) for f in foot)),
            ("source_fps", min(f["fps"] for f in foot)),
            ("coverage_pct", min(100.0, min(100.0 * f["analysed"] / max(f["duration"], 1e-3) for f in foot))),
            ("analysis_fps", 1.0 / foot[0]["step"])]

def main():
    for k, (floor, target, kind, material, text) in F.items():
        print("%-18s %s %-6s | expected %-6s | %s" % (k, "at least" if kind == "min" else "at most ", floor, target, text))

if __name__ == "__main__":
    main()
