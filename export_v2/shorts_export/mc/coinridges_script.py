"""SHOEBILLY SHORT (slot 12:30 ET, 2026-12-20): why do coins have ridges? Everyday Object Secrets #1. Bet SB-1 'THE FAMOUS QUESTION'.
Sources (all opened 2026-12-20; every spoken claim is in at least 2):
(1) Mental Floss 'Why Coins Have Ridges' https://www.mentalfloss.com/live-smarter/money/why-coins-have-ridges : clippers shaved 'a tiny amount of metal all the way around the rims' of coins and sold the shavings; reeded edges ruined this because a shaved edge would be obvious; Newton became warden of the Royal Mint in 1696 and 'used reeded edges, among other means, to combat clippers and counterfeiters'; current Mint specs: dimes 118 ridges, quarters 119.
(2) Wikipedia 'Reeding' https://en.wikipedia.org/wiki/Reeding : some gold and silver coins were reeded 'to discourage clipping, i.e. scraping off the precious metals from the edge of the coin'; reeding by Isaac Newton in 1698 made the practice more difficult (Mental Floss says 1696 for the wardenship: so we say 'in the sixteen nineties').
(3) Reader's Digest 'Why coins have ridged edges' https://www.rd.com/article/why-coins-have-ridged-edges/ : a dime has 118 ridges, a quarter 119; ridges stop 'coin clipping' (criminals shaved precious metal off edges and spent the lighter coins at full value); Newton at the Royal Mint in the late 1600s introduced milled edges to make tampering obvious; a clipped edge looks smooth rather than milled.
Claim map: old coins were precious metal (2 gold/silver, 3 precious metal, 1 clippers sold shavings); thieves shaved edges (1,2,3); smooth edge hides the shave / ridged shave is obvious (1 'would be obvious', 3 'clipped edge looks smooth rather than milled'); Newton + sixteen nineties + ridged edges against clippers (1,2,3); dime 118 ridges (1,3). Gag (stake only): 'a row of tiny alarm bells'. Disputed date hedged. No tease, no CTA.
Search phrase: 'Why Do Coins Have Ridges?' is the title wording of Mental Floss ('Why Do Coins Have Ridges?'), APMEX, coinsite, herobullion and a dozen other pages (WebSearch 2026-12-20); autocomplete tool not reachable in this run, demand UNKNOWN."""
import json, os, sys
SCRIPT = [
 ('hook', ['Coin ridges were built', 'to catch thieves, not to look pretty.']),
 ('b1',   ['You see, old coins were real silver,', 'and thieves shaved every edge.']),
 ('b2',   ['Smooth edge, nobody notices.', 'Ridged edge, the shave is obvious.']),
 ('b3',   ['In the sixteen nineties,', 'Isaac Newton fought clippers with ridged edges.']),
 ('b4',   ['A dime has one hundred eighteen ridges,', 'honestly, a row of tiny alarm bells.']),
 ('end',  ['Ridges, and that is why', 'coins wear them.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
