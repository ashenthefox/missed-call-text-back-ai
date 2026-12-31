#!/usr/bin/env python3
"""ideas.py - LOCKED creative writer. Every piece of text (hook bar, captions, drop word, labels, title, description, hashtags)
comes from the formula banks below, which are the formulas seen in the reference Unstable SMP shorts. No AI creativity involved:
same seed + same inputs = same text. A different seed gives a different concept. qa.py checks the text against these same patterns.
usage: python scripts/ideas.py [--n 5]     (prints concepts; plan.py calls fill() automatically)"""
import random, re, sys
from common import *

GENERIC_NAMES = ["UNSTABLE", "THE SERVER", "THE LAST SURVIVOR", "THE HERO", "THE KING", "THE TRAITOR"]
# hook formulas (OBSERVED in the reference shorts). {N} = a name/role, {X} = a phrase from the bank
HOOKS = [
    ("cooked_name", "{N} IS SO COOKED", 3), ("what_if", "WHAT IF... {X}", 3), ("pov", "POV: {X}", 3), ("only_stop", "THE ONLY PERSON WHO CAN STOP {N}", 2),
    ("mission", "MISSION: {X}", 2), ("how_end", "HOW {N} WILL END", 2), ("last_hope", "{N}'S LAST HOPE", 3), ("the_cooked", "THE {Z} IS COOKED", 2),
]
BANK_X = {
    "what_if": ["EVERYTHING COLLAPSED", "NOBODY SURVIVED", "THE SERVER TURNED ON YOU", "IT ALL WENT WRONG", "THE LAST PLAN FAILED", "YOU WERE LEFT TO DIE", "THE ARMY NEVER CAME",
                "THE KING FELL", "THEY BETRAYED YOU", "THE PORTAL NEVER CLOSED", "EVERYONE TURNED ON EVERYONE", "THE WAR NEVER ENDED"],
    "pov": ["YOU ARE THE LAST ONE LEFT", "THE SERVER TURNS ON YOU", "EVERYTHING FALLS APART", "YOU CAN'T TRUST ANYONE", "YOU STAND ALONE", "THE WHOLE SERVER HUNTS YOU",
            "YOUR ARMY LEFT YOU", "IT'S THE FINAL FIGHT", "YOU'RE THE LAST HOPE", "THE KING CALLS YOUR NAME"],
    "mission": ["SURVIVE UNSTABLE", "STOP THE COLLAPSE", "FIND THE TRAITOR", "OUTLAST EVERYONE", "PROTECT THE KING", "END THE WAR", "WIN THE FINAL FIGHT", "BREAK THE SERVER"],
    "Z": ["SERVER", "KINGDOM", "LAST HOPE", "WHOLE TEAM", "PLAN", "ARMY", "EMPIRE", "KING"],
}
THEMES = {  # caption sets: 4 rising lines, 2-4 words each (OBSERVED: short phrases, tension up to the drop)
    "doom": ["IT STARTED CALM", "THEN IT CRACKED", "NO WAY BACK", "EVERYTHING BREAKS"],
    "hope": ["ONE LAST CHANCE", "THE SERVER WATCHES", "NO ONE IS COMING", "STAND ALONE"],
    "betrayal": ["TRUST NO ONE", "THEY ARE WATCHING", "ONE WRONG MOVE", "IT ENDS HERE"],
    "war": ["THE CALM BEFORE", "THEY ARE COMING", "NO TURNING BACK", "HOLD THE LINE"],
    "fate": ["THIS IS IT", "ALL OR NOTHING", "NO SECOND CHANCE", "HERE IT COMES"],
    "left_to_die": ["YOU LEFT ME", "TO DIE AT THEIR HANDS", "IN THE DARK", "NOW I RETURN"],
    "return": ["THEY THOUGHT I FELL", "YET I STAND", "BEFORE YOU ALL", "AND I REMEMBER"],
    "rise": ["IT BEGINS QUIET", "THEN THE SKY TURNS", "THE SERVER SHAKES", "AND THEY RUN"],
    "last_stand": ["ONE MAN LEFT", "THE WALLS FALL", "STILL HE STANDS", "THIS IS THE END"],
    "shadow": ["SOMETHING IS WRONG", "THE LIGHTS GO OUT", "THEY CAN'T HIDE", "I SEE YOU"],
    "king": ["THE KING WATCHES", "HIS ARMY WAITS", "ONE WORD AWAY", "BOW OR BREAK"],
    "storm": ["THE STORM IS HERE", "NOWHERE TO RUN", "EVERYTHING SHAKES", "IT'S OVER NOW"],
}
DROP_WORDS = ["UNSTABLE", "COOKED", "CHAOS", "FINAL", "BREAK", "RUN", "WAR", "NOW", "END", "PURGATORY", "REVENGE", "FALL"]
VERBS = [("Will End", "Everyone"), ("Is Cooked", ""), ("Will Win", "Unstable SMP"), ("Will Break", "The Server"), ("Is Done For Good", ""), ("Will Survive", "Everything"),
         ("Will Take Revenge On", "The Server"), ("Is Coming For", "The King"), ("Will Destroy", "Unstable SMP"), ("Is The Last Hope Of", "The Server"), ("Will Return To", "End The War")]
HOOK_REGEX = [r"^.{2,26} IS SO COOKED$", r"^WHAT IF\.\.\. .{4,30}$", r"^POV: .{4,34}$", r"^THE ONLY PERSON WHO CAN STOP .{2,24}$", r"^MISSION: .{4,30}$",
              r"^HOW .{2,24} WILL END$", r"^.{2,24}'S? LAST HOPE$", r"^THE .{2,16} IS COOKED$",
              r"^WHOLE UNSTABLE SMP AGAINST .{2,24}$", r"^.{2,24} THE GREATEST (KING|LEADER|HERO|WARLORD)$", r"^.{2,24} IS (NAPOLEON|GOJO|THE GOAT|A GOD|THE LAST KING)$", r"^HOW IT ALL (STARTED|ENDED)\.\.\.$",
              r"^\d+K? VS \d+K$", r"^THE MONSTER$", r"^WHO'S YOUR FAVORITE CHARACTER$", r"^BEST PLAYER IN THE MULTIDIMENSIONAL WAR\?$", r"^BEST SWORD PVPERS ON UNSTABLE$", r"^NO ONE CAN MATCH HIS AURA$", r"^THE GREATEST COMEBACK IN ALL OF MINECRAFT$", r"^NO NEED FOR .{2,16}, WE GOT .{2,24}$"]

# PLOTS (OBSERVED in the 2nd feed recording, ~15 shorts by ~14 creators): each plot ties the hook bar, the title, the description and the shot order together.
# arc: intro = massive army / wide establishing shot, third = third-person hero, fight = kills and explosions after the drop.
PLOTS = [
    dict(id="cooked_classic", w=6, hook=None, title=None, arc="army_hero_fight"),                                  # the 8 classic formulas above
    dict(id="whole_vs", w=3, hook="WHOLE UNSTABLE SMP AGAINST {N}", title="Whole Unstable SMP Against {Nt} | Unstable SMP Edit", arc="army_hero_fight"),
    dict(id="greatest_king", w=3, hook="{N} THE GREATEST {R}", title="{Nt} The Greatest {Rt} of Unstable SMP", arc="army_hero_fight", roles=["KING", "LEADER", "HERO", "WARLORD"]),
    dict(id="is_figure", w=2, hook="{N} IS {F}", title="{Nt} is {Ft} of Unstable SMP", arc="army_hero_fight", figures=["NAPOLEON", "GOJO", "THE GOAT", "A GOD", "THE LAST KING"]),
    dict(id="start_end", w=3, hook_seq=["HOW IT ALL STARTED...", "HOW IT ALL ENDED..."], title="How it all ended | Unstable SMP", arc="army_hero_fight"),
    dict(id="countdown", w=3, hook_seq=["10K VS 10K", "30 VS 10K", "6 VS 10K", "1 VS 10K"], title="1 vs 10k players | {Nt} edit | Unstable SMP", arc="army_hero_fight"),
    dict(id="monster", w=2, hook="THE MONSTER", title="The psychopath he created | Unstable SMP", arc="hero_fight"),
    dict(id="fav_char", w=2, hook="WHO'S YOUR FAVORITE CHARACTER", title="This is the Unstable SMP #edit", arc="hero_fight"),
    dict(id="best_player", w=2, hook="BEST PLAYER IN THE MULTIDIMENSIONAL WAR?", title="Best player in the multidimensional war?", arc="hero_fight"),
    dict(id="best_pvp", w=2, hook="BEST SWORD PVPERS ON UNSTABLE", title="Best Pvpers On Unstable | PvP Edit | #minecraft", arc="hero_fight"),
    dict(id="aura", w=2, hook="NO ONE CAN MATCH HIS AURA", title="No one can match his aura | {Nt} X Unstable SMP", arc="hero_fight"),
    dict(id="comeback", w=1, hook="THE GREATEST COMEBACK IN ALL OF MINECRAFT", title="The Greatest Comeback In All Of Minecraft", arc="army_hero_fight"),
    dict(id="no_need", w=1, hook="NO NEED FOR {A}, WE GOT {N}", title="No need for {At}, we got {Nt}", arc="hero_fight", others=["WEMMBU", "SPOKE", "THE KING"]),
]
SOUNDS_SEEN = ["Brazilian funk / Montagem phonk (Montagem..., Funk Taka, Tseluy Funk)", "slowed phonk (Fenomenal, Ultra Slowed)", "trance remix (Check It Out, Kyau & Albert)", "Juice WRLD (Come & Go)", "original sound with film score"]
TAGS_SEEN = ["#unstablesmp", "#edit", "#minecraft", "#foryou", "#gaming", "#minecraftedit", "#shorts"]
TAGS = ["#unstablesmp", "#minecraft", "#shorts", "#minecraftedit", "#edit", "#smp", "#minecraftshorts", "#unstable"]

DISPLAY = {}
def nm(x):
    """FLAMEFRAGS -> FlameFrags as the owner wrote it"""
    d = DISPLAY.get(x); return d if d and d != d.upper() else x.title()

def names(cfg):
    global DISPLAY
    DISPLAY = {x.strip().upper(): x.strip() for x in cfg.get("characters", [])}
    n = [x.strip().upper() for x in cfg.get("characters", []) if x.strip()]
    return n or GENERIC_NAMES

def learned(cfg):
    """the owner's own results (auto.py --result "HOOK TEXT" viewed% average_viewed%) -> weight per plot. Few numbers change little, many change a lot."""
    r = cfg.get("results") or []; val = lambda x: float(x["viewed"]) * float(x["watched"]) / 1e4
    if len(r) < 2: return {}
    mean = sum(map(val, r)) / len(r); by = {}
    for x in r: by.setdefault(x["plot"], []).append(val(x))
    return {k: min(2.5, max(0.4, 1 + (sum(v) / len(v) / max(1e-6, mean) - 1) * 2.0 * len(v) / (len(v) + 2))) for k, v in by.items()}

def plot_of(hook):
    """which plot a hook text belongs to"""
    h = hook.upper().strip()
    for x in PLOTS:
        t = [x["hook"]] if x.get("hook") else x.get("hook_seq") or []
        if any(re.match("^" + re.sub(r"\\\{[A-Z]\\\}", ".{1,26}", re.escape(q)) + "$", h) for q in t): return x["id"]
    return "cooked_classic"

COMMENTS = ["who wins this, {Nt} or the whole server?", "which second goes hardest?", "who should the next edit be about?", "name one player who could stop {Nt}", "best fight on Unstable so far? drop it below", "rate the drop 1-10"]

def concept(cfg, palette, rng, idx):
    N = rng.choice(names(cfg)); key, tpl, _ = rng.choices(HOOKS, weights=[h[2] for h in HOOKS])[0]
    lw = learned(cfg); plot = rng.choices(PLOTS, weights=[x["w"] * lw.get(x["id"], 1.0) for x in PLOTS])[0]
    if cfg.get("plot") in {x["id"] for x in PLOTS}: plot = [x for x in PLOTS if x["id"] == cfg["plot"]][0]
    hook = tpl.replace("{N}", N).replace("{X}", rng.choice(BANK_X.get(key, ["UNSTABLE"]))).replace("{Z}", rng.choice(BANK_X["Z"]))
    hook_seq = None; plot_title = None; R = rng.choice(plot.get("roles", ["KING"])); F = rng.choice(plot.get("figures", ["NAPOLEON"])); A = rng.choice(plot.get("others", ["WEMMBU"]))
    if plot["id"] != "cooked_classic":
        key = plot["id"]
        if plot.get("hook_seq"):
            hook_seq = list(plot["hook_seq"]); hook = hook_seq[0]
        else:
            hook = plot["hook"].replace("{N}", N).replace("{R}", R).replace("{F}", F).replace("{A}", A)
        plot_title = plot["title"].replace("{Nt}", nm(N)).replace("{Rt}", R.title()).replace("{Ft}", F.title()).replace("{At}", nm(A)) + " \U0001F525"
    hook = hook.replace("S'S ", "S' ")   # FLAMEFRAGS' LAST HOPE, never FLAMEFRAGS'S
    theme = rng.choice(list(THEMES)); verb, target = rng.choice(VERBS); drop = rng.choice(DROP_WORDS)
    hero = nm(N) if N not in ("UNSTABLE",) else "Unstable"
    title = plot_title or (("%s %s %s" % (hero, verb, target)).replace("  ", " ").strip() + " \U0001F525")
    tags = list(TAGS_SEEN[:5]) + [t for t in plot.get("tags", [])] if plot_title else list(TAGS)
    if N not in GENERIC_NAMES: tags = tags + ["#" + re.sub(r"[^a-z0-9]", "", N.lower())]
    d1 = rng.choice(["%s", "%s \U0001F525", "%s... watch till the end", "%s (watch till the drop)"]) % (plot_title.split(" | ")[0].replace(" \U0001F525", "") if plot_title else hook.capitalize())
    d2 = rng.choice(["Unstable SMP edit.", "Unstable SMP, the full chaos.", "Another Unstable SMP edit.", "Unstable SMP edit, sound on."])
    desc = [d1, "", d2, "", " ".join(tags)]
    if cfg.get("credit_line"):
        desc += ["", cfg["credit_line"]]
    return dict(id=idx, comment=random.Random(str(cfg["seed"]) + hook).choice(COMMENTS).replace("{Nt}", hero), hook_text=hook[:60], hook_kind=key, theme=theme, caption_lines=THEMES[theme], drop_word=drop, palette=palette,
                title_parts=dict(hero=hero, verb=verb, target=target), title=title, description="\n".join(desc), hashtags=tags, plot=plot["id"], hook_seq=hook_seq, arc=plot["arc"])

def generate(cfg, palette, n=5):
    rng = random.Random(cfg["seed"] * 7919); out, seen = [], set()
    tries = 0
    while len(out) < n:
        c = concept(cfg, palette, rng, len(out) + 1); tries += 1
        if c["hook_text"] not in seen or tries > 60:   # a forced fixed-hook plot has only one hook: stop retrying
            seen.add(c["hook_text"]); out.append(c)
    return out

def fill(cfg, palette, picks, song):
    """fill EVERY missing creative field from concept #1 (hard lock: the engine writes all text)."""
    picks = dict(picks or {}); c = generate(cfg, picks.get("palette") or palette)[0]
    for k in ("hook_text", "title_parts", "hook_seq", "plot", "arc"):
        picks.setdefault(k, c[k])
    # invented story captions and the big centre drop word read as fake and robotic: OFF unless the owner asks (config "invented_captions": true)
    if cfg.get("invented_captions"):
        picks.setdefault("drop_word", c["drop_word"])
        if not picks.get("caption_lines") and not picks.get("captions") and not (song.get("lyrics") and len(song["lyrics"]) >= 4):
            picks["caption_lines"] = c["caption_lines"]
    for k in ("title", "description", "hashtags"):   # the AI's / owner's own wording always survives into UPLOAD.txt
        if picks.get(k):
            c[k] = picks[k]
    picks["_concept"] = c
    return picks

def text_check(plan):
    """used by qa.py: returns list of (ok, name, detail)"""
    res = []; h = plan["hook"]["text"]
    res.append((any(re.match(r, h) for r in HOOK_REGEX), "text lock: hook formula", h))
    caps = [c for c in plan["captions"] if not c["accent"]]
    bad = [c["text"] for c in caps if not (2 <= len(c["text"].split()) <= 4) and plan["caption_source"] != "whisper lyrics"]
    res.append((not bad, "text lock: captions 2-4 words", "%d captions, offenders %s" % (len(caps), bad[:3])))
    acc = [c["text"] for c in plan["captions"] if c["accent"]]
    res.append((all(len(a.split()) == 1 for a in acc), "text lock: one-word drop accent", str(acc)))
    res.append((all(c["text"] == c["text"].upper() for c in plan["captions"]) and h == h.upper(), "text lock: caps", "ok"))
    return res

def main():
    cfg = load_config(); n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 5
    for c in generate(cfg, "red", n):
        print("#%d  HOOK: %s\n    CAPTIONS: %s | DROP: %s\n    TITLE: %s\n" % (c["id"], c["hook_text"], " / ".join(c["caption_lines"]), c["drop_word"], c["title"]))

if __name__ == "__main__":
    main()
