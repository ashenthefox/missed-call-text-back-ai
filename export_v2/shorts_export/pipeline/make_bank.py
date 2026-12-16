#!/usr/bin/env python3
"""Builds state/idea_bank.json (40 scored pitches, 2026-12-05). Scores are estimates made at pitch time;
'verifiable' is preliminary: the daily run MUST re-verify every fact with 2 credible sources before using a pitch.
hero = Poly Haven model slug (CC0) or None. model_ok is checked against api.polyhaven.com/assets?t=models."""
import json, sys, urllib.request
CRIT = ("visual", "hook", "verifiable", "twist", "fresh", "seen", "oneimg")
# id, lane, hook (<=7 words), answer line, demo shot, hero slug, scores(7), famous bonus, sources to check, risk
P = [
 ("A01","object","Why do baseballs have stitches?","108 double-stitched red seams hold the cover on and give the ball its grip and spin","a fastball's seams catch air and the ball curves","baseball_01",(3,2,3,2,3,3,3),0,["MLB","Rawlings"],"ok"),
 ("A02","object","Why do soccer balls have patches?","Twelve pentagons and twenty hexagons make a near-sphere out of flat panels","flat panels fold up into the ball","football",(2,2,3,2,3,3,3),0,["FIFA","Britannica"],"confirm the football model is a soccer ball"),
 ("A03","object","Why does a tape measure hook wobble?","It is loose by exactly the hook's thickness so inside and outside readings both come out right","hook slides in for an outside edge, out for an inside edge","measuring_tape_01",(3,3,2,3,3,3,3),1,["Stanley","engineering explainer"],"ok"),
 ("A04","object","Why do smoke alarms chirp at night?","Cold night air drops the battery voltage below the alarm's low-battery threshold","battery voltage bar sags as the temperature falls","fire_alarm",(3,3,2,3,3,3,2),1,["NFPA","alarm maker FAQ"],"ok"),
 ("A05","object","Why are tires black?","Carbon black is mixed into the rubber to make it strong and heat-resistant","a pale rubber ring turns black and survives a wear test","old_tyre",(3,2,2,3,3,3,3),0,["tire maker","ACS"],"check the 1912 claim before using"),
 ("A06","object","Why do highway barriers look like that?","The sloped base lifts a car's tires so it slides along the wall instead of smashing it","a tire rides up the slope and the car turns parallel","concrete_road_barrier",(3,2,2,2,3,3,3),0,["FHWA","NJDOT"],"ok"),
 ("A07","object","Why do power lines have orange balls?","They make the wires visible to low-flying aircraft","a plane's view: invisible wire, then bright balls appear","modular_electricity_poles",(2,2,3,2,3,3,3),0,["FAA","utility"],"ok"),
 ("A08","object","Why are some streetlights orange?","Sodium lamps give a lot of light for little power and spare astronomers' skies","orange vs white light spectrum over a street","street_lamp_01",(3,2,2,3,3,3,3),0,["Flagstaff dark-sky","IDA"],"ok"),
 ("A09","object","Thousands of ducks crossed the ocean.","A 1992 container spill sent 28,800 bath toys drifting and mapped ocean currents","ducks scatter across a map of the Pacific","rubber_duck_toy",(3,3,2,3,3,3,3),1,["NOAA","Ebbesmeyer interviews"],"count and year need two sources"),
 ("A10","object","Why does a spray can rattle?","A steel ball inside mixes the settled pigment back into the paint","the ball shakes the paint from clear to uniform colour","spray_paint_bottles",(3,2,3,2,3,3,3),0,["can maker","chemistry reference"],"ok"),
 ("A11","object","Why are bananas curved?","They grow upward toward light, bending against gravity","a banana hand grows and bends toward the sun","bananas",(3,3,2,3,3,3,3),1,["botany source","grower association"],"ok"),
 ("A12","object","Why do onions make you cry?","Cutting releases a gas that reacts with your eye's moisture","sliced onion releases a cloud that reaches an eye","yellow_onion",(3,2,3,2,3,3,2),0,["ACS","Science 2002 study"],"ok"),
 ("A13","object","Why does cooking gas smell like eggs?","Gas is naturally odorless; companies add a smelly chemical so leaks are noticed","clear gas cloud turns visible yellow when scent is added","propane_tank",(2,2,3,3,3,2,2),0,["NPGA","PHMSA"],"do not mention the 1937 disaster"),
 ("A14","object","Why do ad clocks say ten ten?","The hands frame the logo and look like a smile","hands sweep to ten ten around a logo","wall_clock",(3,3,1,3,3,3,3),1,["watchmaker statements","design history"],"origin is contested: skip unless two firm sources"),
 ("A15","object","The moon rock that was just wood.","A museum's prized moon rock was found to be petrified wood","a rock cracks open to wood grain","moon_rock_01",(3,3,3,3,3,1,3),0,["Reuters","Rijksmuseum"],"ok"),
 ("A16","object","Why do screwdrivers slip out?","The cross was designed so the driver slips out before overtightening","driver slips out at the torque limit","screwdriver",(2,2,2,3,3,2,2),0,["Phillips history","engineering source"],"screw is procedural, partial"),
 ("A17","object","Why is snooze exactly nine minutes?","Early clock gears forced a near-ten-minute delay that stuck","gear tooth count drives the delay","alarm_clock_01",(3,3,1,2,3,3,2),1,["clock history","clockmaker"],"contested: skip unless two firm sources"),
 ("A18","object","Why do jeans have a tiny pocket?","It was built to hold a pocket watch","a pocket watch slides into the jeans pocket","vintage_pocket_watch",(2,3,3,3,3,3,3),1,["Levi's archive","fashion history"],"jeans are procedural, partial"),
 ("A19","object","Red, right, returning: what is it?","Keep red marker buoys on your right when heading into harbor","a boat passes red and green buoys","ocean_buoy",(2,2,3,2,3,1,2),0,["US Coast Guard","NOAA"],"low score on recognition"),
 ("A20","object","Why are wrenches angled?","The fifteen-degree head lets you flip the wrench in a tight space","wrench flips to take two bites on a bolt","combination_wrench",(3,2,2,2,3,2,3),0,["tool maker","engineering source"],"ok"),
 ("B01","people","He ignored the missile alarm.","Stanislav Petrov judged a 1983 launch warning a false alarm and did not report it","console flashes red, he waits, nothing arrives","vintage_spacecraft_instrument",(3,3,3,3,3,2,2),1,["BBC","Arms Control Association"],"no tragedy: stress the false alarm and the sunlight-on-clouds cause"),
 ("B02","people","A square peg, a round hole.","Apollo 13's crew built a CO2 filter adapter from bags, tape and cardboard","square cartridge adapts to a round socket","vintage_spacecraft_instrument",(2,3,3,3,3,3,3),1,["NASA","NASA oral history"],"cartridge is procedural, partial"),
 ("B03","people","He drank bacteria on purpose.","Barry Marshall swallowed H. pylori to prove it causes ulcers and won a Nobel","flask raised, drunk; microscope slide shows the bug","chemistry_set",(2,3,3,3,3,2,2),1,["Nobel Prize org","NIH"],"history only, no medical advice"),
 ("B04","people","He sold insulin for one dollar.","Banting, Best and Collip each sold the insulin patent for one dollar","coin changes hands, vial lines up","vintage_microscope",(2,3,3,3,3,2,2),0,["University of Toronto","Nobel Prize org"],"ok"),
 ("B05","people","Marie Curie's notebooks still glow.","Her notes remain radioactive and are kept in lead-lined boxes","a notebook in a box reads on a counter","binder_notebook",(2,3,2,3,3,3,3),1,["Science Museum","BNF France"],"exact half-life wording needs two sources"),
 ("B06","people","A melted candy bar invented microwaves.","Percy Spencer noticed a snack melting near radar equipment in 1945","snack melts, then a box cooks food","vintage_microwave",(3,3,2,3,3,3,3),1,["Raytheon","Smithsonian"],"candy type varies by source: use the common ground only"),
 ("B07","people","The pigeon who saved a battalion.","Cher Ami flew a message after being shot, helping save about 200 soldiers","pigeon flies through smoke carrying a message","None",(1,3,3,3,3,2,3),0,["Smithsonian","US Army"],"no pigeon model"),
 ("B08","people","The bear that joined the army.","Wojtek carried artillery shells for Polish troops and was enlisted","bear carries a crate","None",(1,3,3,3,3,2,3),1,["Polish Institute","BBC"],"no bear model"),
 ("B09","people","The dog who waited nine years.","Hachiko kept returning to a station after his owner died","dog sits at a station","None",(1,3,3,2,2,3,3),0,["Tokyo records","BBC"],"emotional-bait risk: skip"),
 ("B10","people","The horse that carried shells.","Sergeant Reckless made dozens of ammunition trips in one Korean War battle","horse climbs a hill with boxes","None",(1,2,3,3,3,1,2),0,["US Marine Corps","Smithsonian"],"no horse model"),
 ("B11","people","The dogs that ran the serum.","Sled dog teams relayed diphtheria serum to Nome in 1925","sled team crosses ice","None",(1,3,2,3,3,2,2),0,["National Park Service","Alaska archives"],"Balto vs Togo credit contested"),
 ("B12","people","Two minutes to land on a river.","Captain Sullenberger landed on the Hudson in 2009 and everyone survived","plane glides to the river","None",(1,3,3,3,3,3,3),0,["NTSB","FAA"],"no plane model"),
 ("B13","people","He rode a rocket sled.","John Stapp survived a rocket sled stop and showed humans can take huge g forces","sled stops hard","None",(1,3,3,3,3,1,3),0,["USAF","Smithsonian"],"no sled model"),
 ("B14","people","The first X-ray was his wife's hand.","Wilhelm Roentgen imaged Bertha's hand, ring and bones, in 1895","a hand lights up as bones","None",(1,3,3,3,3,2,3),0,["Nobel Prize org","NLM"],"hand is procedural, partial"),
 ("B15","people","They flipped a coin to fly first.","The Wright brothers tossed a coin before the first powered flight in 1903","coin spins then glider rolls","None",(1,3,3,3,2,3,3),1,["Library of Congress","Smithsonian"],"no aircraft model"),
 ("B16","people","The first computer bug was a moth.","Grace Hopper's team taped a moth into a logbook in 1947","tweezers lift a moth from a relay","None",(1,3,3,3,3,2,3),1,["Smithsonian","US Navy"],"moth is procedural"),
 ("B17","people","Could you patent the sun?","Jonas Salk did not patent the polio vaccine","vial in sunlight","vintage_microscope",(2,3,2,2,3,2,2),1,["Murrow interview records","March of Dimes"],"avoid value claims"),
 ("B18","people","One officer stopped a nuclear torpedo.","Vasili Arkhipov withheld his consent to launch during the 1962 crisis","three keys, one stays turned","None",(1,3,3,3,3,1,2),0,["National Security Archive","Bulletin of the Atomic Scientists"],"no submarine model"),
 ("B19","people","He broke ribs before breaking Mach one.","Chuck Yeager closed the hatch with a broom handle after a horse fall","broom handle slides into the latch","wooden_broom",(2,3,2,3,3,2,3),0,["Smithsonian","Yeager memoir"],"ok"),
 ("B20","people","The dog who became a sergeant.","Stubby served in World War One and was promoted for his service","dog salutes","None",(1,2,3,3,3,1,2),0,["Smithsonian","US Army"],"no dog model"),
]
def main():
    try:
        rq = urllib.request.Request("https://api.polyhaven.com/assets?t=models", headers={"User-Agent": "curl/8.5"}); d = json.load(urllib.request.urlopen(rq, timeout=25)); names = set(d)
    except Exception as e:
        print("Poly Haven API unreachable:", e, file=sys.stderr); names = None
    import re
    for r in P:
        n = len(re.findall(r"[A-Za-z0-9'-]+", r[2]))
        assert n <= 7, (r[0], n, r[2])
    bank = []
    for pid, lane, hook, ans, demo, hero, sc, bonus, srcs, risk in P:
        slug = None if hero == "None" else hero
        s = dict(zip(CRIT, sc)); total = sum(sc)
        bank.append({"id": pid, "lane": lane, "hook": hook, "answer": ans, "demo_shot": demo, "hero": slug,
                     "model_ok": (slug in names) if (slug and names is not None) else False,
                     "scores": s, "total": total, "famous_bonus": bonus, "sources_to_check": srcs, "risk": risk,
                     "verified": False, "status": "candidate", "pitched": "2026-12-05"})
    json.dump(bank, open(sys.argv[1] if len(sys.argv) > 1 else "idea_bank.json", "w"), indent=1)
    el = [b for b in bank if b["total"] >= 16 and b["model_ok"] and "skip" not in b["risk"].lower()]
    print(len(bank), "pitches;", sum(b["lane"] == "object" for b in bank), "object,", sum(b["lane"] == "people" for b in bank), "people")
    print("eligible now (total>=16, model_ok, not skip):", len(el), [b["id"] for b in el])
main()
