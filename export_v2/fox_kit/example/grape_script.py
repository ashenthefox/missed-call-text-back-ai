"""12 grapes under the table (New Year). Facts opened 2026-12-23: en.wikipedia.org/wiki/Twelve_Grapes (one per bell, since at least 1895, Alicante growers spread it in 1909 after an overproduction), npr.org 2012/12/26 (Alicante surplus story + 1880s Madrid), cbsnews.com new-years-grapes-tradition-spain-under-table (table = recent twist, for love), knowyourmeme.com (TikTok since about 2022, luck in love), time.com/6550868 + AAA (Philippines 12 round fruits), sunset.com + AAA (Colombia, empty suitcase), cathaypacific.com (Denmark, jumping off chairs)."""
import json, os, sys
SCRIPT = [
 ('hook', ["Every New Year's Eve, people hide under a table,", 'and eat twelve grapes.']),
 ('b1',   ['One grape for every bell.']),
 ('b2',   ["In Spain, it's for good luck."]),
 ('b3',   ['Farmers with way too many grapes', 'helped it spread.']),
 ('b4',   ["The table part? That's for love."]),
 ('b5',   ['The Philippines does twelve round fruits.']),
 ('b6',   ['Colombians run around with a suitcase.']),
 ('b7',   ['And Danes jump off chairs.']),
 ('end',  ['So this year,', 'just do everything.']),
]
GAP = 0.25
GAPS = {'hook': .30, 'b1': .35, 'b2': .25, 'b3': .30, 'b4': .35, 'b5': .25, 'b6': .25, 'b7': .40, 'end': .2}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1); print(len(L), 'lines', sum(len(x['text'].split()) for x in L), 'words')
