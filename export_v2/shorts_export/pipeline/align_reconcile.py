"""align_reconcile.py <vo_dir> - make words.json trustworthy.
Takes the raw Whisper words (raw_words.json, or words.json the first time), merges split tokens ("1" + ",000", "hand" + "-blown"),
assigns each word to its script line by time, then matches EVERY scripted word to measured speech (strict, from the ChatGPT repo's
reconcile_words.py). Output words.json holds the SCRIPT's own words ("nineteen", "oh", "one") with measured start/end,
so scene scripts can look up cues by plain script words. Fails loudly if a scripted word has no measured speech.
No timing is ever invented."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reconcile_words import reconcile
def run(d):
    lines = json.load(open(os.path.join(d, "lines.json"))); tim = json.load(open(os.path.join(d, "timings.json")))
    rawp = os.path.join(d, "raw_words.json")
    if not os.path.exists(rawp): os.replace(os.path.join(d, "words.json"), rawp)
    raw = json.load(open(rawp)); merged = []
    for w in raw:                                   # merge split tokens
        t = w["w"] if "w" in w else w["word"]
        item = {"word": t, "start": w.get("s", w.get("start")), "end": w.get("e", w.get("end")), "probability": w.get("probability", 0.9)}
        if "line" in w: item["line"] = w["line"]
        if merged and merged[-1].get("line") == item.get("line") and (t[:1] in ",-." and t[1:2].isalnum() or (re.fullmatch(r"\d", merged[-1]["word"][-1:]) and t[:1] == ",")):
            merged[-1]["word"] += t; merged[-1]["end"] = item["end"]
        elif merged and merged[-1].get("line") == item.get("line") and merged[-1]["word"].startswith("$") and re.fullmatch(r"(thousand|million|billion|trillion)[.,]?", t.lower()):
            merged[-1]["word"] += " " + t; merged[-1]["end"] = item["end"]                     # "$1.5" + "million" -> one measured interval
        else: merged.append(item)
    for w in merged:                                 # line by time (only when the aligner did not already set it)
        if "line" in w: continue
        for T in tim:
            if T["start"] - 0.08 <= w["start"] <= T["end"] + 0.12: w["line"] = T["id"]; break
        else: w["line"] = min(tim, key=lambda T: abs(T["start"] - w["start"]))["id"]
    project = {"_lines": [{"id": l["id"], "text": l["text"]} for l in lines]}
    words, rep = reconcile(project, merged)
    for x in words: x["w"], x["s"], x["e"] = x["word"], x["start"], x["end"]      # legacy keys used by assemble60b/captions60/scene scripts
    json.dump(words, open(os.path.join(d, "words.json"), "w"), indent=1); json.dump(rep, open(os.path.join(d, "transcript_qa.json"), "w"), indent=1)
    print("RECONCILED", len(words), "caption words;", "all script words matched:", rep["all_script_words_matched"], "| low confidence:", len(rep["low_confidence_matches"]))
    if not rep["all_script_words_matched"]: raise SystemExit("script words missing from speech")


if __name__ == "__main__": run(sys.argv[1])
