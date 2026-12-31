import java.io.File;
import java.util.*;
/** Explicitly authored fictional finite state rule. Native Beta block reads and lever callbacks only. */
public final class AuthoredRouteFixture {
 static final String[] N={"ENTRY","WEST","EAST","DEPOT"};
 static final int[] X={4,4,12,12}, Z={4,12,4,12};
 static final int[][] TABLE={{1,2},{3,0},{0,3},{1,2}};
 static final int Y=110,BASE=1000;
 static class MemoryWorld implements wt {
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}
  public void a(ei i,List p){}public void a(ei i){}public File a(String n){return new File("authored-route-memory-only",n);}
 }
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static class Fixture {
  final long seed; final String scenario; final fd w; final Set<String> seen=new HashSet<>();
  int now=0,current=0,count=0,seq=0;
  Fixture(long seed,String scenario)throws Exception{
   this.seed=seed;this.scenario=scenario;
   w=new fd(new MemoryWorld(),"AUTHORED_RouteFixture",xa.a(0),seed);
   need(w.s()==seed&&!w.B&&!w.a&&w.w() instanceof ok,"ordinary world flags");
   for(int cx=-1;cx<=2;cx++)for(int cz=-1;cz<=2;cz++){lm c=w.c(cx,cz);need(c.j==cx&&c.k==cz,"provider coords");}
   w.a((long)BASE); for(int i=0;i<50;i++)w.a(false);w.a((long)BASE);
   for(int n=0;n<4;n++){
    for(int dx=-1;dx<=1;dx++){w.b(X[n]+dx,Y-1,Z[n],1,0);w.b(X[n]+dx,Y,Z[n],0,0);}
    w.b(X[n],Y,Z[n],35,n==0?5:7);
    for(int dx:new int[]{-1,1})w.b(X[n]+dx,Y,Z[n],69,5);
   }
   check(0);row("STOCK_MATCHED_SETUP","-",0,"NONE","-",0,0,"setup");
  }
  String snap(){StringBuilder s=new StringBuilder();for(int i=0;i<4;i++){if(i>0)s.append(';');s.append(w.a(X[i],Y,Z[i])).append(':').append(w.e(X[i],Y,Z[i]));}return s.toString();}
  String levers(){StringBuilder s=new StringBuilder();for(int i=0;i<4;i++)for(int d:new int[]{-1,1}){if(s.length()>0)s.append(';');s.append(w.a(X[i]+d,Y,Z[i])).append(':').append(w.e(X[i]+d,Y,Z[i]));}return s.toString();}
  void check(int expected){need(w.t()==BASE+now,"clock");for(int n=0;n<4;n++){need(w.a(X[n],Y,Z[n])==35&&w.e(X[n],Y,Z[n])==(expected==n?5:7),"native marker mismatch "+n);for(int d:new int[]{-1,1}){int id=w.a(X[n]+d,Y,Z[n]),m=w.e(X[n]+d,Y,Z[n]);need(id==69&&(m==5||m==13),"native lever state");}}}
  void row(String type,String event,int node,String action,String input,int before,int predicted,String reason){
   System.out.printf(Locale.ROOT,"ROUTE_ROW,%d,%s,AUTHORED_FICTION_FIXTURE,%d,%d,%d,%s,%s,%s,%s,%s,%s,%s,%s,%d,%s,%s%n",seed,scenario,seq++,now,w.t(),type,event,N[node],action,input,N[before],N[predicted],N[current],count,snap(),levers());
   System.out.printf("ROUTE_REASON,%d,%s,%d,%s%n",seed,scenario,seq-1,reason);
  }
  void clock(int target){need(target>=now,"monotonic time");while(now<target){w.a((long)BASE+(++now));w.a(false);check(current);}row("STOCK_CLOCK_ONLY_READBACK","-",current,"NONE","-",current,current,"no_controller_event");}
  boolean leverOn(int node,int d){return (w.e(X[node]+(d==0?-1:1),Y,Z[node])&8)!=0;}
  void toggle(int node,int d){need(uu.m[69].a(w,X[node]+(d==0?-1:1),Y,Z[node],(gs)null),"native lever callback");check(current);}
  void stage(int node,int d){need(!leverOn(node,d),"already staged");toggle(node,d);need(leverOn(node,d),"native input on");row("STOCK_NATIVE_LEVER_STAGED_NO_CONTROLLER","-",node,d==0?"LEFT":"RIGHT","ON",current,current,"native_callback_only");}
  void release(int node,int d){need(leverOn(node,d),"not staged");toggle(node,d);need(!leverOn(node,d),"native input off");row("STOCK_NATIVE_LEVER_RELEASED","-",node,d==0?"LEFT":"RIGHT","OFF",current,current,"native_callback_only");}
  void apply(String event,int node,String action){
   int from=current,d=action.equals("LEFT")?0:action.equals("RIGHT")?1:-1;
   boolean powered=d>=0&&leverOn(node,d);
   String input=d<0?"UNSUPPORTED":powered?"ON":"OFF";
   String reason;int next=from;
   if(seen.contains(event))reason="duplicate_id";
   else if(node!=from)reason="inactive_node";
   else if(d<0)reason="invalid_action";
   else if(!powered)reason="unpowered_input";
   else {reason="valid_fresh_input";next=TABLE[from][d];}
   row("PREDICTION_BEFORE_AUTHORED_CONTROLLER",event,node,action,input,from,next,reason);
   if(reason.equals("valid_fresh_input")){
    need(seen.add(event),"event consumed prior");count++;
    // Only explicit authored transition. Not a stock property or native participant.
    w.b(X[from],Y,Z[from],35,7);w.b(X[next],Y,Z[next],35,5);current=next;
    row("AUTHORED_EXPLICIT_NATIVE_MARKER_WRITE",event,node,action,input,from,next,reason);
   }
   check(next);
   row("OBSERVED_NATIVE_READBACK",event,node,action,input,from,next,reason);
  }
  void view(){check(current);row("VIEW_ONLY_READBACK","-",current,"NONE","-",current,current,"no_controller_event");}
  void done(int expected,int writes){check(expected);need(current==expected&&count==writes,"terminal");row("FIXTURE_COMPLETE","-",current,"NONE","-",current,current,"complete");}
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);need(uu.m[35]!=null&&!uu.n[35]&&uu.m[69]!=null,"stock wool marker/lever condition");
  Fixture a=new Fixture(seed,"left_action"),b=new Fixture(seed,"left_wait"),c=new Fixture(seed,"right_action"),d=new Fixture(seed,"right_wait");
  for(Fixture f:new Fixture[]{a,b,c,d})f.clock(20);
  a.stage(0,0);a.apply("event1",0,"LEFT");a.release(0,0);
  c.stage(0,1);c.apply("event1",0,"RIGHT");c.release(0,1);b.view();d.view();
  a.clock(21);a.stage(1,1);a.apply("event1",1,"RIGHT");a.release(1,1);
  a.clock(22);a.stage(2,0);a.apply("invalid_node",2,"LEFT");a.release(2,0);
  a.clock(23);a.apply("invalid_action",1,"UP");a.apply("no_input",1,"LEFT");a.view();
  a.clock(24);a.stage(1,0);a.apply("event2",1,"LEFT");a.release(1,0);a.done(3,2);
  c.clock(21);c.stage(2,0);c.apply("event2",2,"LEFT");c.release(2,0);c.done(0,2);
  b.clock(24);b.done(0,0);d.clock(21);d.done(0,0);
  System.out.println("AUTHORED_ROUTE_FIXTURE_PASS,"+seed+",4");
 }
}
