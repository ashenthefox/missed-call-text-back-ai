import json, sys
for n in sys.argv[1:]:
    V = json.load(open(f'out/{n}_vid.json')); A = json.load(open(f'out/{n}_aud.json'))
    print(f"=== {n} {V['dur']}s shots {V['nshots']} wps {len(A['words'])/A['dur']:.2f} f0 {A['voice_f0_med']}")
    for s in A['segments']: print(f"  [{s[0]:4.1f}] {s[2]}")
    print('  cuts@', [s['t0'] for s in V['shots']][1:30], '| hits', [(h['t']) for h in A['hits']])
