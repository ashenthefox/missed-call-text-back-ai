"""Upload ONE video to YouTube as private + scheduled (YouTube Data API v3). UNTESTED here: needs your Google OAuth.
Setup once: pip install google-api-python-client google-auth-oauthlib ; create an OAuth client (Desktop app) in Google Cloud Console,
enable "YouTube Data API v3", save the JSON as tokens/client_secret.json. First run opens a browser: choose the right CHANNEL account.
IMPORTANT: API projects created after 2020-07-28 that have not passed YouTube's API audit get every upload LOCKED PRIVATE (scheduling will not
publish it). If that happens, use the Studio checklist (STUDIO_UPLOAD_CHECKLIST.md) instead.
usage: python tools/upload_youtube.py --channel ashen --file X.mp4 --title "T" --description-file d.txt --tags a,b --publish-at 2026-12-17T18:30:00-05:00"""
import argparse, json, os, pathlib, sys, time
root = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--channel", required=True, choices=["ashen", "shoebilly"]); ap.add_argument("--file", required=True); ap.add_argument("--title", required=True)
ap.add_argument("--description-file", required=True); ap.add_argument("--tags", default=""); ap.add_argument("--publish-at", required=True)
ap.add_argument("--category", default="24"); ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()
desc = open(a.description_file, encoding="utf-8").read()
body = {"snippet": {"title": a.title, "description": desc, "tags": [t for t in a.tags.split(",") if t], "categoryId": a.category},
        "status": {"privacyStatus": "private", "publishAt": a.publish_at, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False, "license": "youtube", "embeddable": True}}
assert 4 <= len(a.title.split()) <= 12 and len(a.title) <= 100, "title length"
from datetime import datetime, timezone
_pa = datetime.fromisoformat(a.publish_at.replace("Z", "+00:00"))
assert _pa.tzinfo is not None, "publish-at needs a UTC offset, e.g. 2026-12-17T18:30:00-05:00"
assert (_pa - datetime.now(timezone.utc)).total_seconds() > 1800, "publish-at must be at least 30 min in the future"
assert os.path.exists(a.file) or a.dry_run, "file not found"
assert len(a.description_file) and len(desc.encode()) < 5000, "description over 5000 bytes"
if a.dry_run: print(json.dumps(body, indent=1)); sys.exit(0)
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
SC = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]
tok = root / "tokens" / f"{a.channel}.json"; tok.parent.mkdir(exist_ok=True); creds = None
if tok.exists(): creds = Credentials.from_authorized_user_file(str(tok), SC)
if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token: creds.refresh(Request())
    else: creds = InstalledAppFlow.from_client_secrets_file(str(root / "tokens" / "client_secret.json"), SC).run_local_server(port=0)
    tok.write_text(creds.to_json())
yt = build("youtube", "v3", credentials=creds)
ch = yt.channels().list(part="id,snippet", mine=True).execute()["items"][0]; print("uploading to channel:", ch["id"], ch["snippet"]["title"])
memo = root / "tokens" / f"{a.channel}.channel"
exp = {"ashen": "UCOHZFVF2mzJrue9RUa42kqg"}.get(a.channel) or (memo.read_text().strip() if memo.exists() else None)
if not memo.exists() and not exp: memo.write_text(ch["id"]); print("first run: remembered channel id", ch["id"], "for", a.channel, "(check it is the right channel!)")
if exp and ch["id"] != exp: sys.exit(f"WRONG CHANNEL {ch['id']} (expected {exp}); delete tokens/{a.channel}.json and sign in with the right channel")
req = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(a.file, chunksize=-1, resumable=True, mimetype="video/mp4"))
resp = None; tries = 0
from googleapiclient.errors import HttpError
while resp is None:
    try:
        st, resp = req.next_chunk()
        if st: print(f"uploaded {int(st.progress()*100)}%")
    except HttpError as e:
        if e.resp.status in (500, 502, 503, 504) and tries < 5: tries += 1; time.sleep(2 ** tries); continue
        sys.exit(f"UPLOAD FAILED {e.resp.status}: {e}. If quotaExceeded: wait for the daily reset (midnight Pacific). Do NOT retry blindly: check Studio Content first so you never upload twice.")
if resp["status"]["privacyStatus"] != "private" or not resp["status"].get("publishAt"):
    print("WARNING: not private+scheduled as intended. Open Studio and fix it by hand; stop uploading until resolved.")
print(json.dumps({"video_id": resp["id"], "privacy": resp["status"]["privacyStatus"], "publishAt": resp["status"].get("publishAt")}))
