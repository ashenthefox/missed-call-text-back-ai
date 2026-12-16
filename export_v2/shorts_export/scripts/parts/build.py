t=open('../short_tyre.py').read().split('\n')
head=t[38:47]; helpers=t[52:113]; tail1=t[281:295]; tail2=t[309:]
fl_can='floor = z.ground(z.ph_tex("brushed_concrete_03"), size=700, tile=105)\n'; fl_cit='\n'.join(t[47:52])+'\n'
for nm, vo, fl in (("can","can",fl_can),("cit","citicorp",fl_cit)):
    h=open(f'{nm}_head.py').read(); b=open(f'{nm}_body.py').read(); c=open(f'{nm}_cams.py').read()
    open(f'../short_{vo}.py','w').write('\n'.join([h,'\n'.join(head),fl,'\n'.join(helpers),b,'\n'.join(tail1),c,'\n'.join(tail2)]))
print("built")
