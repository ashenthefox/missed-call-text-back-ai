import java.io.File;
import java.lang.reflect.Field;
import java.util.*;
/**
 * AUTHORED FICTION FIXTURE. Explicit story controller injects new scheduled events only after
 * a genuinely observed stock Beta scheduled-event discard. Native in-memory APIs; no player,
 * native client, user world, live authentication, EULA, render or gameplay.
 */
public final class AuthoredDiscardedSignalFixture {
 static final int AX=8,BX=12,Y=110,Z=8,LZ=9,DELAY=8;
 static final long BASE=1000;
 static class MemoryWorld implements wt {
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}
  public void a(ei i,List p){}public void a(ei i){}public File a(String n){return new File("authored-disposable-memory-only",n);}
 }
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static Object field(Object o,Class<?> type,String n)throws Exception{Field f=type.getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 static class Pending {
  final int id;final long due;Pending(int id,long due){this.id=id;this.due=due;}
  public String toString(){return id+":"+due;}
 }
 static class Ticket {
  final String id;final int trigger;final int due;
  Ticket(String id,int trigger,int due){this.id=id;this.trigger=trigger;this.due=due;}
 }
 static class Fixture {
  final long seed;final String scenario;final fd w;final ok p;final TreeSet<qy> scheduled;final Set<qy> dedup;final Set<Integer> unload;
  final Controller controller;int now=0,reloadSerial=0,witnessToggles=0,markedToggles=0;
  @SuppressWarnings("unchecked") Fixture(long seed,String scenario)throws Exception{
   this.seed=seed;this.scenario=scenario;
   w=new fd(new MemoryWorld(),"AUTHORED_DiscardedSignalFixture",xa.a(0),seed);need(w.s()==seed&&!w.B&&!w.a&&w.w() instanceof ok,"ordinary world flags");
   p=(ok)w.w();scheduled=(TreeSet<qy>)field(w,fd.class,"E");dedup=(Set<qy>)field(w,fd.class,"F");unload=(Set<Integer>)field(p,ok.class,"a");
   for(int cx=-1;cx<=2;cx++)for(int cz=-1;cz<=2;cz++){lm c=w.c(cx,cz);need(c.j==cx&&c.k==cz,"provider coords");}
   w.a(BASE);int settle=0;while(!scheduled.isEmpty()&&scheduled.first().e<=BASE){w.a(false);need(++settle<=1000,"initial native backlog");}
   // Two disconnected, matching circuits: stone supports, stock lever floor mounted +Z, stock 8-tick repeater facing -Z.
   for(int x=AX-1;x<=BX+1;x++)for(int z=Z-1;z<=LZ+1;z++){w.b(x,Y-1,z,1,0);w.b(x,Y,z,0,0);}
   for(int x:new int[]{AX,BX}){w.b(x,Y,LZ,69,5);w.b(x,Y,Z,93,12);need(w.a(x,Y,LZ)==69&&w.e(x,Y,LZ)==5&&id(x)==93&&w.e(x,Y,Z)==12&&!input(x)&&!output(x)&&pending(x).isEmpty(),"matched setup");}
   need(ready(AX)&&ready(BX)&&p.a(1,1),"matched native readiness");
   controller=new Controller(this);
   System.out.printf("FIXTURE_META,%d,%s,AUTHORED_FICTION_FIXTURE,%d,%d,%d,%d,%d,%d,%d,%d,%d%n",seed,scenario,AX,BX,Y,Z,LZ,DELAY,settle,scheduled.size(),BASE);
   log("STOCK_MATCHED_BENCH_SETUP","-");
  }
  void clock(int t){need(t>=now,"clock cannot go backwards");w.a(BASE+t);now=t;need(w.t()==BASE+t,"actual native clock");}
  int id(int x){return w.a(x,Y,Z);}
  boolean input(int x){return w.k(x,Y,LZ,3);}
  boolean output(int x){int b=id(x);return (b==93||b==94)&&uu.m[b].c((xp)w,x,Y,Z,3);}
  boolean ready(int x){return w.a(x-8,Y-8,Z-8,x+8,Y+8,Z+8);}
  List<Pending> pending(int x){need(scheduled.size()==dedup.size(),"stock queue/dedup disagreement");List<Pending> q=new ArrayList<>();for(qy e:scheduled)if(e.a==x&&e.b==Y&&e.c==Z)q.add(new Pending(e.d,e.e-BASE));return q;}
  String pendingText(int x){List<Pending> q=pending(x);if(q.isEmpty())return "-";StringBuilder s=new StringBuilder();for(Pending e:q){if(s.length()>0)s.append(';');s.append(e);}return s.toString();}
  boolean exactPending(int x,int id,int due){List<Pending> q=pending(x);return q.size()==1&&q.get(0).id==id&&q.get(0).due==due;}
  void log(String event,String relatedTicket){
   need(w.t()==BASE+now,"logged actual native clock mismatch");
   System.out.printf(Locale.ROOT,"FIXTURE_ROW,%d,%s,AUTHORED_FICTION_FIXTURE,%d,%s,%s,%d,%d,%d,%d,%s,%s,%s,%s,%s,%s,%s,%s,%s,%d,%d,%d,%s%n",
    seed,scenario,now,event,relatedTicket,id(AX),id(BX),w.e(AX,Y,LZ),w.e(BX,Y,LZ),input(AX),output(AX),input(BX),output(BX),ready(AX),ready(BX),p.a(1,1),pendingText(AX),pendingText(BX),controller.injections,controller.discardProofs,witnessToggles,controller.status());
  }
  void toggleMarkedOn(int t){clock(t);need(!input(AX)&&id(AX)==93&&pending(AX).isEmpty(),"marked not clean before trigger");need(uu.m[69].a(w,AX,Y,LZ,(gs)null),"native lever callback");markedToggles++;need(input(AX)&&exactPending(AX,93,t+DELAY),"genuine native marked input/schedule");controller.registerTrigger();log("STOCK_MARKED_LEVER_ON",controller.candidate.id);}
  void toggleMarkedOff(int t){clock(t);need(input(AX),"marked input already OFF");need(uu.m[69].a(w,AX,Y,LZ,(gs)null),"native lever callback");markedToggles++;need(!input(AX),"native input stayed ON");log("STOCK_MARKED_LEVER_OFF",controller.candidate==null?"-":controller.candidate.id);}
  void toggleWitnessCalibration(int t){clock(t);need(scenario.equals("witness_calibration_separate"),"story witness is untouched");need(uu.m[69].a(w,BX,Y,LZ,(gs)null),"native calibration lever callback");witnessToggles++;log("SEPARATE_CALIBRATION_WITNESS_LEVER", "-");}
  void process(int t){clock(t);Ticket c=controller.candidate;boolean duePresent=c!=null&&t==c.due&&exactPending(AX,93,c.due);boolean absent=!ready(AX)&&!ready(BX)&&!p.a(1,1);boolean eligibleDiscardProof=duePresent&&absent&&id(AX)==93&&!input(AX)&&!output(AX);
   int before=id(AX);w.a(false);log("STOCK_SCHEDULED_PROCESS_AFTER",c==null?"-":c.id);
   controller.observeAfterNativeTick(c,eligibleDiscardProof);
   controller.observeAuthoredCallback(before);
  }
  void evict(int t){clock(t);int key=yy.a(1,1);need(p.a(1,1)&&unload.add(key),"explicit diagnostic queue existing neighbor");p.a();need(!p.a(1,1)&&p.a(0,0)&&!ready(AX)&&!ready(BX),"actual native diagnostic eviction");log("DIAGNOSTIC_EXPLICIT_NATIVE_NEIGHBOR_EVICTION","-");}
  void reload(int t){clock(t);need(!p.a(1,1)&&!ready(AX)&&!ready(BX),"reload requires explicit prior absence");lm c=w.c(1,1);need(c.j==1&&c.k==1&&ready(AX)&&ready(BX),"actual native reload");reloadSerial++;log("DIAGNOSTIC_ACTUAL_NATIVE_NEIGHBOR_RELOAD","-");controller.onReload(reloadSerial);}
  void assertQuiet(){need(!input(AX)&&!output(AX)&&id(AX)==93&&pending(AX).isEmpty()&&!input(BX)&&!output(BX)&&id(BX)==93&&pending(BX).isEmpty(),"matched quiet check");}
  void complete(int expectedInjections,int expectedDiscardProofs){need(controller.injections==expectedInjections&&controller.discardProofs==expectedDiscardProofs&&controller.candidate==null&&controller.armed==null&&controller.activeReplay==null,"terminal controller state");if(!scenario.equals("witness_calibration_separate"))need(witnessToggles==0&&id(BX)==93&&!input(BX)&&!output(BX)&&pending(BX).isEmpty(),"untouched matched witness failed");log("FIXTURE_COMPLETE","-");}
 }
 /** Fictional rule is separate from stock code: capture a genuine discarded event, consume once on reload, then schedule a NEW event. */
 static class Controller {
  final Fixture f;Ticket candidate,armed,activeReplay;
  final Set<String> consumed=new HashSet<>();
  int serial=0,injections=0,discardProofs=0,lastReloadSerial=0,replayDue=-1,replayOff=-1;
  Controller(Fixture f){this.f=f;}
  String status(){if(activeReplay!=null)return "REPLAY_ACTIVE:"+activeReplay.id;if(armed!=null)return "ARMED:"+armed.id;if(candidate!=null)return "CANDIDATE:"+candidate.id;return "IDLE";}
  void registerTrigger(){need(candidate==null&&armed==null&&activeReplay==null&&f.exactPending(AX,93,f.now+DELAY),"controller trigger precondition");candidate=new Ticket(f.seed+"_"+f.scenario+"_ticket"+(++serial),f.now,f.now+DELAY);}
  void observeAfterNativeTick(Ticket c,boolean actualDiscardEvidence){
   if(c==null||candidate!=c||f.now<c.due)return;
   if(f.exactPending(AX,93,c.due))return; // if not consumed by native scheduler, cannot claim discard.
   candidate=null;
   if(actualDiscardEvidence&&f.now==c.due&&f.id(AX)==93&&!f.input(AX)&&!f.output(AX)&&f.pending(AX).isEmpty()&&!f.ready(AX)&&!f.ready(BX)&&!f.p.a(1,1)){
    need(armed==null&&!consumed.contains(c.id)&&f.id(BX)==93&&!f.input(BX)&&!f.output(BX)&&f.pending(BX).isEmpty(),"authoring witness or duplicate");
    armed=c;discardProofs++;f.log("AUTHORED_RULE_ARMED_FROM_VERIFIED_STOCK_DISCARD",c.id);
   }else f.log("AUTHORED_RULE_NOT_ARMED_STOCK_EVENT_RETIRED",c.id);
  }
  void onReload(int nativeReloadSerial){
   if(nativeReloadSerial<=lastReloadSerial){f.log("AUTHORED_DUPLICATE_RELOAD_CALLBACK_NOOP","-");return;}
   need(nativeReloadSerial==f.reloadSerial&&f.ready(AX)&&f.ready(BX)&&f.p.a(1,1),"authored replay requires actual controlled reload");
   lastReloadSerial=nativeReloadSerial;
   if(armed==null){f.log("AUTHORED_RELOAD_NOOP_NO_UNCONSUMED_DISCARD","-");return;}
   Ticket c=armed;
   need(candidate==null&&activeReplay==null&&f.id(AX)==93&&!f.input(AX)&&!f.output(AX)&&f.pending(AX).isEmpty()&&f.id(BX)==93&&!f.input(BX)&&!f.output(BX)&&f.pending(BX).isEmpty(),"authored injection preconditions");
   // The only non-stock rule: explicit NEW scheduled event, and token consumed BEFORE scheduling.
   need(consumed.add(c.id),"duplicate authored ticket");armed=null;activeReplay=c;replayDue=f.now+DELAY;replayOff=replayDue+DELAY;injections++;
   f.w.c(AX,Y,Z,93,DELAY);need(f.exactPending(AX,93,replayDue),"explicit authored native scheduled event not inserted");
   f.log("AUTHORED_EXPLICIT_INJECT_NEW_NATIVE_SCHEDULE",c.id);
  }
  void observeAuthoredCallback(int before){if(activeReplay==null)return;Ticket c=activeReplay;
   if(f.now==replayDue){need(before==93&&f.id(AX)==94&&f.output(AX)&&!f.input(AX)&&f.exactPending(AX,94,replayOff),"authored replay ON native callback");f.log("AUTHORED_REPLAY_NATIVE_ON_CALLBACK",c.id);}
   else if(f.now==replayOff){need(before==94&&f.id(AX)==93&&!f.output(AX)&&f.pending(AX).isEmpty(),"authored replay OFF native callback");activeReplay=null;f.log("AUTHORED_REPLAY_NATIVE_OFF_CALLBACK",c.id);}
   else if(f.now<replayDue)need(f.id(AX)==93&&!f.output(AX),"authored replay premature");
   else if(f.now<replayOff)need(f.id(AX)==94&&f.output(AX),"authored replay truncated");
  }
 }
 static void ticks(Fixture f,int start,int end){for(int t=start;t<=end;t++)f.process(t);}
 static void never(long seed)throws Exception{Fixture f=new Fixture(seed,"never_input_reload");f.evict(1);f.reload(2);ticks(f,3,20);f.assertQuiet();f.complete(0,0);}
 static void ordinary(long seed)throws Exception{Fixture f=new Fixture(seed,"ordinary_pulse_then_reload");f.toggleMarkedOn(0);f.toggleMarkedOff(1);ticks(f,1,17);f.assertQuiet();f.evict(18);f.reload(19);ticks(f,20,36);f.assertQuiet();f.complete(0,0);}
 static void early(long seed)throws Exception{Fixture f=new Fixture(seed,"reload_before_old_due");f.toggleMarkedOn(0);f.toggleMarkedOff(1);f.evict(2);f.reload(3);ticks(f,4,17);f.assertQuiet();f.complete(0,0);}
 static void replaced(long seed)throws Exception{Fixture f=new Fixture(seed,"replacement_not_discard");f.toggleMarkedOn(0);f.toggleMarkedOff(1);f.clock(2);f.w.b(AX,Y,Z,1,0);need(f.id(AX)==1&&f.exactPending(AX,93,8),"stock replacement");f.log("STOCK_MARKED_REPLACED_WITH_STONE","-");ticks(f,2,8);need(f.id(AX)==1&&f.pending(AX).isEmpty(),"stock stale event not skipped");f.evict(9);f.reload(10);ticks(f,11,26);need(f.id(AX)==1&&!f.output(AX),"stone unexpectedly changed");f.complete(0,0);}
 static void positive(long seed)throws Exception{
  Fixture f=new Fixture(seed,"marked_two_fresh_discards");
  f.toggleMarkedOn(0);f.toggleMarkedOff(1);f.evict(2);ticks(f,2,8);need(f.controller.armed!=null&&f.controller.injections==0,"first actual discard");
  f.reload(9);f.controller.onReload(f.reloadSerial);ticks(f,10,25);f.assertQuiet();need(f.controller.injections==1,"one replay");
  f.evict(26);f.reload(27);ticks(f,28,35);f.assertQuiet();need(f.controller.injections==1,"consumed repeat");
  f.toggleMarkedOn(36);f.toggleMarkedOff(37);f.evict(38);ticks(f,38,44);need(f.controller.armed!=null&&f.controller.injections==1,"second actual fresh discard");
  f.reload(45);ticks(f,46,62);f.assertQuiet();need(f.controller.injections==2,"second fresh replay");
  f.evict(63);f.reload(64);ticks(f,65,81);f.assertQuiet();f.complete(2,2);
 }
 static void calibration(long seed)throws Exception{Fixture f=new Fixture(seed,"witness_calibration_separate");f.toggleWitnessCalibration(0);need(f.input(BX)&&f.exactPending(BX,93,8),"matched witness functional");f.toggleWitnessCalibration(1);for(int t=1;t<=17;t++){f.process(t);need(f.output(BX)==(t>=8&&t<16)&&!f.output(AX),"separate witness calibration");}f.assertQuiet();need(f.witnessToggles==2,"witness calibration");f.complete(0,0);}
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);need(uu.m[93] instanceof wo&&uu.m[94] instanceof wo&&!uu.n[93]&&!uu.n[94],"exact native repeater");
  never(seed);ordinary(seed);early(seed);replaced(seed);positive(seed);calibration(seed);
  System.out.println("AUTHORED_FIXTURE_PASS,"+seed+",6");
 }
}
