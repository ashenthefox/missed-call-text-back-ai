#!/usr/bin/env python3
"""auto.py - the ONE command. Run it again after every AI ACTION until it prints AUTO DONE.
usage: python scripts/auto.py [--versions N] [--watermark NAME] [--result "HOOK" VIEWED% WATCHED%] [--no-eyes] [--song NAME] [--seconds 24] [--chorus SEC] [--fresh] [--owner-accepts-below-floor]
ingest -> songs -> LOOK at all footage -> plan (1000 variants) -> LOOK at every shot -> render -> qa -> RE-WATCH -> floors report (out/DELIVERY.md)
exit 0 done | 3 AI ACTION needed (see work/RESULT.md) | other = failure"""
import os, subprocess, sys
import floors, review
from common import *

a = sys.argv[1:]
if "--watermark" in a:   # the name the OWNER gave for the ending; stays in config/user.json until changed ("" = none)
    i = a.index("--watermark"); up = os.path.join(CONFIG_DIR, "user.json"); u = jload(up, {}); nm = a[i + 1] if i + 1 < len(a) else ""; u["watermark"] = nm; jdump(u, up); a = a[:i] + a[i + 2:]; print("ending watermark:", nm or "none")
if "--result" in a:   # --result "HOOK TEXT" viewed% average_viewed%  (numbers from YouTube Studio, given by the owner)
    import ideas
    i = a.index("--result"); up = os.path.join(CONFIG_DIR, "user.json"); u = jload(up, {}); hk, vw, wt = a[i + 1], float(a[i + 2].strip("%")), float(a[i + 3].strip("%"))
    if not (0 < vw <= 100 and 0 < wt <= 400): sys.exit("the two numbers are percentages: viewed (0-100) and average percentage viewed (can be over 100 when people loop it)")
    u.setdefault("results", []).append(dict(hook=hk, plot=ideas.plot_of(hk), viewed=vw, watched=wt)); jdump(u, up); print("saved. %d results so far; weights now:" % len(u["results"]), ideas.learned(u) or "none yet (needs 2)"); sys.exit(0)
if "--versions" in a:   # N different videos from the same footage: other moments first, next song, other story -> out/version_1, out/version_2 ...
    i = a.index("--versions"); n = max(1, int(a[i + 1])); rest = a[:i] + a[i + 2:]
    media = str([(p, os.path.getsize(p)) for p in list_media(INPUT, VIDEO_EXT) + list_media(SONGS, AUDIO_EXT)]) + str([x for x in rest if x != "--fresh"]) + open(os.path.join(CONFIG_DIR, "user.json")).read()
    for k in range(1, n + 1):
        d = os.path.join(OUT, "version_%d" % k); mark = os.path.join(d, "made_from.json")
        if jload(mark, {}).get("sig") == media and os.path.exists(os.path.join(d, "edit.mp4")): continue
        r = subprocess.run([sys.executable, os.path.abspath(__file__)] + (rest if k == 1 else [x for x in rest if x != "--fresh"]), cwd=ROOT, env=dict(os.environ, SMP_VERSION=str(k)))
        if r.returncode: print("video %d of %d is not finished: do the step in work/RESULT.md, then run the same command again" % (k, n)); sys.exit(r.returncode)
        import shutil
        os.makedirs(d, exist_ok=True)
        for f in ("edit.mp4", "edit_1440.mp4", "UPLOAD.txt", "DELIVERY.md", "TITLE_CANDIDATES.txt"): shutil.copy2(os.path.join(OUT, f), d)
        jdump(sorted({s["moment"] for s in jload(os.path.join(WORK, "plan.json"))["shots"]}), os.path.join(WORK, "used_%d.json" % k)); jdump(dict(sig=media), mark)
    print("ALL %d VIDEOS DONE: out/version_1 ... out/version_%d, each with its own UPLOAD.txt" % (n, n)); sys.exit(0)
cfg = load_config()
if "--fresh" in a:
    for f in ("done.json", "override.json", "review.json", "shots.json", "final.json", "box_fixes.json"):
        p = os.path.join(WORK, f)
        if os.path.exists(p):
            os.remove(p)
if "--owner-accepts-below-floor" in a:
    jdump(dict(jload(os.path.join(WORK, "override.json")) or {}, owner_accepts_below_floor=True), os.path.join(WORK, "override.json"))

o_ = dict(jload(os.path.join(WORK, "override.json")) or {}, no_eyes="--no-eyes" in a); jdump(o_, os.path.join(WORK, "override.json"))   # only while the flag is given

def step(*s):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", s[0])] + list(s[1:]), cwd=ROOT)
    if r.returncode != 0:
        print("AUTO STOPPED at", " ".join(s)); sys.exit(r.returncode)

vids, songs = list_media(INPUT, VIDEO_EXT), list_media(SONGS, AUDIO_EXT)
if not vids or not songs:
    write_result("auto", False, ["input/ has %d videos, songs/ has %d songs" % (len(vids), len(songs))], "put footage in input/ and songs in songs/, then: python scripts/auto.py"); sys.exit(1)
ok, lines, _ = floors.check([("songs", len(songs))])
if not ok:
    write_result("auto", False, lines, "add more songs to songs/ (only if the owner explicitly accepts: --owner-accepts-below-floor)"); sys.exit(1)


sig = str([(p, os.path.getsize(p)) for p in vids])
done = jload(os.path.join(WORK, "done.json"), {})
if done.get("ingest") != sig:
    step("ingest.py"); done["ingest"] = sig; jdump(done, os.path.join(WORK, "done.json"))
songargs = [x for i, x in enumerate(a) if x in ("--song", "--seconds", "--window", "--chorus") or (i and a[i - 1] in ("--song", "--seconds", "--window", "--chorus"))]
ssig = str([(p, os.path.getsize(p)) for p in songs]) + str(songargs) + (str(version()) if version() > 1 else "")
if done.get("songs") != ssig:
    step("songs.py", *songargs); done["songs"] = ssig; jdump(done, os.path.join(WORK, "done.json"))
choice = jload(os.path.join(WORK, "song_choice.json"))
if not choice["window"].get("section"):
    write_result("auto", False, ["chosen song has no detected pre-chorus -> chorus window"], "add songs with a clear chorus, or: python scripts/auto.py --chorus SECONDS"); sys.exit(1)

def self_check(cfg, rounds=4):
    """tests the real cut-out of every planned shot; footage where it breaks is blocked and the edit is planned again, without asking anybody"""
    import spot
    from concurrent.futures import ThreadPoolExecutor
    asp = 1.0 if cfg["aspect"] == "square" else 9 / 16.0; p = os.path.join(WORK, "bad_spans.json"); known = jload(os.path.join(WORK, "shot_fit.json"), {}); mo = jload(os.path.join(WORK, "moments.json")); box = {m["id"]: H(str(m.get("box"))) for k in ("hero", "action") for m in mo[k]}
    for r in range(rounds):
        S = [s for s in jload(os.path.join(WORK, "plan.json"))["shots"] if s.get("box")]; key = lambda s: H(str([s["path"], s["ss"], s["t1"] - s["t0"], s["speed"], s["focus"], s["box"]])); todo = [s for s in S if key(s) not in known]
        with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex:
            for s, v in zip(todo, ex.map(lambda s: spot.shot_fit(s, asp), todo)): known[key(s)] = round(v, 3)
        jdump(known, os.path.join(WORK, "shot_fit.json")); bad = [s for s in S if known[key(s)] < 0.55]; log("self-check %d: %d cut-outs tested, %d broken%s" % (r + 1, len(S), len(bad), ": " + ", ".join("%s at %.1f s" % (s["moment"], s["t0"]) for s in bad[:5]) if bad else ""))
        if not bad or r == rounds - 1: return
        old = jload(p, []); jdump(old + [dict(src=s["src"], a=round(s["ss"], 3), b=round(s["ss"] + (s["t1"] - s["t0"]) * s["speed"], 3), box=box.get(s["moment"], "")) for s in bad], p); keep = open(os.path.join(WORK, "plan.json")).read()
        if subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "plan.py"), "--auto"], cwd=ROOT).returncode:   # not enough other footage: keep what we had
            open(os.path.join(WORK, "plan.json"), "w").write(keep); jdump(old, p); return

if not review.check_full(cfg):
    sys.exit(3)
for _ in range(6):
    step("plan.py", "--auto"); self_check(cfg)
    if review.no_eyes():
        r = 0; break
    review.build_shots(cfg)
    r = review.check_shots(cfg)
    if r != 4:
        break
    if not review.check_full(cfg):   # boxes changed: rebuild the moments
        sys.exit(3)
if r != 0:
    sys.exit(3)
outp = os.path.join(OUT, "edit.mp4")
def big_copy(src):
    """the same video at 1440 px for uploading"""
    dst = os.path.join(OUT, "edit_1440.mp4"); v = "scale=1440:-2:flags=lanczos"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", v, "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst])
    if r.returncode: import shutil; shutil.copy2(src, dst)
psig = sha256(os.path.join(WORK, "plan.json"))
if done.get("render") != psig or not os.path.exists(outp):
    step("render.py", "--preview"); step("render.py", "--name", "edit"); big_copy(outp); done["render"] = psig; jdump(done, os.path.join(WORK, "done.json"))
step("qa.py", "out/edit.mp4")
if not review.no_eyes() and not review.check_final(cfg):
    sys.exit(3)

plan = jload(os.path.join(WORK, "plan.json"))
body = ["# DELIVERY REPORT", "", "STILL TRASH = only the minimum was reached. Report these lines to the owner as they are.", ""]
qa = jload(os.path.join(WORK, "qa.json"))
qlines = [c["detail"] for c in qa if c["check"].startswith("floor:")]
close = [("strip_fps", max(floors.F["strip_fps"][0], float(cfg.get("strip_fps", 0)))), ("final_fps", (jload(os.path.join(review.RDIR, "final_index.json")) or {"_fps": 0})["_fps"])] if not review.no_eyes() else []
body += ["- " + l for l in floors.check([("songs", len(songs))] + close)[1] + jload(os.path.join(WORK, "floors_review.json"), []) + plan.get("floor_lines", [])]
if review.no_eyes(): body += ["- NOT LOOKED AT: no AI or human checked the shots or the finished video. Watch it before posting."]
body += ["- " + l for l in qlines]
open(os.path.join(OUT, "DELIVERY.md"), "w").write("\n".join(body) + "\n")
print("AUTO DONE: out/edit.mp4 + out/UPLOAD.txt + out/DELIVERY.md")
