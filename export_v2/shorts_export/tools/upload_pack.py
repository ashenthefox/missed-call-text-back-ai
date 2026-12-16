"""Make a ready-to-paste upload pack for the Chrome/Studio route (no API). usage:
python tools/upload_pack.py --channel ashen|shoebilly --slug nye --title "T" --description-file d.txt --tags a,b --publish-at 2026-12-17T18:30:00-05:00
Writes shorts_out/<slug>_UPLOAD.md and prints it: file path + size, channel to pick, title, description, tags, exact slot in ET and in THIS computer's local time, and a checklist.
Run `python tools/upload_pack.py ... --check` to validate only."""
import argparse, os, pathlib, sys, datetime as dt
from zoneinfo import ZoneInfo
root = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("--channel", required=True, choices=["ashen", "shoebilly"]); ap.add_argument("--slug", required=True); ap.add_argument("--title", required=True)
ap.add_argument("--description-file", required=True); ap.add_argument("--tags", default=""); ap.add_argument("--publish-at", required=True); ap.add_argument("--check", action="store_true")
a = ap.parse_args()
mp4 = next((p for p in (root / "shorts_out" / f"{a.slug}_final.mp4", root / f"{a.slug}_final.mp4") if p.exists()), None)
desc = open(a.description_file, encoding="utf-8").read().strip()
pa = dt.datetime.fromisoformat(a.publish_at.replace("Z", "+00:00")); assert pa.tzinfo, "publish-at needs a UTC offset"
et = pa.astimezone(ZoneInfo("America/New_York")); loc = pa.astimezone(); now = dt.datetime.now(dt.timezone.utc)
problems = []
if not mp4: problems.append(f"final video not found: shorts_out/{a.slug}_final.mp4")
if not (4 <= len(a.title.split()) <= 12 and len(a.title) <= 100): problems.append("title must be 4-12 words, <=100 chars")
if (pa - now).total_seconds() < 1800: problems.append("publish time is less than 30 min away or in the past")
if len(desc.encode()) > 5000: problems.append("description over 5000 bytes")
if len(a.tags) > 450: problems.append("tags over 450 chars")
if et.strftime("%H:%M") != ("18:30" if a.channel == "ashen" else "12:30"): problems.append(f"slot {et:%H:%M} ET is not this channel's usual slot ({'18:30' if a.channel == 'ashen' else '12:30'} ET)")
who = {"ashen": "AshenTheFox  (@ashenthefox, channel id UCOHZFVF2mzJrue9RUa42kqg)", "shoebilly": "ShoeBilly_  (@shoebilly_67)"}[a.channel]
out = f"""# UPLOAD PACK: {a.slug}  ->  {who}
PROBLEMS: {'; '.join(problems) if problems else 'none'}
VIDEO FILE: {mp4}  ({(mp4.stat().st_size/1e6 if mp4 else 0):.1f} MB)
CHANNEL TO PICK IN STUDIO: {who}  (verify the handle in the avatar menu BEFORE uploading)
TITLE: {a.title}
TAGS (Show more -> Tags): {a.tags}
VISIBILITY: Schedule (never Public / never Unlisted)
SCHEDULE DATE+TIME: {et:%A %Y-%m-%d %I:%M %p} Eastern (America/New_York)
  = {loc:%A %Y-%m-%d %I:%M %p} in THIS computer's time zone ({loc.tzname()}, UTC{loc:%z}). Studio's schedule box shows its own time zone label: enter the time that matches the label.
  = {pa.astimezone(dt.timezone.utc):%Y-%m-%d %H:%M} UTC
AUDIENCE: No, it's not made for kids. Altered/synthetic content: No (stylized 3D, not realistic people/places). Paid promotion: NOT ticked. Category: Entertainment. Comments: on.
DESCRIPTION (paste exactly):
-----
{desc}
-----
AFTER SCHEDULING: Studio -> Content -> (Shorts / Scheduled filter) must list this title with the date above. Copy the video id from its URL, then:
  python tools/log_short.py --channel {a.channel} --slug {a.slug} --title "{a.title}" --publish-at {a.publish_at} --video-id <ID>
"""
print(out)
if not a.check: (root / "shorts_out").mkdir(exist_ok=True); (root / "shorts_out" / f"{a.slug}_UPLOAD.md").write_text(out, encoding="utf-8")
sys.exit(1 if problems else 0)
