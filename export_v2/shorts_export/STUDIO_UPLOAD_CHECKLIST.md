# CHROME / STUDIO PLAYBOOK (PRIMARY upload + analytics route)
The owner built you a Chrome tool (he calls it **@chrome**) and gave it full browser access and permission, signed in to his Google account. Use it. Do not assume what it can do: on first use list its abilities (open tab, read page text, screenshot, click, type, upload a file through a file input or the OS file dialog, read network/console) and write them into out/chrome_capabilities.md. If you cannot see any Chrome tool, say so in one line and use the fallback at the bottom. Full permission does NOT lift the rules in 01 (upload-only, nothing deleted, no passwords typed, no setting changes without the owner's "go").

## A. Open and verify the channel (every session)
1. New tab -> https://studio.youtube.com . Screenshot. If a Google sign-in page appears, STOP and tell the owner (never type passwords).
2. Click the avatar (top right) -> check the channel name/handle. Ashen = @ashenthefox, ShoeBilly = @shoebilly_67. If wrong: avatar -> Switch account -> pick the right channel. Re-check the handle on screen. Every upload and every analytics read starts with this check.
3. Close the tabs you opened when finished.

## B. Slot-conflict check (before producing, and again before scheduling)
Content (left menu) -> use the filter bar: Visibility -> Scheduled (or sort by date). Read every scheduled title + date/time. Compare with tools/due.py. A slot that is already taken is taken; use the next one. Log unknown scheduled videos with tools/log_short.py.

## C. Upload + schedule one short (use the pack from `python tools/upload_pack.py ...`)
1. Create (top right camera-plus) -> Upload videos -> Select files. Provide the mp4 path from the pack (file input or the OS dialog: type the full path, Enter). Wait for the upload progress to finish before saving.
2. Details: the Title box is pre-filled with the file name: select all, replace with the pack title. Paste the pack description. Thumbnail: skip (Shorts). Playlists: none.
3. Audience: choose "No, it's not made for kids".
4. Show more: Paid promotion = unticked; Altered content = No; Tags = pack tags; Category = Entertainment; leave other defaults (comments on, license standard, Shorts remixing default).
5. Next through Video elements (add nothing). Checks: wait for the copyright and ad-suitability checks. If it shows ANY copyright claim or restriction: do not schedule; report it.
6. Visibility: select **Schedule** (not Public, not Unlisted, not Private-only). Set the date, then the time using the pack's local-time line; read the time-zone label in the dialog and confirm the displayed result equals the ET slot. Click Schedule (button says "Schedule").
7. VERIFY: Content -> the video is listed with visibility "Scheduled" and the right date/time (screenshot it). Copy the video id from the URL (youtube.com/shorts/<id> or /video/<id>/edit).
8. Log: `python tools/log_short.py ...` (command is at the bottom of the pack). Then delete your own `<slug>_frames` folder.
Never click Delete, Unpublish, Edit on any other video, Settings, Customization, Monetization, or comment actions.

## D. Analytics read (24 h and 72 h after a short goes public)
Content -> pick the Shorts tab -> open the short's Analytics (bar-chart icon). Read: Views, Stayed to watch %, Engaged views, Average % viewed, Subscribers; Reach tab: traffic source "Shorts feed" share. Use "Advanced mode" (top right of Analytics) for traffic source and date range. Data lags 24-48 h. Screenshot, then append numbers to state/stats_log.json (list of {date, channel, video_id, hours_since_publish, views, stayed_to_watch, engaged_views, avg_pct_viewed, shorts_feed_share}). Compare with the baselines in 04 and the decision rules in 06.

## E. Read-only audits (report; change nothing without the owner's "go")
Ashen: Settings -> Channel -> Advanced settings: "Audience: made for kids" must be No. Home tab order and banner (report only). Content: list every video's visibility.

## F. If the UI differs from this text
Studio changes its layout often. Read the screen (text + screenshot), find the equivalent control, continue. If you cannot find a required control after 3 tries, stop, write out/BLOCKED.md and report; do not guess-click.

## G. Fallbacks (only if no Chrome tool)
1. tools/upload_youtube.py (needs OAuth; unaudited API projects get locked-private uploads, see 03). 2. Deliver mp4 + pack to the owner.
