#!/usr/bin/env python3
"""test_kit.py - attacks kit.py on a throwaway copy. Every line must say ok. Needs ffmpeg. Touches nothing in the real kit.
The first nine attacks were found by ChatGPT on 24 December 2026, when a file saying "NO, do not post" still counted as a yes."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
KIT = Path(__file__).resolve().parent.parent; T = Path(tempfile.mkdtemp(prefix="kit test ")); K = T / "Channel Kit"; fails = 0
def ok(name, good, extra=""):
    global fails; fails += not good; print(("ok    " if good else "FAIL  ") + name + (f"   {extra}" if not good else ""))
def run(*a): r = subprocess.run([sys.executable, str(K / "2 Tools/kit.py"), *a], capture_output=True, text=True, encoding="utf-8", errors="replace"); return r.returncode, r.stdout + r.stderr
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
try:
    for n in ("1 Rules", "2 Tools", "4 State"): shutil.copytree(KIT / n, K / n, ignore=shutil.ignore_patterns("__pycache__", "MANIFEST.json"))
    for n in ("AI START HERE.md", "START HERE.txt"): shutil.copy2(KIT / n, K / n)
    (K / "LOG.md").write_text("# Log\n---\n", encoding="utf-8"); (K / "5 Jobs").mkdir(); (K / "3 Engines").mkdir(); shutil.copy2(KIT / "3 Engines/READ ME.md", K / "3 Engines/READ ME.md")
    c, o = run("check"); ok("a kit without engines never says KIT OK", c == 2 and "KIT OK" not in o, o[-200:])
    src = (KIT / "2 Tools/kit.py").read_text(encoding="utf-8")
    for e in re.findall(r'"([^"]+)"', src[src.index("ENGINE = ["):src.index("]", src.index("ENGINE = ["))]): (K / e).parent.mkdir(parents=True, exist_ok=True); (K / e).write_text("# Synthetic structural fixture only; not a real engine\n" + "# test fixture\n" * 12, encoding="utf-8")
    c, o = run("check"); ok("unsaved kit says so", c == 3 and "KIT OK" not in o, o[-200:])
    c, o = run("save", "first save of test"); ok("save works", c == 0, o); c, o = run("check"); ok("saved structural fixture says KIT INVENTORY OK (not runtime readiness)", c == 0 and "KIT INVENTORY OK" in o, o)
    (K / "1 Rules/09 Never do this.md").open("a").write("x"); c, o = run("check"); ok("a changed rule is noticed", c == 3 and "KIT OK" not in o, o); run("save", "rule changed in test")
    w = K / "4 State/word_sheets.md"; keep = w.read_bytes(); w.unlink(); c, o = run("check"); ok("a lost file is a problem", c == 1, o)
    m0 = (K / "2 Tools/MANIFEST.json").read_bytes(); c, o = run("save", "try to save with loss"); ok("save refuses when a file is lost", c != 0 and (K / "2 Tools/MANIFEST.json").read_bytes() == m0, o)
    c, o = run("save", "--gone", "owner removed the sheet"); ok("save --gone works and is logged", c == 0 and "gone on purpose" in (K / "LOG.md").read_text(encoding="utf-8"), o); w.write_bytes(keep); run("save", "sheet is back again")
    log, man, nz = (K / "LOG.md").read_bytes(), (K / "2 Tools/MANIFEST.json").read_bytes(), len(list((K / "Backups").glob("*.zip")))
    shutil.move(K / "Backups", K / "B2"); (K / "Backups").write_text("not a folder"); (K / "4 State/new.md").write_text("n"); c, o = run("save", "backup cannot be written")
    ok("a failed backup changes nothing", c != 0 and (K / "LOG.md").read_bytes() == log and (K / "2 Tools/MANIFEST.json").read_bytes() == man, o); (K / "Backups").unlink(); shutil.move(K / "B2", K / "Backups"); (K / "4 State/new.md").unlink()
    (K / "4 State/k.txt").write_text("ghp_" + "a" * 36); c, o = run("save", "with a key inside"); ok("a key blocks saving", c != 0, o); (K / "4 State/k.txt").unlink()
    z = max((K / "Backups").glob("*.zip"), key=lambda p: p.stat().st_mtime); U = T / "u"; zipfile.ZipFile(z).extractall(U); r = subprocess.run([sys.executable, str(U / "Channel Kit/2 Tools/kit.py"), "check"], capture_output=True, text=True, encoding="utf-8", errors="replace"); ok("unzipped backup reports inventory and requests new backup", r.returncode == 3 and "NO BACKUP" in r.stdout, r.stdout)
    # ---- jobs
    run("new", "shoebilly", "attack"); J = next((K / "5 Jobs").glob("*attack")); W = lambda n, t: (J / n).write_text(t, encoding="utf-8")
    def line(step): return next((x for x in run("job", "attack")[1].splitlines() if x.strip().startswith("[") and x[5:].strip().startswith(step)), "")
    def done(step): return line(step).strip().startswith(("[x]", "[!]"))
    W("1 facts.md", "| c | https://a.example.invalid/x | https://b.example.invalid/y | d |\n"); ok("invented links are not facts", not done("facts"), line("facts"))
    W("1 facts.md", "| c | https://www.cpsc.gov/x | https://blog.cpsc.gov/y | d |\n"); ok("two pages of one site are one source", not done("facts"), line("facts"))
    W("1 facts.md", "| c | https://www.cpsc.gov/x | https://www.interpower.com/y | 2026-12-24 |\n"); ok("two distinct domains with a dated note pass syntax only", done("facts"), line("facts"))
    for bad, why in (("Why is it so?\nWell, look.\nIt fits.", "Well"), ("Why is it so?\nThis is the secret.\nIt fits.", "secret"), ("Why is it so?\nDid you know that?\nIt fits.", "second question"), ("This very first sentence is much too long for a hook.\nIt fits.", "long hook"), ("Why?\nIt fits.\nAnd that is why plugs are wide.", "that is why")):
        W("2 script.txt", bad); ok(f"script fault found: {why}", not done("script"), line("script"))
    W("2 script.txt", "Why does this plug have a big tooth?\nIt bumps the wall.\nHe flips. Both teeth fit.\nHe is a guard for his lamp.\nA dark lamp can hide a live part.\nA wiring mix-up could leave its socket live.\nWith correct wiring, the switch cuts the live path.\nBig tooth, big job."); ok("a good script passes", done("script"), line("script"))
    for n in ("voice.wav", "stills.jpg", "final.mp4"): W(n, "this is only text")
    ok("text files are not media", not any(done(x) for x in ("voice", "still sheet", "video")), run("job", "attack")[1])
    ff("-f", "lavfi", "-i", "sine=d=4", J / "voice.wav"); ff("-f", "lavfi", "-i", "color=red:s=1080x1330", "-frames:v", 1, J / "stills.jpg"); ff("-f", "lavfi", "-i", "color=red:s=540x960:r=60:d=20", "-f", "lavfi", "-i", "sine=d=20", "-shortest", "-pix_fmt", "yuv420p", "-preset", "ultrafast", "-threads", "1", J / "final.mp4")
    ok("real media structure passes only, no publish verdict", all(done(x) for x in ("voice", "still sheet", "video")), run("job", "attack")[1])
    W("REVIEW stills.md", "APPROVED\nlooks good"); ok("an approval without the code does not count", not done("stills approved"), line("stills approved"))
    code = re.search(r"APPROVED ([0-9a-f]{10})", line("stills approved")).group(1); W("REVIEW stills.md", f"faults...\nAPPROVED {code}\n"); ok("an approval with the code counts", done("stills approved"), line("stills approved"))
    W("2 script.txt", "Why does this plug have a wide tooth?\nIt bumps the wall.\nHe flips. Both teeth fit.\nHe is a guard for his lamp.\nA dark lamp can hide a live part.\nA wiring mix-up could leave its socket live.\nWith correct wiring, the switch cuts the live path.\nBig tooth, big job."); ok("a changed script cancels the approval", not done("stills approved"), line("stills approved"))
    W("judge.json", json.dumps([{"gates": {"only_mine": "PASS"}}])); ok("invented gates do not count", not done("measured"), line("measured"))
    sys.path.insert(0, str(K / "2 Tools")); need = eval(re.search(r"NEED = (\[.*?\])", src).group(1)); h = hashlib.sha256((J / "final.mp4").read_bytes()).hexdigest()
    W("judge.json", json.dumps([{"video_sha256": "0" * 64, "gates": {k: "PASS" for k in need}}])); ok("numbers from another film do not count", not done("measured"), line("measured"))
    W("judge.json", json.dumps([{"video_sha256": h, "gates": dict({k: "PASS" for k in need}, G3="FAIL")}])); ok("a FAIL stays open", not done("measured"), line("measured"))
    n = (J / "NOTES.md").read_text(encoding="utf-8"); W("NOTES.md", n + "\nOWNER ACCEPTS G3: no, do not publish\n"); ok("a refusal is not an acceptance", not done("measured"), line("measured"))
    W("NOTES.md", n + "\nOWNER ACCEPTS G3: ok one long hook is fine here\n"); ok("owner note cannot waive missing numeric evidence", not done("measured"), line("measured"))
    W("red team.md", "\n".join(f"{i}. same reason to swipe at 1.0 s every time" for i in range(1, 12))); ok("one reason ten times is one reason", not done("red team"), line("red team"))
    vc = re.search(r"code of this video \(([0-9a-f]{10})\)", line("owner's yes")).group(1)
    W("OWNER YES.txt", f"NO, do not post {vc}"); ok("a no is not a yes", not done("owner's yes"), line("owner's yes")); W("OWNER YES.txt", "yes post it on ShoeBilly 24 Dec"); ok("a yes without the video's code does not count", not done("owner's yes"), line("owner's yes"))
    W("OWNER YES.txt", f"OWNER_WORDS: yes post it\nOWNER_MESSAGE_REF: synthetic-fixture-only\n{vc}"); ok("structured owner note matches video syntactically (not authorization)", done("owner's yes"), line("owner's yes"))
    W("posted.json", '{"id" broken'); ok("a broken posted note does not count", not done("posted"), line("posted")); W("posted.json", json.dumps({"id": "abcdefghijk", "channel": "ShoeBilly", "when": "now", "video": "other"})); ok("posted note of another film does not count", not done("posted"), line("posted"))
    W("result 3 days.md", "it went really well and everybody liked it very much, I am sure about it"); ok("a result needs numbers", not done("result 3"), line("result 3")); ok("an unfinished job ends with an error code", run("job", "attack")[0] == 3)
finally: shutil.rmtree(T, ignore_errors=True)
print("ALL ATTACKS STOPPED" if not fails else f"{fails} ATTACK(S) GOT THROUGH"); sys.exit(1 if fails else 0)
