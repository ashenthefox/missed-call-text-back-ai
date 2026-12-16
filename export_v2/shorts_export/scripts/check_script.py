#!/usr/bin/env python3
"""RULES v7 validator for a short's script and manifest (stdlib only).

usage:
  check_script.py LINES_JSON MANIFEST_JSON [--published PATH] [--looks PATH]   -> PASS/FAIL list, exit 0/1
  check_script.py --schedule [--published PATH] [--looks PATH]                 -> expected group + allowed looks

LINES_JSON is the voice script (list of {"id","text","gap"}) or a plain .txt file.
MANIFEST_JSON fields: lane (object|people), test_group (A|B), look_id, hero (Poly Haven slug),
  answer_key (phrase that must appear in sentence 2), demo_shot {desc,start_s,seconds},
  facts [{claim, sources:[url,url,...]}], numbers_verified_twice (true)
"""
import os, sys, os, re, json
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = "ABBAABBAAB"
LANE = {"A": "object", "B": "people"}
BANNED_OPEN = ("did you know", "today", "welcome", "in this video", "hey guys", "so,")
CTA = ("follow", "subscribe", "like and", "comment below", "share this", "see you")


def words(s):
    return re.findall(r"[A-Za-z0-9'’-]+", s)


def load_lines(path):
    if path.endswith(".json"):
        d = json.load(open(path))
        return " ".join(x["text"] if isinstance(x, dict) else str(x) for x in d)
    return open(path).read()


ABBR = ("Mr.", "Mrs.", "Ms.", "Dr.", "St.", "vs.", "Jr.", "Sr.", "No.", "U.S.", "a.m.", "p.m.")


def sentences(text):
    t = text.strip()
    for i, a in enumerate(ABBR):
        t = t.replace(a, a.replace(".", f"\u2024"))          # protect abbreviation dots
    parts = re.split(r"(?<=[.!?])\s+", t)
    return [p.replace("\u2024", ".").strip() for p in parts if p.strip()]


def domain(u):
    """registrable domain: science.nasa.gov and www.nasa.gov both count as nasa.gov (one source)."""
    h = (urlparse(u).netloc.lower() if "//" in u else u.lower()).split(":")[0]
    parts = h.split(".")
    if len(parts) >= 3 and parts[-2] in ("co", "com", "org", "ac", "gov", "net") and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else h


def load_published(p):
    try:
        return json.load(open(p))
    except Exception:
        return []


def schedule(published):
    n = sum(1 for e in published if e.get("test_group"))
    exp = ORDER[n] if n < len(ORDER) else None
    return n, exp


def allowed_looks(published, looks):
    used = [e.get("look_id") for e in published if e.get("look_id")]
    last2 = used[-2:]
    hd = {l["id"]: l["hdri"] for l in looks}
    last_hdri = hd.get(used[-1]) if used else None
    ok = [l["id"] for l in looks if l["id"] not in last2 and l["hdri"] != last_hdri]
    return ok, last2


def main(argv):
    pub_path = os.path.join(os.path.dirname(HERE), "state", "published.json")
    looks_path = os.path.join(HERE, "looks.json")
    args = []
    i = 0
    while i < len(argv):
        if argv[i] == "--published":
            pub_path = argv[i + 1]; i += 2
        elif argv[i] == "--looks":
            looks_path = argv[i + 1]; i += 2
        else:
            args.append(argv[i]); i += 1
    published = load_published(pub_path)
    looks = json.load(open(looks_path))

    if args and args[0] == "--pick":
        n, exp = schedule(published)
        bank = json.load(open(os.path.join(os.path.dirname(HERE), "state", "idea_bank.json")))
        lane = LANE.get(exp, "object")
        el = [i for i in bank if i["status"] == "candidate" and i["lane"] == lane and i["model_ok"] and i["total"] >= 16 and "skip" not in i["risk"].lower()]
        el.sort(key=lambda i: (-i["total"], -i.get("famous_bonus", 0)))
        print(f"lane {lane}: {len(el)} eligible (risk text containing 'skip' is excluded)")
        for i in el[:5]:
            print(f"  {i['id']} total {i['total']} hero {i['hero']} risk: {i['risk']} | {i['hook']}")
        return 0

    if args and args[0] == "--schedule":
        n, exp = schedule(published)
        ok, last2 = allowed_looks(published, looks)
        print(f"test shorts so far: {n}/10")
        print(f"expected group today: {exp} ({LANE.get(exp)})" if exp else "test complete: read results, ask the user before changing the mix")
        print(f"last two looks: {last2}; allowed looks: {ok}")
        return 0

    if len(args) < 2:
        print(__doc__); return 2
    text = load_lines(args[0])
    m = json.load(open(args[1]))
    sents = sentences(text)
    fails, notes = [], []

    def check(cond, msg):
        (notes if cond else fails).append(("PASS " if cond else "FAIL ") + msg)

    wc = len(words(text))
    check(65 <= wc <= 80, f"script words {wc} (need 65-80)")
    check(5 <= len(sents) <= 10, f"sentences {len(sents)} (need 5-10)")
    est = wc / 2.92 + 0.9
    tim_p = os.path.join(os.path.dirname(os.path.abspath(args[0])), "timings.json")
    if os.path.isfile(tim_p):   # voice already synthesised: the measured length beats the words-per-second guess
        tl = json.load(open(tim_p)); est = max(t["end"] for t in tl) + 1.7
        check(26.0 <= est <= 48.0, f"measured video length {est:.1f} s (voice timings + 1.7 s tail; gate needs 26-48 s)")
    else:
        check(est >= 26.0, f"estimated video length {est:.1f} s (gate needs 26-48 s; about 74+ words)")
    check(not re.search(r"\d", text), "no digits in script (numbers as words)")
    hook_w = len(words(sents[0])) if sents else 99
    check(hook_w <= 7, f"hook has {hook_w} words (max 7): {sents[0] if sents else ''}")
    check(not any(re.match(r"\s*" + re.escape(b) + r"\b", sents[0].lower()) for b in BANNED_OPEN) if sents else False, "hook has no banned opener")
    key = (m.get("answer_key") or "").lower().strip()
    check(bool(key) and len(sents) > 1 and key in sents[1].lower(), f"answer_key '{key}' appears in sentence 2")
    check(not any(re.search(r"\b" + re.escape(c) + r"\b", sents[-1].lower()) for c in CTA) if sents else False, "last sentence is the twist, no call to action")

    check(m.get("lane") in ("object", "people"), "lane is object or people")
    n, exp = schedule(published)
    if exp:
        # V8 two-slot days: the two shorts of one day may come in either order (slot order alternates by day parity), so accept the
        # two groups the schedule gives for that day: base = tests logged before today, the day's groups = ORDER[base], ORDER[base+1].
        try:
            from zoneinfo import ZoneInfo; import datetime as _dt
            today = os.environ.get("CHECK_DATE") or _dt.datetime.now(ZoneInfo("America/New_York")).date().isoformat()
        except Exception:
            today = ""
        base = sum(1 for e in published if e.get("test_group") and str(e.get("date", "")) < today)
        day = [ORDER[i] for i in (base, base + 1) if i < len(ORDER)]
        done_today = [e.get("test_group") for e in published if e.get("test_group") and str(e.get("date", "")) >= today]
        left = list(day)
        for g in done_today:
            if g in left: left.remove(g)
        ok_group = m.get("test_group") in left and m.get("lane") == LANE.get(m.get("test_group"))
        check(ok_group, f"test_group {m.get('test_group')} is one of today's two scheduled groups {day} still open {left} (test short {n + 1}/10; V8 two-slot rule)")
    else:
        notes.append("NOTE test complete (10 shorts); report results, do not change the mix without the user")

    ok_looks, last2 = allowed_looks(published, looks)
    check(m.get("look_id") in ok_looks, f"look {m.get('look_id')} differs from last two {last2} and last hdri (allowed: {ok_looks})")

    hero = m.get("hero") or ""
    base = "/home/claude/work/assets/ph"
    have = os.path.isdir(os.path.join(base, hero)) or os.path.isdir(os.path.join(base, hero + "_1k"))
    check(bool(hero) and have, f"hero model '{hero}' is downloaded in assets/ph")

    d = m.get("demo_shot") or {}
    check(bool(d.get("desc")) and float(d.get("seconds", 0)) >= 2.0, f"demo shot defined and >= 2.0 s ({d.get('seconds')})")

    facts = m.get("facts") or []
    check(len(facts) >= 1, f"{len(facts)} facts listed")
    for f in facts:
        doms = {domain(u) for u in f.get("sources", [])}
        wiki = any("wikipedia.org" in x for x in doms)
        check(len(doms) >= 2 and len(doms - {x for x in doms if "wikipedia.org" in x}) >= 2,
              f"fact has 2+ distinct non-Wikipedia sources: {f.get('claim', '')[:60]}")
    check(m.get("numbers_verified_twice") is True, "numbers_verified_twice is true")

    # PLAYBOOK v9.2 (from 2026-12-11): topic gate and frame-0 declaration are mandatory
    try:
        from zoneinfo import ZoneInfo; import datetime as _d2
        _today = os.environ.get("CHECK_DATE") or _d2.datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    except Exception:
        _today = "9999"
    if _today >= "2026-12-11":
        tg = m.get("topic_gate") or {}
        keys = ["riddle_fame", "ubiquity", "visual_payoff", "debate", "demand_proof"]
        okg = all(isinstance(tg.get(k), int) and 0 <= tg[k] <= 3 for k in keys)
        check(okg and sum(tg[k] for k in keys) >= 10, f"topic_gate 5 scores 0-3 sum >= 10 (got {tg})")
        check(okg and tg["riddle_fame"] >= 2 and tg["visual_payoff"] >= 2, "topic_gate: riddle_fame >= 2 and visual_payoff >= 2")
        f0 = (m.get("frame0") or "").strip()
        check(len(f0) >= 12, "manifest frame0 describes the hero already moving at frame 0 (min 12 chars)")
        check(not re.search(r"title card|logo|black|establishing|static", f0.lower()), "frame0 is not a title card, logo, black or static establishing shot")

    for x in notes + fails:
        print(x)
    print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
