from act import *
g=Ashen(); 
for q in g.blocks('trial_spawner|vault|chest|barrel|ladder|ominous.*|decorated_pot|anvil|.*_door',-640,-40,-130,-500,75,0)[:120]: print(q)
for a,b in(((-549,71,-51),(-564,-3,-64)),((-564,-3,-64),(-549,71,-51))):
    try: P=g.nav.path(a,b); print(len(P),[tuple(round(float(v)) for v in q) for q in P[::12]])
    except Exception as e: print(e)
