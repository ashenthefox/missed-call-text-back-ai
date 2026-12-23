import json, sys
n = sys.argv[1]; V = json.load(open(f'out/{n}_vid.json')); A = json.load(open(f'out/{n}_aud.json'))
print(f"=== {n}  dur {V['dur']}s  shots {V['nshots']}  words {len(A['words'])}  wps {len(A['words'])/A['dur']:.2f}  f0 {A['voice_f0_med']}±{A['voice_f0_sd']}Hz")
print('SCRIPT:'); 
for s in A['segments']: print(f"  [{s[0]:5.1f}-{s[1]:5.1f}] {s[2]}")
print('SHOTS: t0-t1 kind zoom pan jit bright sat hue fill sharpC/P')
for s in V['shots']: print(f"  {s['t0']:5.1f}-{s['t1']:5.1f} {s['kind']:8s} z{s['zoom']:>5} p{s['pan']} j{s['jitter']} b{s['bright']} s{s['sat']} h{s['hue']} f{s['fill']} sh{int(s['sharp_c'])}/{int(s['sharp_p'])} v{s['vignette']}")
import statistics as st
ys=[c[2] for c in V['caps'] if c[2]]
print('CAPTION y median', round(st.median(ys),2) if ys else None)
print('HITS:', [(h['t'], h['level'], 'W' if h['near_word'] else ('G' if h['in_gap'] else 's')) for h in A['hits']])
print('gap_db', A['gap_db'][:10], 'speech_db', A['speech_db'], 'chroma', A['chroma_stability'], 'head/tail', A['head_db'], A['tail_db'])
