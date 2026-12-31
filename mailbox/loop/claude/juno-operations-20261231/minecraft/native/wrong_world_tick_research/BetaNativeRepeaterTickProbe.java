import java.io.File;
import java.lang.reflect.Field;
import java.util.*;
/** Actual Beta1.7.3 ordinary repeater/lever callbacks and native scheduled-tick processing; no player, client, render or user world. */
public class BetaNativeRepeaterTickProbe {
 static class Memory implements wt {
  public ei c(){return null;} public void b(){} public bf a(xa d){return null;}
  public void a(ei i,List p){} public void a(ei i){} public File a(String n){return new File("memory-only",n);}
 }
 static final int X=8,Y=110,Z=8,LZ=9;
 static final long BASE=1000;
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static Object field(Object o,Class<?> type,String n)throws Exception{Field f=type.getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 static class State {
  final fd w;final ok p;final TreeSet<qy> scheduled;final Set<qy> dedup;final Set<Integer> unload;
  @SuppressWarnings("unchecked") State(long seed,int delaySetting)throws Exception{
   w=new fd(new Memory(),"OrdinaryTickDiagnostic",xa.a(0),seed);p=(ok)w.w();need(!w.B&&!w.a,"stock ordinary world non-client and non-immediate");
   scheduled=(TreeSet<qy>)field(w,fd.class,"E");dedup=(Set<qy>)field(w,fd.class,"F");unload=(Set<Integer>)field(p,ok.class,"a");
   for(int cx=-1;cx<=2;cx++)for(int cz=-1;cz<=2;cz++){lm c=w.c(cx,cz);need(c.j==cx&&c.k==cz,"native provider origin");}
   w.a(BASE);
   // Native terrain population can schedule thousands of old events; settle only already-due backlog before bench.
   int settle=0;while(!scheduled.isEmpty()&&scheduled.first().e<=BASE){w.a(false);need(++settle<=1000,"initial native schedule backlog did not settle");}
   System.out.printf("SETTLE_ROW,%d,%d,%d,%d%n",seed,delaySetting,settle,scheduled.size());
   // Disposable high-altitude ordinary-world bench, native block setters and neighbors; no player/world save.
   for(int x=X-1;x<=X+1;x++)for(int z=Z-1;z<=LZ+1;z++){w.b(x,Y-1,z,1,0);w.b(x,Y,z,0,0);}
   w.b(X,Y,LZ,69,5);w.b(X,Y,Z,93,delaySetting<<2);
   need(w.a(X,Y,LZ)==69&&w.e(X,Y,LZ)==5&&w.a(X,Y,Z)==93&&w.e(X,Y,Z)==delaySetting<<2,"bench setup");
   need(ready()&&target().isEmpty(),"setup unexpected scheduled target");
  }
  boolean ready(){return w.a(X-8,Y-8,Z-8,X+8,Y+8,Z+8);}
  List<qy> target(){List<qy> q=new ArrayList<>();for(qy e:scheduled)if(e.a==X&&e.b==Y&&e.c==Z)q.add(e);need(scheduled.size()==dedup.size(),"native scheduler structures disagree");return q;}
  String pending(){List<qy> q=target();if(q.isEmpty())return "-";StringBuilder b=new StringBuilder();for(qy e:q){if(b.length()>0)b.append(';');b.append(e.d).append(':').append(e.e-BASE);}return b.toString();}
  int id(){return w.a(X,Y,Z);} int lever(){return w.e(X,Y,LZ)&8;}
  boolean input(){return w.k(X,Y,LZ,3);}
  boolean output(){int id=id();return id==93||id==94?uu.m[id].c((xp)w,X,Y,Z,3):false;}
  void clock(int t){w.a(BASE+t);need(w.t()==BASE+t,"native world time");}
  void process(int t){clock(t);w.a(false);}
  void toggle(){need(uu.m[69].a(w,X,Y,LZ,(gs)null),"native lever callback failed");}
  void evictDiagonal()throws Exception{int k=yy.a(1,1);need(p.a(1,1)&&unload.add(k),"known diagonal queue");p.a();need(!p.a(1,1)&&p.a(0,0)&&!ready(),"native diagonal eviction");}
  void log(long seed,String scenario,int d,int t,String event){need(w.t()==BASE+t,"logged native clock mismatch");System.out.printf("TICK_ROW,%d,%s,%d,%d,%s,%d,%d,%s,%s,%s,%s,%s%n",seed,scenario,d,t,event,lever(),id(),input(),output(),ready(),p.a(1,1),pending());}
 }
 static void pulse(long seed,int setting,String scenario)throws Exception{
  State s=new State(seed,setting);int delay=(setting+1)*2;s.log(seed,scenario,delay,0,"setup");
  s.toggle();need(s.input()&&s.lever()==8&&s.id()==93&&s.pending().equals("93:"+delay),"native neighbor scheduled off repeater");
  s.log(seed,scenario,delay,0,"lever_on");
  for(int t=1;t<=2*delay+1;t++){
   s.clock(t);
   if(t==1&&scenario.equals("short_input")){s.toggle();need(!s.input()&&s.lever()==0&&s.pending().equals("93:"+delay),"early off preserves scheduled event");s.log(seed,scenario,delay,t,"lever_off_before_due");}
   s.process(t);s.log(seed,scenario,delay,t,"after_scheduled_processing");
   if(scenario.equals("short_input"))need(s.id()==(t>=delay&&t<2*delay?94:93),"short pulse timing at "+t);
   else need(s.id()==(t>=delay?94:93),"held pulse timing at "+t);
  }
  need(s.target().isEmpty(),"unexpected target schedule at completion");
 }
 static void never(long seed,int setting)throws Exception{State s=new State(seed,setting);int d=(setting+1)*2;for(int t=0;t<=2*d+1;t++){s.process(t);need(s.id()==93&&!s.input()&&s.target().isEmpty(),"never-pressed changed");s.log(seed,"never_pressed",d,t,"after_scheduled_processing");}}
 static void replacement(long seed)throws Exception{State s=new State(seed,3);int d=8;s.toggle();need(s.pending().equals("93:8"),"replacement schedule");s.log(seed,"replaced_before_due",d,0,"lever_on");s.clock(1);s.w.b(X,Y,Z,1,0);need(s.id()==1&&s.pending().equals("93:8"),"replacement retains old schedule");s.log(seed,"replaced_before_due",d,1,"stone_replacement");s.process(8);need(s.id()==1&&s.target().isEmpty(),"old ID scheduled event not skipped");s.log(seed,"replaced_before_due",d,8,"after_scheduled_processing");}
 static void missingAtExecution(long seed)throws Exception{State s=new State(seed,3);int d=8;s.toggle();need(s.pending().equals("93:8"),"missing execution schedule");s.log(seed,"diagonal_unloaded_at_due",d,0,"lever_on");s.clock(1);s.toggle();need(s.pending().equals("93:8")&&!s.input(),"early lever off");s.log(seed,"diagonal_unloaded_at_due",d,1,"lever_off_before_due");s.evictDiagonal();s.log(seed,"diagonal_unloaded_at_due",d,1,"explicit_diagnostic_native_eviction");s.process(8);s.log(seed,"diagonal_unloaded_at_due",d,8,"after_scheduled_processing");need(!s.ready()&&s.id()==93&&s.target().isEmpty(),"missing loaded neighbor did not skip");s.clock(9);lm reloaded=s.w.c(1,1);need(reloaded.j==1&&reloaded.k==1&&s.ready(),"diagonal reload");s.log(seed,"diagonal_unloaded_at_due",d,9,"diagnostic_reload");s.process(16);need(s.id()==93&&s.target().isEmpty(),"old schedule restored unexpectedly");s.log(seed,"diagonal_unloaded_at_due",d,16,"after_scheduled_processing");}
 static void missingAtSchedule(long seed)throws Exception{State s=new State(seed,3);int d=8;s.evictDiagonal();need(!s.ready(),"missing schedule gate");s.w.c(X,Y,Z,93,d);need(!s.ready()&&s.target().isEmpty(),"missing gate still queued event");s.log(seed,"diagonal_unloaded_at_schedule",d,0,"direct_native_schedule_attempt_no_input");s.w.c(1,1);s.process(8);need(s.id()==93&&s.target().isEmpty(),"absent schedule produced output later");s.log(seed,"diagonal_unloaded_at_schedule",d,8,"after_reload_and_scheduled_processing");}
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);need(uu.m[93] instanceof wo&&uu.m[94] instanceof wo&&!uu.n[93]&&!uu.n[94],"repeater exact native class/random flags");
  for(int d=0;d<4;d++){pulse(seed,d,"short_input");pulse(seed,d,"held_input");never(seed,d);}
  replacement(seed);missingAtExecution(seed);missingAtSchedule(seed);
 }
}
