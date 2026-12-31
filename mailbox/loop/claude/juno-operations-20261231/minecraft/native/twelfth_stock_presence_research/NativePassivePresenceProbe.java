import java.io.File;
import java.util.*;
/** Actual stock Beta1.7.3 passive native cow entity, bounded queries and stock sound callback dispatch. No audio playback, player, ticking, harm or client. */
public final class NativePassivePresenceProbe {
 static final double X=8.5,Y=110,Z=8.5;
 static class MemoryWorld implements wt{
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}
  public void a(ei i,List p){}public void a(ei i){}public File a(String n){return new File("stock-presence-memory-only",n);}
 }
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static class Listener implements pm{
  final List<String> payloads=new ArrayList<>();int added=0;
  public void a(int x,int y,int z){}
  public void b(int x,int y,int z,int x2,int y2,int z2){}
  public void a(String key,double x,double y,double z,float volume,float pitch){
   payloads.add(String.format(Locale.ROOT,"%s,%.6f,%.6f,%.6f,%.2f,%.2f",key,x,y,z,volume,pitch));
  }
  public void a(String k,double x,double y,double z,double a,double b,double c){}
  public void a(sn e){added++;}
  public void b(sn e){throw new IllegalStateException("unexpected entity removal");}
  public void e(){}
  public void a(String s,int x,int y,int z){}
  public void a(int x,int y,int z,ow o){}
  public void a(gs p,int x,int y,int z,int a,int b){}
 }
 static eq box(double x,double y,double z,double xx,double yy,double zz){return eq.a(x,y,z,xx,yy,zz);}
 static void query(long seed,String phase,String tag,fd w,bx cow,eq q,int anyExpected,int cowExpected,boolean exclude){
  List a=w.b(exclude?cow:(sn)null,q);int any=a.size();boolean anyCow=a.contains(cow);
  List c=w.a(bx.class,q);int cows=c.size();boolean cowFound=c.contains(cow);
  int sheep=w.a(dl.class,q).size(),players=w.a(gs.class,q).size();
  need(any==anyExpected&&cows==cowExpected&&sheep==0&&players==0&&w.d.isEmpty()&&anyCow==(anyExpected==1)&&cowFound==(cowExpected==1),"native query result "+tag);
  System.out.printf(Locale.ROOT,"PRESENCE_QUERY,%d,%s,%s,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%s,%d,%d,%d,%d,%d,%s,%s%n",seed,phase,tag,q.a,q.b,q.c,q.d,q.e,q.f,exclude,any,cows,sheep,players,w.b.size(),anyCow,cowFound);
 }
 static void emit(long seed,String phase,fd w,bx cow,Listener l,boolean entityOverload){
  int old=l.payloads.size();
  // Explicit test-only native dispatch key. No sound asset requested or played, no natural vocalization claim.
  if(entityOverload)w.a(cow,"fixture.presence_marker",1f,1f);
  else w.a(cow.aM,cow.aN-(double)cow.bf,cow.aO,"fixture.presence_marker",1f,1f);
  need(l.payloads.size()==old+1&&w.d.isEmpty(),"native sound listener dispatch");
  System.out.printf("PRESENCE_EVENT,%d,%s,%s,%d,%d,%s%n",seed,phase,entityOverload?"ENTITY_OVERLOAD":"COORDINATE_OVERLOAD",w.b.size(),l.added,l.payloads.get(old));
 }
 public static void main(String[] args){
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);fd w=new fd(new MemoryWorld(),"StockPresenceProbe",xa.a(0),seed);
  need(w.s()==seed&&!w.B&&!w.a&&w.w() instanceof ok,"ordinary world");
  for(int cx=-1;cx<=3;cx++)for(int cz=-1;cz<=1;cz++){lm c=w.c(cx,cz);need(c.j==cx&&c.k==cz,"native provider coords");}
  Listener listener=new Listener();w.a(listener);
  bx cow=new bx(w);cow.e(X,Y,Z);
  need(!cow.be&&w.b.isEmpty()&&w.d.isEmpty()&&w.i(8,110,8)&&w.i(40,110,8),"native unregistered entity / both tested chunks loaded");
  eq b=cow.aW;need(b.a<X&&b.d>X&&b.b<=Y&&b.e>Y&&b.c<Z&&b.f>Z,"native cow bounding box");
  System.out.printf(Locale.ROOT,"PRESENCE_ENTITY,%d,%s,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f%n",seed,jc.b(cow),cow.aD,cow.aM,cow.aN,cow.aO,b.a,b.b,b.c,b.d,b.e,b.f);
  eq near=box(7,109,7,10,113,10),far=box(39,109,7,42,113,10);
  query(seed,"unregistered","near",w,cow,near,0,0,false);
  query(seed,"unregistered","matched_far",w,cow,far,0,0,false);
  emit(seed,"unregistered_coordinate",w,cow,listener,false);
  emit(seed,"unregistered_native_entity_overload",w,cow,listener,true);
  need(w.b(cow)&&w.b.size()==1&&w.b.contains(cow)&&w.d.isEmpty()&&listener.added==1,"actual native chunk insertion");
  query(seed,"registered","near",w,cow,near,1,1,false);
  query(seed,"registered","matched_far",w,cow,far,0,0,false);
  query(seed,"registered","broad",w,cow,box(7,109,7,42,113,10),1,1,false);
  query(seed,"registered","exclude_self",w,cow,near,0,1,true);
  query(seed,"registered","x_exact_touch",w,cow,box(b.d,b.b,b.c,b.d+1,b.e,b.f),0,0,false);
  query(seed,"registered","x_overlap_0_01",w,cow,box(b.d-.01,b.b,b.c,b.d+1,b.e,b.f),1,1,false);
  query(seed,"registered","y_exact_touch",w,cow,box(b.a,b.e,b.c,b.d,b.e+1,b.f),0,0,false);
  query(seed,"registered","y_overlap_0_01",w,cow,box(b.a,b.e-.01,b.c,b.d,b.e+1,b.f),1,1,false);
  emit(seed,"registered_native_entity_overload",w,cow,listener,true);
  emit(seed,"registered_coordinate",w,cow,listener,false);
  need(new HashSet<String>(listener.payloads).size()==1,"three dispatch conditions share exact payload");
  need(!cow.be&&w.b.size()==1&&w.d.isEmpty(),"no animal harm, no player");
  System.out.println("NATIVE_PASSIVE_PRESENCE_PROBE_PASS,"+seed);
 }
}
