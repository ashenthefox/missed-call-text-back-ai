"""project_config.py <project.json> - validate a short BEFORE spending render time (rules adapted from the ChatGPT repo's project schema).
Checks: id format, factual shorts list sources, asset licence is CC0/CC-BY, exactly 7 script lines, 65-95 words, gaps 0-2 s,
numbers are spelled as words (no digits in narration), cue lines exist. Exit code 1 + message on the first failure."""
import json, re, sys, os
def need(ok, msg):
    if not ok: raise SystemExit("PROJECT INVALID: " + msg)
def load(path):
    p = json.load(open(path)); base = os.path.dirname(os.path.abspath(path))
    need(re.fullmatch(r"[a-z0-9_-]+", p.get("id", "")), "id must be lowercase letters/digits/_/-")
    need(isinstance(p.get("fiction"), bool), "fiction must be true or false")
    need(p["fiction"] or p.get("sources"), "a factual short needs a sources list (2+ independent sources per number)")
    need(not p["fiction"] or "(fiction)" in p.get("title", "").lower(), "fiction titles must contain (fiction)")
    need(p.get("asset_license") in ("CC0", "CC-BY"), "asset_license must be CC0 or CC-BY")
    sp = p["script"] if os.path.isabs(p["script"]) else os.path.join(base, p["script"]); lines = json.load(open(sp)); p["_lines"] = lines
    need(len(lines) == 7, "script needs exactly 7 lines (hook, context, key number, detail, proof, twist setup, punchline)")
    ids = [l["id"] for l in lines]; need(len(set(ids)) == 7, "line ids must be unique")
    need(all(isinstance(l["text"], str) and l["text"].strip() and 0 <= l["gap"] <= 2 for l in lines), "each line needs text and 0<=gap<=2")
    words = sum(len(l["text"].split()) for l in lines); need(65 <= words <= 95, f"script is {words} words; must be 65-95")
    need(not any(re.search(r"\d", l["text"]) for l in lines), "spell numbers as words in narration (no digits)")
    for c in p.get("cues", []): need(c["line"] in ids, f"cue refers to unknown line {c['line']}")
    return p
if __name__ == "__main__":
    p = load(sys.argv[1]); print("PROJECT OK", p["id"], sum(len(l["text"].split()) for l in p["_lines"]), "words,", len(p.get("sources", [])), "sources")
