import java.io.File;
import java.util.*;
/** Actual stock Beta1.7.3 block/light/ray query, not a player traversal or game client. */
public final class NativeVerticalQueryProbe{
 static final int Z=8;
 static class MemoryWorld implements wt{
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}
  public void a(ei i,List p){}public void a(ei i){}public File a(String n){return new File("stock-void-query-memory-only",n);}
 }
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static void row(long seed,String column,fd w,int x,int y){
  int id=w.a(x,y,Z),meta=w.e(x,y,Z),natural=w.n(x,y,Z),rawSky=w.a(eb.a,x,y,Z),rawBlock=w.a(eb.b,x,y,Z);
  boolean air=w.d(x,y,Z),materialAir=w.f(x,y,Z)==ln.a,valid=w.i(x,y,Z),sky=w.o(x,y,Z);
  if(y<0||y>=128)need(id==0&&meta==0&&air&&materialAir&&!valid&&sky==(y>=128),"native outside vertical accessor");
  if(y<0)need(natural==0,"below native combined light");
  System.out.printf(Locale.ROOT,"VOID_ROW,%d,%s,%d,%d,%d,%d,%s,%s,%s,%s,%d,%d,%d,%d%n",seed,column,x,y,id,meta,air,materialAir,valid,sky,natural,rawSky,rawBlock,w.d(x,Z));
 }
 static void ray(long seed,String tag,fd w,int x,double y0,double y1,Integer expectedY){
  vf q=w.a(bt.b(x+.5,y0,Z+.5),bt.b(x+.5,y1,Z+.5));
  if(expectedY==null){need(q==null,"expected null ray "+tag);System.out.printf(Locale.ROOT,"VOID_RAY,%d,%s,%d,%.2f,%.2f,NULL,-,-,-,-,-,-%n",seed,tag,x,y0,y1);}
  else{need(q!=null&&q.b==x&&q.c==expectedY&&q.d==Z,"expected boundary block hit "+tag);System.out.printf(Locale.ROOT,"VOID_RAY,%d,%s,%d,%.2f,%.2f,HIT,%d,%d,%d,%d,%.2f,%d%n",seed,tag,x,y0,y1,q.b,q.c,q.d,q.e,q.f.b,w.a(q.b,q.c,q.d));}
 }
 public static void main(String[] args){
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);fd w=new fd(new MemoryWorld(),"StockVerticalQueryProbe",xa.a(0),seed);
  need(w.s()==seed&&!w.B&&!w.a&&w.w() instanceof ok,"ordinary native world flags");
  for(int cx=-1;cx<=4;cx++)for(int cz=-1;cz<=1;cz++){lm c=w.c(cx,cz);need(c.j==cx&&c.k==cz,"native provider coords");}
  for(int x:new int[]{8,24,40})for(int y=0;y<=3;y++)w.b(x,y,Z,0,0);
  for(int x:new int[]{8,24,40})for(int y=125;y<=127;y++)w.b(x,y,Z,0,0);
  w.b(8,0,Z,89,0);w.b(24,0,Z,1,0);w.b(24,127,Z,89,0); // actual stock glowstone/stone controls
  int passes=0;while(w.j())need(++passes<4000,"native lighting queue convergence");
  need(w.a(8,0,Z)==89&&w.a(24,0,Z)==1&&w.a(40,0,Z)==0&&w.a(24,127,Z)==89,"native setup");
  need(w.a(eb.b,8,0,Z)==15&&w.a(eb.b,8,-1,Z)==15&&w.n(8,-1,Z)==0,"below stock clamp distinction");
  need(w.a(eb.b,24,127,Z)==15&&w.a(eb.b,24,128,Z)==15,"above stock clamp distinction");
  for(int x:new int[]{8,24,40}){
   for(int y:new int[]{-64,-2,-1,0,1,2,126,127,128,129,256})row(seed,x==8?"BOTTOM_GLOW":x==24?"TOP_GLOW_BOTTOM_STONE":"OPEN_SHAFT",w,x,y);
   int bot=w.a(x,0,Z),top=w.a(x,127,Z);
   boolean below=w.b(x,-1,Z,89,0),above=w.b(x,128,Z,89,0);
   need(!below&&!above&&w.a(x,-1,Z)==0&&w.a(x,128,Z)==0&&w.a(x,0,Z)==bot&&w.a(x,127,Z)==top,"out of range writes rejected");
   System.out.printf("VOID_WRITE_GUARD,%d,%d,%s,%s,%d,%d%n",seed,x,below,above,bot,top);
   ray(seed,"below_only",w,x,-.25,-2.75,null);
   ray(seed,"above_only",w,x,128.25,131.75,null);
   ray(seed,"down_cross_bottom",w,x,2.75,-2.75,bot==0?null:0);
   ray(seed,"up_cross_bottom",w,x,-2.75,2.75,bot==0?null:0);
   ray(seed,"down_cross_top",w,x,130.75,125.75,top==0?null:127);
  }
  System.out.println("NATIVE_VERTICAL_QUERY_PROBE_PASS,"+seed);
 }
}
