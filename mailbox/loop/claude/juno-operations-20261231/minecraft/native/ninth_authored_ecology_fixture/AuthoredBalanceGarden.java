import java.io.File;
import java.util.*;
/** Fictional authored cross-plot rule, separated from stock local grass callback and actual native marker readback. */
public final class AuthoredBalanceGarden {
 static final int Y=110,BASE=1000;
 static final int SX=8,DX=40,Z1=8,Z2=40;
 static class MemoryWorld implements wt {
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}
  public void a(ei i,List p){}public void a(ei i){}public File a(String n){return new File("authored-garden-memory-only",n);}
 }
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static class LocalRandom extends Random {
  int n=0; public int nextInt(int bound){int[] b={3,5,3},v={2,3,1};need(n<3&&bound==b[n],"stock RNG");return v[n++];}
 }
 static class Fixture {
  final long seed;final fd w;final Set<String> seen=new HashSet<>();int seq=0,clock=0,transitions=0;boolean acceptedShade=false;
  Fixture(long seed){
   this.seed=seed;w=new fd(new MemoryWorld(),"AUTHORED_BalanceGarden",xa.a(0),seed);
   need(w.s()==seed&&!w.B&&!w.a&&w.w() instanceof ok,"native world flags");
   for(int cx=-1;cx<=3;cx++)for(int cz=-1;cz<=3;cz++){lm c=w.c(cx,cz);need(c.j==cx&&c.k==cz,"coords");}
   w.a((long)BASE);
   for(int x:new int[]{SX,DX})for(int z:new int[]{Z1,Z2})for(int xx=x-2;xx<=x+2;xx++)for(int zz=z-2;zz<=z+2;zz++){w.b(xx,Y-1,zz,1,0);for(int yy=Y;yy<=Y+2;yy++)w.b(xx,yy,zz,0,0);}
   for(int z:new int[]{Z1,Z2}){
    w.b(SX,Y,z,3,0); // shade-marker source is dirt, no random grass tick here
    w.b(DX,Y,z,35,5); // display signal only, not a plant or natural growth
    w.b(DX,Y,z+1,2,0);w.b(DX+1,Y,z+1,3,0); // independent stock local grass/dirt pair
   }
   settle();check();row("STOCK_MATCHED_PLOTS_AND_AUTHORED_INITIAL_STATE","-",0,"setup",5);
  }
  void settle(){int n=0;while(w.j())need(++n<2000,"native light queue convergence");}
  int cover(int z){return w.a(SX,Y+1,z);} int light(int z){return w.n(SX,Y+1,z);}
  int display(int z){need(w.a(DX,Y,z)==35,"display native wool");return w.e(DX,Y,z);}
  int local(int z){return w.a(DX+1,Y,z+1);}
  int displayLight(int z){return w.n(DX,Y+1,z);}
  void check(){need((cover(Z1)==1&&light(Z1)==0)||(cover(Z1)==0&&light(Z1)==15),"marked source native light");need((cover(Z2)==1&&light(Z2)==0)||(cover(Z2)==0&&light(Z2)==15),"unmarked source native light");need(display(Z1)==(acceptedShade?7:5)&&display(Z2)==5,"paired authored and untouched display");need(displayLight(Z1)==15&&displayLight(Z2)==15&&w.a(DX,Y,Z1+1)==2&&w.a(DX,Y,Z2+1)==2&&local(Z1)==local(Z2),"matched distant local native condition");}
  void row(String phase,String event,int zone,String reason,int expect){
   System.out.printf(Locale.ROOT,"GARDEN_ROW,%d,AUTHORED_FICTION_FIXTURE,%d,%d,%d,%s,%s,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%s%n",seed,seq++,clock,w.t(),phase,event,zone,reason,expect,transitions,cover(Z1),light(Z1),cover(Z2),light(Z2),display(Z1),display(Z2),displayLight(Z1),displayLight(Z2),local(Z1),local(Z2),acceptedShade);
  }
  void tick(){
   w.a((long)BASE+(++clock));
   for(int z:new int[]{Z1,Z2}){LocalRandom r=new LocalRandom();uu.m[2].a(w,DX,Y,z+1,r);need(r.n==3,"paired manual stock callbacks");}
   check();row("PAIRED_MANUAL_LOCAL_STOCK_GRASS_CALLBACKS","-",0,"no_authored_callback",display(Z1));
  }
  void shade(int zone,boolean value){
   int z=zone==1?Z1:Z2;need(cover(z)!=(value?1:0),"source change");
   w.b(SX,Y+1,z,value?1:0,0);settle();check();
   row("DIAGNOSTIC_NATIVE_SOURCE_MARKER_CHANGED","-",zone,value?"shade":"open",display(Z1));
  }
  void apply(String event,int zone){
   boolean shaded=cover(Z1)==1&&light(Z1)==0;
   String reason;boolean move=false;
   if(seen.contains(event))reason="duplicate_event";
   else if(zone!=1)reason="unmarked_plot_or_unrelated_action";
   else if(shaded==acceptedShade)reason="unchanged_marked_state";
   else {reason="marked_native_shade_changed";move=true;}
   int target=move?(shaded?7:5):display(Z1);
   row("PREDICTION_BEFORE_AUTHORED_CALLBACK",event,zone,reason,target);
   if(move){need(seen.add(event),"fresh event");acceptedShade=shaded;transitions++;w.b(DX,Y,Z1,35,target);row("AUTHORED_EXPLICIT_NATIVE_DISPLAY_WRITE",event,zone,reason,target);}
   check();row("OBSERVED_NATIVE_PLOT_READBACK",event,zone,reason,target);
  }
  void view(){check();row("VIEW_ONLY_READBACK","-",0,"no_authored_callback",display(Z1));}
  void done(){check();need(transitions==2&&!acceptedShade&&clock==5&&local(Z1)==2&&local(Z2)==2,"terminal");row("FIXTURE_COMPLETE","-",0,"complete",5);}
 }
 public static void main(String[] args){
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);need(uu.m[2] instanceof wp&&uu.n[2]&&!uu.n[35],"native callbacks and inert display");
  Fixture f=new Fixture(seed);
  f.tick();f.apply("initial_no_change",1);
  f.shade(2,true);f.tick();f.apply("unmarked_shade",2);f.apply("unrelated",0);
  f.shade(1,true);f.tick();f.view();f.apply("event1",1);f.apply("event1",1);
  f.apply("distinct_same_state",1);f.shade(2,false);f.tick();f.apply("unmarked_open",2);
  f.shade(1,false);f.tick();f.view();f.apply("event2",1);f.apply("event2",1);
  f.done();System.out.println("AUTHORED_GARDEN_FIXTURE_PASS,"+seed);
 }
}
