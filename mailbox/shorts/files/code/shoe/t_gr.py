import sys; sys.path.insert(0,"/home/claude/shoe"); from world import *; from foxv4 import Fox,TOPZ; from goatlib import *
exec(open("/home/claude/shoe/rimfn.py").read())
s=setup(1700,800,6,exposure=.2); night_world(k=1.); snowground()
def P(n,h,x,y=0,by="z"): Prop(n,h,by).add((x,y,0))
P("oak-dining-table",2.6,-4.6,1.5,"max"); fx=Fox((-4.6,-.2,0)); fx.pose(1); Prop("new-year-party-hat",.42).add((0,.02,TOPZ-.03),parent=fx.neck); P("low-poly-wooden-chair",1.5,-2.6); P("town-clock-tower",4.2,-1.2,2.); P("bunch-of-green-grapes",.8,-1.4,-.6); P("low-poly-dump-truck",2.4,.9,.8,"max"); P("cartoon-farmer-character",1.6,2.6); P("hard-shell-rolling-suitcase",1.2,3.7); P("red-heart-shape",.6,4.6)
for i,n in enumerate(("red-apple","tangerine","whole-watermelon","cantaloupe-melon","honeydew-melon","brown-coconut","orange-persimmon","purple-mangosteen","purple-plum","pomelo","fuzzy-kiwi-fruit","pink-dragon-fruit")): P(n,.42,-3.3+.62*i,-1.6)
rim(1.4); light("AREA",(-2.5,-6,4.6),1300,(1.,.85,.66),2.4,(0,0,1)); s.camera=camera((0,-11.4,2.4),(0,0,1.25),42); s.render.filepath="/home/claude/shoe/g1.jpg"; bpy.ops.render.render(write_still=True)
