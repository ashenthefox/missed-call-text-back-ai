import sys,time,os
os.environ['DISPLAY']=':7'
from Xlib import display,X,XK; from Xlib.ext import xtest
d=display.Display(':7')
def kc(k): return d.keysym_to_keycode(XK.string_to_keysym(k))
def key(k,t=.06): c=kc(k); xtest.fake_input(d,X.KeyPress,c); d.sync(); time.sleep(t); xtest.fake_input(d,X.KeyRelease,c); d.sync()
S={' ':'space','/':'slash','_':'underscore','-':'minus','.':'period',',':'comma','@':'at','[':'bracketleft',']':'bracketright','=':'equal',':':'colon','"':'quotedbl','{':'braceleft','}':'braceright','~':'asciitilde','#':'numbersign','!':'exclam'}
def typ(s):
    for ch in s:
        ks=S.get(ch,ch); c=kc(ks); sh=d.keycode_to_keysym(c,0)!=XK.string_to_keysym(ks)
        if sh: xtest.fake_input(d,X.KeyPress,kc('Shift_L'))
        xtest.fake_input(d,X.KeyPress,c); xtest.fake_input(d,X.KeyRelease,c)
        if sh: xtest.fake_input(d,X.KeyRelease,kc('Shift_L'))
        d.sync(); time.sleep(.02)
def click(x,y,b=1): xtest.fake_input(d,X.MotionNotify,x=x,y=y); d.sync(); time.sleep(.15); xtest.fake_input(d,X.ButtonPress,b); d.sync(); time.sleep(.08); xtest.fake_input(d,X.ButtonRelease,b); d.sync()
def cmd(s): key('t',.05); time.sleep(.5); typ(s); time.sleep(.25); key('Return')
if __name__=='__main__':
    a=sys.argv[1:]
    while a:
        o=a.pop(0)
        if o=='key': key(a.pop(0))
        elif o=='hold': k=a.pop(0); key(k,float(a.pop(0)))
        elif o=='cmd': cmd(a.pop(0))
        elif o=='click': click(int(a.pop(0)),int(a.pop(0)))
        elif o=='sleep': time.sleep(float(a.pop(0)))
        elif o=='shot': os.system(f'ffmpeg -v error -y -f x11grab -video_size 1280x720 -i :7 -frames:v 1 {a.pop(0)}')
