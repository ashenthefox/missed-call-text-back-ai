# original drawing: Ashen as a screaming charcoal fox, 1920x1080, drawn in SVG
import random,math
random.seed(4)
def tuft(cx,cy,rx,ry,a0,a1,n,ln,jit=.35,inner=.0):
    """jagged fur outline along an ellipse arc (degrees), returns points"""
    P=[]
    for i in range(n+1):
        a=math.radians(a0+(a1-a0)*i/n); r=1+random.uniform(-.015,.015); P.append((cx+rx*r*math.cos(a),cy+ry*r*math.sin(a)))
        if i<n:
            b=math.radians(a0+(a1-a0)*(i+.62)/n); l=ln*(1+random.uniform(-jit,jit)); P.append((cx+(rx+l)*math.cos(b),cy+(ry+l)*math.sin(b)))
    return P
pt=lambda P:' '.join(f'{x:.1f},{y:.1f}' for x,y in P)
mir=lambda P:[(1920-x,y) for x,y in P]
def poly(P,f,extra=''): return f'<polygon points="{pt(P)}" fill="{f}" {extra}/>'
def both(P,f,e=''): return poly(P,f,e)+poly(mir(P),f,e)
def strokes(cx,cy,rx,ry,n,l,col,w,op,a0=0,a1=360):
    s=''
    for _ in range(n):
        a=math.radians(random.uniform(a0,a1)); r=math.sqrt(random.uniform(.12,1)); x=cx+rx*r*math.cos(a); y=cy+ry*r*math.sin(a); d=math.atan2(y-(cy+60),x-cx)+random.uniform(-.25,.25); L=l*random.uniform(.5,1.3)
        s+=f'<path d="M{x:.0f} {y:.0f} q{L*.5*math.cos(d)+random.uniform(-6,6):.0f} {L*.5*math.sin(d)+random.uniform(-6,6):.0f} {L*math.cos(d):.0f} {L*math.sin(d):.0f}" stroke="{col}" stroke-width="{w*random.uniform(.6,1.4):.1f}" fill="none" stroke-linecap="round" opacity="{op}"/>'
    return s
o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080"><defs>'
'<radialGradient id="bg" cx=".5" cy=".55" r=".75"><stop offset="0" stop-color="#7a0d18"/><stop offset=".55" stop-color="#2a0308"/><stop offset="1" stop-color="#000"/></radialGradient>'
'<radialGradient id="fur" cx=".5" cy=".42" r=".62"><stop offset="0" stop-color="#6a6472"/><stop offset=".6" stop-color="#3b3742"/><stop offset="1" stop-color="#1d1a22"/></radialGradient>'
'<radialGradient id="chk" cx=".5" cy=".4" r=".7"><stop offset="0" stop-color="#e9e4ec"/><stop offset="1" stop-color="#8b8494"/></radialGradient>'
'<radialGradient id="mth" cx=".5" cy=".35" r=".75"><stop offset="0" stop-color="#1a0206"/><stop offset=".7" stop-color="#5d0a18"/><stop offset="1" stop-color="#8f1427"/></radialGradient>'
'<linearGradient id="tng" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9405a"/><stop offset="1" stop-color="#ff8ba0"/></linearGradient>'
'<linearGradient id="ear" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#17141b"/><stop offset="1" stop-color="#7d3b52"/></linearGradient>'
'<filter id="gl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="26"/></filter><filter id="sf"><feGaussianBlur stdDeviation="9"/></filter></defs><rect width="1920" height="1080" fill="url(#bg)"/>']
# ears
ear=[(560,470),(470,300),(430,120),(425,-60),(470,-30),(560,40),(660,130),(760,240),(800,330)]
o.append(both(ear,'#26222b')); o.append(both([(590,400),(520,270),(487,120),(478,20),(560,90),(650,190),(712,290)],'url(#ear)'))
for k in range(9): x=600+k*13; o.append(both([(x-26,400),(x-60+k*5,230+k*9),(x+16,398)],'#4b4553' if k%2 else '#5d5766'))
# head and cheeks
head=tuft(960,520,560,430,0,360,54,46); o.append(poly(head,'url(#fur)'))
ck=tuft(560,700,250,250,70,250,13,120,.3)+[(700,500),(800,760),(700,930)]; o.append(both(ck,'#2b2731')); ck=tuft(620,730,190,190,75,235,10,95,.3)+[(790,560),(840,800),(740,900)]; o.append(both(ck,'url(#chk)'))
o.append(strokes(960,430,520,330,520,60,'#120f16',3.2,.55)); o.append(strokes(960,400,500,300,420,52,'#8b8496',2.4,.42)); 
# centre stripe like the skin
o.append(poly([(905,96),(930,60),(952,100),(972,56),(994,98),(1016,70),(1030,120),(1012,300),(1000,470),(960,520),(920,470),(908,300)],'#a59eae')); o.append(strokes(960,280,46,190,90,44,'#e8e3ec',2.6,.6)); o.append(strokes(960,280,50,190,60,40,'#5a5463',2.6,.6))
# head tuft
for x,h,c,w in((800,60,'#2a2630',60),(1120,60,'#2a2630',60),(850,130,'#3d3845',58),(1070,130,'#3d3845',58),(905,200,'#6d6676',52),(1015,200,'#6d6676',52),(960,240,'#a59eae',44)): o.append(poly([(x-w,120+abs(x-960)*.35),(x-w*.3+(x-960)*.35,150-h),(x+w*.25+(x-960)*.2,95),(x+w,120+abs(x-960)*.35),(x+w*.35-(x-960)*.12,235),(x-(x-960)*.2,330-abs(x-960)*.5),(x-w*.35-(x-960)*.12,235)],c))
# eyes: black, green rim, tiny white pupils, stretched open
for sx in(-1,1):
    cx=960+sx*265; cy=400
    e=lambda k:f'M{cx-sx*165*k:.0f} {cy+58*k:.0f} Q{cx-sx*60*k:.0f} {cy-150*k:.0f} {cx+sx*120*k:.0f} {cy-122*k:.0f} Q{cx+sx*205*k:.0f} {cy-20*k:.0f} {cx+sx*120*k:.0f} {cy+92*k:.0f} Q{cx-sx*30*k:.0f} {cy+150*k:.0f} {cx-sx*165*k:.0f} {cy+58*k:.0f}Z'
    o.append(f'<path d="{e(1.22)}" fill="#19ff5a" filter="url(#gl)" opacity=".95"/><path d="{e(1.13)}" fill="#0c0a10"/><path d="{e(1.0)}" fill="#2dff6a"/><path d="{e(.84)}" fill="#050407"/>')
    o.append(f'<circle cx="{cx-sx*8}" cy="{cy-6}" r="46" fill="#fff" filter="url(#sf)" opacity=".8"/><circle cx="{cx-sx*8}" cy="{cy-6}" r="30" fill="#fff"/><circle cx="{cx-sx*8}" cy="{cy-6}" r="9" fill="#000"/>')
    for q in range(7): a=math.radians(200+q*24); o.append(f'<path d="M{cx+math.cos(a)*62:.0f} {cy+math.sin(a)*52:.0f} L{cx+math.cos(a+.1)*105:.0f} {cy+math.sin(a+.1)*80:.0f}" stroke="#1fae47" stroke-width="3.5" opacity=".7"/>')
    o.append(poly([(cx-sx*200,cy-20),(cx-sx*70,cy-178),(cx+sx*150,cy-190),(cx+sx*40,cy-128),(cx-sx*90,cy-92)],'#141118'))
# muzzle, mouth wide open
mz=tuft(960,740,350,330,150,390,30,40); o.append(poly(mz,'url(#chk)')); o.append(strokes(960,760,330,300,240,42,'#6f6878',2.4,.5))
o.append('<path d="M640 690 Q960 560 1280 690 Q1330 960 1180 1130 L740 1130 Q590 960 640 690Z" fill="#0b0508"/><path d="M668 706 Q960 590 1252 706 Q1296 950 1160 1120 L760 1120 Q624 950 668 706Z" fill="url(#mth)"/><ellipse cx="960" cy="800" rx="120" ry="95" fill="#050002"/><path d="M930 700 Q960 800 990 700 L984 770 Q960 812 936 770Z" fill="#b02c48"/>')
o.append('<path d="M770 1120 Q760 900 960 880 Q1160 900 1150 1120Z" fill="url(#tng)"/><path d="M960 900 Q952 1010 960 1120" stroke="#a02c46" stroke-width="9" fill="none"/>')
T=lambda x,y,w,h,d:f'<path d="M{x-w} {y} Q{x-w*.2:.0f} {y+d*h*.45:.0f} {x+random.uniform(-6,6):.0f} {y+d*h} Q{x+w*.3:.0f} {y+d*h*.45:.0f} {x+w} {y}Z" fill="#fbf6ec" stroke="#4a3030" stroke-width="4"/><path d="M{x-w*.45:.0f} {y+d*8} Q{x-w*.1:.0f} {y+d*h*.4:.0f} {x} {y+d*h*.78:.0f}" stroke="#d8c9b0" stroke-width="5" fill="none"/>'
arc=lambda x:706-118*(1-((x-960)/292)**2)
for x,w,h in((716,24,58),(778,38,190),(842,22,62),(892,20,50),(938,20,46),(982,20,46),(1028,20,50),(1078,22,62),(1142,38,190),(1204,24,58)): o.append(T(x,int(arc(x)+14),w,h,1))
for x,y,w,h in((716,1010,22,60),(772,1085,34,150),(828,1110,20,54),(1092,1110,20,54),(1148,1085,34,150),(1204,1010,22,60)): o.append(T(x,y,w,h,-1))
for x0,y0,x1,y1 in((800,770,820,940),(1118,780,1096,930),(760,900,784,1000)): o.append(f'<path d="M{x0} {y0} Q{(x0+x1)/2+10} {(y0+y1)/2} {x1} {y1}" stroke="#fff" stroke-width="5" opacity=".45" fill="none"/>')
# nose
o.append('<path d="M862 586 Q960 520 1058 586 Q1050 664 960 690 Q870 664 862 586Z" fill="#0b090d"/><path d="M892 584 Q950 548 1010 574 Q960 566 892 584Z" fill="#8f8a99" opacity=".9"/><ellipse cx="915" cy="632" rx="20" ry="13" fill="#000"/><ellipse cx="1005" cy="632" rx="20" ry="13" fill="#000"/>')
for sx in(-1,1):
    for k in range(4): o.append(f'<path d="M{960+sx*250} {660+k*26} q{sx*210} {-70+k*44} {sx*420} {-90+k*74}" stroke="#d9d3df" stroke-width="4" fill="none" opacity=".75"/>')
    for k in range(3): o.append(f'<path d="M{960+sx*(96+k*4)} {560-k*34} q{sx*54} {-16} {sx*92} {10}" stroke="#15121a" stroke-width="9" fill="none" stroke-linecap="round" opacity=".85"/>')
o.append('</svg>'); open('fox.svg','w').write('\n'.join(o))
