"""Append ONE finished/uploaded short to the right published.json in the right schema (so due.py stays correct). Refuses duplicates.
usage: python tools/log_short.py --channel ashen|shoebilly --slug nye --title "T" --publish-at 2026-12-17T18:30:00-05:00 [--video-id ID] [--gate PASS] [--note "..."] [--topic "..."]"""
import argparse, json, pathlib, datetime
from datetime import timezone
ROOT = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("--channel", required=True, choices=["ashen", "shoebilly"]); ap.add_argument("--slug", required=True); ap.add_argument("--title", required=True)
ap.add_argument("--publish-at", required=True); ap.add_argument("--video-id", default=None); ap.add_argument("--gate", default="PASS"); ap.add_argument("--note", default=""); ap.add_argument("--topic", default="")
a = ap.parse_args()
f = ROOT / ("state/ashen/published.json" if a.channel == "ashen" else "state/published.json")
d = json.load(open(f, encoding="utf-8")); lst = d if isinstance(d, list) else d["items"]
if any(e.get("slug") == a.slug or (a.video_id and e.get("video_id") == a.video_id) for e in lst): raise SystemExit("already logged: " + a.slug)
pa = datetime.datetime.fromisoformat(a.publish_at.replace("Z", "+00:00")); assert pa.tzinfo, "publish-at needs an offset"
if a.channel == "ashen":
    e = {"date": datetime.date.today().isoformat(), "slug": a.slug, "title": a.title, "publish_at": pa.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"), "video_id": a.video_id, "gate": a.gate, "note": a.note, "series": "sb3d_explainer"}
else:
    from zoneinfo import ZoneInfo
    et = pa.astimezone(ZoneInfo("America/New_York"))
    e = {"date": datetime.date.today().isoformat(), "slug": a.slug, "title": a.title, "topic": a.topic, "video_id": a.video_id, "slot": et.strftime("%Y-%m-%d %H:%M") + " America/New_York", "status": "scheduled", "gate": a.gate, "note": a.note}
lst.append(e); json.dump(d, open(f, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("logged", a.channel, a.slug)
