#!/usr/bin/env python3
"""Replace the old account's task IDs with the new ones in state/jobs/*.md.
usage: python3 swap_task_ids.py <repo folder> <new_ids.json> [--dry]
new_ids.json: {"trig_OLD": "trig_NEW", ...}  one line for each of the 5 tasks in tasks.json"""
import sys, json, re, pathlib
repo, ids = pathlib.Path(sys.argv[1]), json.load(open(sys.argv[2]))
dry = '--dry' in sys.argv
want = {t['old_id'] for t in json.load(open(pathlib.Path(__file__).with_name('tasks.json')))}
bad = want - set(ids)
if bad: sys.exit('STOP: no new ID given for ' + ', '.join(sorted(bad)))
if set(ids) - want: sys.exit('STOP: not one of the 5 tasks: ' + ', '.join(sorted(set(ids) - want)))
if len(set(ids.values())) != len(ids): sys.exit('STOP: two tasks have the same new ID')
if any(not re.fullmatch(r'trig_\w{10,}', v) or v in want for v in ids.values()): sys.exit('STOP: a new ID looks wrong or is an old one')
files = sorted((repo / 'state/jobs').glob('*.md'))
if not files: sys.exit('STOP: no state/jobs/*.md in ' + str(repo))
total = 0
for f in files:
    s = o = f.read_text(encoding='utf-8')
    n = sum(s.count(k) for k in ids)
    for k, v in ids.items(): s = s.replace(k, v)
    if s != o:
        total += n
        print(('would change ' if dry else 'changed ') + f'{f.name}: {n}')
        if not dry: f.write_text(s, encoding='utf-8')
if not total: sys.exit('STOP: found none of the old IDs. Were they already swapped?')
print(('DRY RUN, ' if dry else '') + f'{total} replaced')
