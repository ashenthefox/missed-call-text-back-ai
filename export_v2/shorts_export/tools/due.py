"""What is due? Reads state/published.json (ShoeBilly) and state/ashen/published.json (Ashen) and prints the next free slot per channel.
usage: python tools/due.py [--lead-hours 4] [--horizon-days 2]      (prints JSON on the last line)"""
import json, sys, pathlib, re
from datetime import datetime, timedelta, timezone
try:
    from zoneinfo import ZoneInfo
    ET = ZoneInfo("America/New_York")
except Exception as e:
    sys.exit("timezone database missing (Windows needs:  python -m pip install tzdata): %s" % e)
root = pathlib.Path(__file__).resolve().parent.parent
lead = float(sys.argv[sys.argv.index("--lead-hours") + 1]) if "--lead-hours" in sys.argv else 4.0
hor = float(sys.argv[sys.argv.index("--horizon-days") + 1]) if "--horizon-days" in sys.argv else 2.0
now = datetime.now(ET)
print("now (computer clock, shown in ET):", now.strftime("%a %Y-%m-%d %H:%M"), "- if this is wrong, STOP and tell the owner: slots depend on it")
CH = {"shoebilly": ("state/published.json", (12, 30)), "ashen": ("state/ashen/published.json", (18, 30))}
def entry_dt(e):
    if e.get("publish_at"): return datetime.fromisoformat(e["publish_at"].replace("Z", "+00:00")).astimezone(ET)
    m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2})", e.get("slot") or "")
    if m: return datetime(*map(int, m.group(1).split("-")), int(m.group(2)), int(m.group(3)), tzinfo=ET)
    return None
out = {}
for ch, (path, (hh, mm)) in CH.items():
    d = json.load(open(root / path, encoding="utf-8")); d = d if isinstance(d, list) else d.get("items", [])
    live = [(dt, e) for e in d for dt in [entry_dt(e)] if dt and not re.search(r"unscheduled|superseded|deleted", str(e.get("note", "")), re.I)]
    latest = max((x[0] for x in live), default=None)
    day = (latest.date() + timedelta(days=1)) if latest else now.date()
    cand = datetime(day.year, day.month, day.day, hh, mm, tzinfo=ET)
    while cand < now + timedelta(hours=lead): cand += timedelta(days=1)
    due = cand <= now + timedelta(days=hor)
    out[ch] = {"latest_publish_et": latest.isoformat() if latest else None, "next_slot_et": cand.isoformat(), "next_slot_utc": cand.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"), "due": due}
    print(f"{ch:10s} latest={out[ch]['latest_publish_et']}  next_slot={cand:%a %Y-%m-%d %H:%M} ET  DUE={due}")
import glob, os
pub = " ".join(open(root / f, encoding="utf-8").read() for f in ("state/published.json", "state/ashen/published.json")).lower()
for m in glob.glob(str(root / "shorts_out" / "*_final.mp4")) + glob.glob(str(root / "*_final.mp4")):
    slug = os.path.basename(m).replace("_final.mp4", "").lower()
    if slug not in pub and slug.replace("_", "-") not in pub: print(f"WARNING finished but NOT logged/uploaded? {os.path.basename(m)} - check Studio before making another short")
for pat in ("*_frames", "*_vo"):
    for d in glob.glob(str(root / pat)):
        print("IN PROGRESS or leftover:", os.path.basename(d), "(run: python tools/where.py)")
print("order: ashen first, then shoebilly; one short per channel per call; never two renders at once")
print(json.dumps(out))
