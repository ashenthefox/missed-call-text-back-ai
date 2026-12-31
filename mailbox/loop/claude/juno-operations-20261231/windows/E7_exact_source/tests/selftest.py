#!/usr/bin/env python3
"""selftest.py - runs the WHOLE pipeline on synthetic footage + a synthetic song inside a temp copy of the engine
(your input/ songs/ out/ are untouched). PASS means ingest->moments->songs->plan->render->qa all work on this machine.
usage: python tests/selftest.py [--keep]"""
import json, os, shutil, subprocess, sys, tempfile, wave
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.abspath(os.path.join(HERE, ".."))

def char_box(t):
    cx, cy = 0.5 + 0.18 * np.sin(t * 0.7), 0.52 + 0.08 * np.sin(t * 1.1)
    return cx - 0.075, cy - 0.22, cx + 0.075, cy + 0.22

def synth_footage(path, secs=320, w=1280, h=720, fps=30):  # 30 fps source on purpose: slow-mo + low fps must still come out smooth
    rng = np.random.default_rng(3)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (w, h), "-r", str(fps), "-i", "-",
           "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=44100", "-t", str(secs), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    sq = [[rng.uniform(0, w), rng.uniform(0, h), rng.uniform(-1, 1), rng.uniform(-1, 1), tuple(int(x) for x in rng.integers(90, 200, 3))] for _ in range(22)]
    tex = cv2.resize(rng.integers(0, 150, (18, 32), np.uint8), (w, h), interpolation=cv2.INTER_NEAREST); tex = cv2.merge([tex, tex, tex])   # blocky terrain
    for n in range(secs * fps):
        t = n / fps; hue = (t * 6) % 180
        base = np.full((h, w, 3), 0, np.uint8); base[:] = cv2.cvtColor(np.uint8([[[hue, 70, 70]]]), cv2.COLOR_HSV2BGR)[0, 0]
        k3 = int(t // 3)   # new scenery every 3 s, like real footage
        base = cv2.add(base, np.roll(np.roll(tex, (k3 * 7 % 32) * 40, axis=1), (k3 * 5 % 18) * 40, axis=0))
        act = (t % 12) >= 6; sp = 14 if act else 1.2
        for s in sq:
            s[0] = (s[0] + s[2] * sp * 3) % w; s[1] = (s[1] + s[3] * sp * 3) % h
            cv2.rectangle(base, (int(s[0]), int(s[1])), (int(s[0]) + 92, int(s[1]) + 92), s[4], -1)
        if act:
            cv2.circle(base, (w // 2, h // 2), int(40 + 30 * np.sin(t * 20)), (255, 255, 255), -1)
        x0, y0, x1, y1 = [int(v * k) for v, k in zip(char_box(t), (w, h, w, h))]; cw, ch = x1 - x0, y1 - y0   # a blocky player
        for a, b, c, d, col in ((.25, 0, .75, .26, (90, 170, 230)), (.2, .26, .8, .64, (200, 120, 20)), (0, .27, .2, .62, (60, 60, 200)), (.8, .27, 1, .62, (60, 60, 200)), (.24, .64, .49, 1, (120, 40, 60)), (.51, .64, .76, 1, (120, 40, 60))):
            cv2.rectangle(base, (x0 + int(a * cw), y0 + int(b * ch)), (x0 + int(c * cw), y0 + int(d * ch)), col, -1)
        cv2.putText(base, "TestPlayer", (int((x0 + x1) / 2) - 100, y0 - 30), cv2.FONT_HERSHEY_SIMPLEX, 1.25, (255, 255, 255), 3)   # name tag: the auto-draft must find him by it
        cv2.putText(base, "TEST", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 4)
        p.stdin.write(base.tobytes())
    p.stdin.close(); p.wait()

def synth_song(path, secs=60, bpm=120, sr=44100):
    spb = 60 / bpm; n = int(secs * sr); t = np.arange(n) / sr; rng = np.random.default_rng(1); y = np.zeros(n, np.float32); drop = 28.0
    for k in range(int(secs / spb)):
        t0 = k * spb; i0 = int(t0 * sr); L = int(0.18 * sr); tt = np.arange(L) / sr
        amp = 0.35 if t0 < drop else 0.9
        kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14) * amp
        y[i0:i0 + L] += kick[:max(0, min(L, n - i0))]
        if t0 >= drop:
            hh = rng.standard_normal(int(0.04 * sr)).astype(np.float32) * 0.15
            for off in (0.0, spb / 2):
                j = int((t0 + off) * sr); y[j:j + len(hh)] += hh[:max(0, min(len(hh), n - j))]
    rise = (t > drop - 8) & (t < drop - 0.25); y[rise] += (rng.standard_normal(rise.sum()) * 0.12 * ((t[rise] - (drop - 8)) / 7.75)).astype(np.float32)
    y[(t >= drop - 0.25) & (t < drop)] *= 0.0
    bass = (t >= drop) * np.sin(2 * np.pi * 55 * t) * 0.35; y += bass.astype(np.float32)
    mel = np.sin(2 * np.pi * (440 + 110 * ((t // spb) % 4)) * t) * 0.10 * (t > 6); y += mel.astype(np.float32)
    y = np.tanh(y * 1.3)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())

def run(cmd, cwd, expect):
    print("\n$", " ".join(cmd), "(expect exit %d)" % expect, flush=True)
    r = subprocess.run(cmd, cwd=cwd)
    assert r.returncode == expect, "%s exited %d, expected %d" % (" ".join(cmd), r.returncode, expect)

def main():
    tmp = tempfile.mkdtemp(prefix="smp_selftest_"); dst = os.path.join(tmp, "engine")
    shutil.copytree(ENG, dst, ignore=shutil.ignore_patterns("work", "out", "input", "songs", "__pycache__", "selftest_*"))
    for d in ("input", "songs", "work", "out"):
        os.makedirs(os.path.join(dst, d), exist_ok=True)
    with open(os.path.join(dst, "config", "user.json"), "w") as f:
        f.write('{"target_seconds": 18, "min_seconds": 12}')
    print("synthesising 320 s of 720p footage + 3 songs in", tmp)
    synth_footage(os.path.join(dst, "input", "fake_unstable_session.mp4"))
    for i, bpm in enumerate((120, 112, 126)):
        synth_song(os.path.join(dst, "songs", "fake_song_%d.wav" % i), bpm=bpm)
    sys.path.insert(0, os.path.join(dst, "scripts"))
    import floors, review
    from common import load_config, jdump
    W = lambda n: os.path.join(dst, "work", n)
    py = sys.executable; auto = [py, "scripts/auto.py"]; cfg = load_config()
    codes = []
    def cap():
        codes.append(review.new_code()); return codes[-1]
    notes = lambda n: "synthetic test sheet %s: moving coloured squares on a flat background, calm half then busy half, nothing else to report here at all today" % n
    # NEGATIVE: the floors must bite
    assert not floors.judge("footage_minutes", 1.2)[0] and not floors.judge("review_fps", 0.1)[0] and not floors.judge("songs", 1)[0]
    assert "STILL TRASH" in floors.judge("footage_minutes", 5)[1]
    run([py, "scripts/ingest.py"], dst, 0)
    import spot
    drafts = spot.draft(cfg); hit = [d for d in drafts if d["role"] != "intro" and not d.get("scene") and d["box"]]
    def off(d):
        k = d["box"][len(d["box"]) // 2]; b = char_box(k[0]); return abs((k[1] + k[3]) / 2 - (b[0] + b[2]) / 2) + abs((k[2] + k[4]) / 2 - (b[1] + b[3]) / 2)
    good = [d for d in hit if off(d) < 0.12]; print("auto-draft: %d ranges, %d characters, %d with the box on the player" % (len(drafts), len(hit), len(good)))
    assert len(good) >= 10 and len(good) >= 0.7 * len(hit), "spot.py does not find the player by his name tag"
    idx = review.build_full(cfg, cap); names = [k for k in idx if not k.startswith("_")]
    keeps = {n: [] for n in names}
    for p in range(26):
        for off, role in ((0.3, "intro" if p % 3 == 0 else "third"), (3.2, "third"), (6.2, "fight"), (9.1, "fight")):
            t0 = 12 * p + off; t1 = t0 + 2.8
            n = next(n for n in names if idx[n]["t0"] <= t0 < idx[n]["t1"])
            keeps[n].append(dict(t0=t0, t1=t1, role=role, rating=3, what="synthetic blocky player walking", who="TEST",
                                 **({"scene": True, "box": [[t0, .1, 0, .9, 1]]} if role == "intro" else {"box": [[round(t0 + 0.4 * q, 3)] + [round(float(v), 4) for v in char_box(t0 + 0.4 * q)] for q in range(8)]})))
    judge = {n: {d["id"]: 0 for d in drafts if d["src"] == idx[n]["file"]} for n in names}
    bad = {n: dict(code="XXXXXX", notes=notes(n), keep=keeps[n], draft=judge[n]) for n in names}
    jdump(bad, W("review.json")); run(auto, dst, 3)                       # NEGATIVE: not looked at -> stopped
    jdump({n: dict(bad[n], code=codes[i]) for i, n in enumerate(names)}, W("review.json"))
    run(auto, dst, 3)                                                      # footage accepted, stops for the close-up check
    plan = json.load(open(W("plan.json")))
    codes.clear(); review.build_shots(cfg, cap)
    jdump({review.shot_key(s): dict(code=codes[i], ok=True, subject="synthetic squares centred") for i, s in enumerate(plan["shots"])}, W("shots.json"))
    run(auto, dst, 3)                                                      # renders + qa, stops for the re-watch
    os.remove(os.path.join(review.RDIR, "final_index.json")); codes.clear()
    final = review.build_final(cfg, cap); fn = [k for k in final if not k.startswith("_")]
    jdump({n: dict(code=codes[i], notes=notes(n), problems=[]) for i, n in enumerate(fn)}, W("final.json"))
    run(auto, dst, 0)
    for f in ("review.json", "shots.json", "final.json", "plan.json", "moments.json"):   # an AI without eyes: same footage, one command, no stops
        if os.path.exists(W(f)): os.remove(W(f))
    os.remove(os.path.join(dst, "out", "edit.mp4")); run(auto + ["--no-eyes", "--versions", "1", "--watermark", "Self Test 1"], dst, 0); rep = open(os.path.join(dst, "out", "version_1", "DELIVERY.md")).read()
    assert os.path.exists(os.path.join(dst, "out", "version_1", "edit.mp4")) and "NOT LOOKED AT" in rep, "no-eyes mode must deliver a video and say nobody looked"
    q_ = {c["check"]: c["ok"] for c in json.load(open(W("qa.json")))}; assert q_.get("ending watermark visible"), "the ending watermark is missing"
    assert os.path.exists(os.path.join(dst, "out", "version_1", "edit_1440.mp4")), "1440 copy missing"
    run(auto + ["--result", "THE MONSTER", "80", "95"], dst, 0); run(auto + ["--result", "WHOLE UNSTABLE SMP AGAINST TEST", "40", "50"], dst, 0)
    import ideas; w_ = ideas.learned(json.load(open(os.path.join(dst, "config", "user.json")))); assert w_["monster"] > 1 > w_["whole_vs"], "results do not change the hook choice"
    print("\nSELFTEST PASS - floors bite, full pipeline works here. Report: %s" % os.path.join(dst, "out", "DELIVERY.md"))
    print(open(os.path.join(dst, "out", "DELIVERY.md")).read())
    if "--keep" in sys.argv:
        print("kept:", tmp)
    else:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    main()
