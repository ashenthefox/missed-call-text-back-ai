import java.io.File;
import java.util.*;
/** Stock Beta grass callback under real native block/light readback, diagnostic RNG and manual tick selection only. */
public final class NativeGrassProbe {
 static final int X=8,Y=110,Z=8;
 static class MemoryWorld implements wt {
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}
  public void a(ei i,List p){}public void a(ei i){}public File a(String n){return new File("stock-grass-memory-only",n);}
 }
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static class ScriptedRandom extends Random {
  final int[] bounds,values;int n=0;StringBuilder trace=new StringBuilder();
  ScriptedRandom(int[] b,int[] v){bounds=b;values=v;}
  @Override public int nextInt(int bound){need(n<bounds.length&&bounds[n]==bound&&values[n]>=0&&values[n]<bound,"unexpected stock random request "+bound);if(n>0)trace.append(';');trace.append(bound).append(':').append(values[n]);return values[n++];}
  String result(){need(n==bounds.length,"missing RNG calls");return trace.length()==0?"-":trace.toString();}
 }
 static void run(long seed,String test,int sourceCover,int targetId,int targetCover,int dx,int[] bounds,int[] values,int expectedSource,int expectedTarget,boolean invoke){
  fd w=new fd(new MemoryWorld(),"StockGrassProbe",xa.a(0),seed);need(w.s()==seed&&!w.B&&!w.a&&w.w() instanceof ok,"ordinary world");
  for(int cx=-1;cx<=2;cx++)for(int cz=-1;cz<=2;cz++){lm c=w.c(cx,cz);need(c.j==cx&&c.k==cz,"coords");}
  // High ordinary world bench. No light-array overrides.
  for(int x=X-2;x<=X+2;x++)for(int z=Z-2;z<=Z+2;z++){w.b(x,Y-1,z,1,0);for(int y=Y;y<=Y+2;y++)w.b(x,y,z,0,0);}
  w.b(X,Y,Z,2,0);w.b(X+1,Y,Z,targetId,0);w.b(X,Y+1,Z,sourceCover,0);w.b(X+1,Y+1,Z,targetCover,0);
  int passes=0;while(w.j())need(++passes<2000,"lighting queue convergence");
  int sl=w.n(X,Y+1,Z),tl=w.n(X+1,Y+1,Z),selected=w.a(X+dx,Y,Z),selectedLight=w.n(X+dx,Y+1,Z);
  need(w.a(X,Y,Z)==2&&w.a(X+1,Y,Z)==targetId&&w.a(X,Y+1,Z)==sourceCover&&w.a(X+1,Y+1,Z)==targetCover,"actual native setup");
  if(sourceCover==1)need(sl<4,"shade source light="+sl);
  else need(sl>=9,"bright source light="+sl);
  if(targetCover==1)need(tl<4,"shade target light="+tl);
  else need(tl>=4,"open target light="+tl);
  ScriptedRandom r=new ScriptedRandom(bounds,values);
  System.out.printf("GRASS_BEFORE,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%s,%d,%d,%d%n",seed,test,2,targetId,sourceCover,targetCover,sl,tl,uu.q[sourceCover],uu.q[targetCover],dx,selected,invoke,selectedLight,expectedSource,expectedTarget);
  if(invoke)uu.m[2].a(w,X,Y,Z,r);
  need(w.a(X,Y,Z)==expectedSource&&w.a(X+1,Y,Z)==expectedTarget,"native callback readback mismatch "+test);
  System.out.printf("GRASS_AFTER,%d,%s,%d,%d,%s,%d,%d%n",seed,test,w.a(X,Y,Z),w.a(X+1,Y,Z),r.result(),w.a(X,Y+1,Z),w.a(X+1,Y+1,Z));
 }
 public static void main(String[] args){
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);need(uu.m[2] instanceof wp&&uu.n[2]&&!uu.n[3],"stock grass random tick vs dirt");
  int[] b={3,5,3},hit={2,3,1},miss={0,3,1},none={};
  run(seed,"open_hit",0,3,0,1,b,hit,2,2,true);
  run(seed,"open_rng_miss",0,3,0,-1,b,miss,2,3,true);
  run(seed,"open_non_dirt",0,1,0,1,b,hit,2,1,true);
  run(seed,"covered_target",0,3,1,1,b,hit,2,3,true);
  run(seed,"covered_source_decay",1,3,0,1,new int[]{4},new int[]{0},3,3,true);
  run(seed,"covered_source_rng_survival",1,3,0,1,new int[]{4},new int[]{1},2,3,true);
  run(seed,"bright_no_callback",0,3,0,1,none,none,2,3,false);
  System.out.println("NATIVE_GRASS_PROBE_PASS,"+seed);
 }
}
