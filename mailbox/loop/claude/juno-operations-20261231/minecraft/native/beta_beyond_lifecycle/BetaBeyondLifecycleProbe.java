import java.io.File;
import java.lang.reflect.Field;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
/** Exact stock Beta1.7.3 ok native cache lifecycle under Java8; private queue explicitly staged ONLY in disposable diagnostic world. */
public class BetaBeyondLifecycleProbe {
 static class RecordingStorage implements bf {
  final List<String> loads=new ArrayList<>(), primary=new ArrayList<>(), extra=new ArrayList<>();int flush;
  public lm a(fd w,int x,int z){loads.add(x+":"+z);return null;} // deliberate no persisted geometry; test generator reload
  public void a(fd w,lm c){primary.add(c.j+":"+c.k+":"+sha(c.b));}
  public void b(fd w,lm c){extra.add(c.j+":"+c.k+":"+sha(c.b));}
  public void a(){flush++;} public void b(){}
 }
 static class MemoryWorld implements wt {
  final RecordingStorage storage=new RecordingStorage();
  public ei c(){return null;}public void b(){}public bf a(xa d){return storage;}
  public void a(ei info,List players){}public void a(ei info){}public File a(String name){return new File("memory-only-beyond",name);}
 }
 static class State {
  final fd world; final ok provider; final RecordingStorage storage;
  final Set<Integer> queue;final Map<Integer,lm> map;final List<lm> list;
  @SuppressWarnings("unchecked") State(long seed)throws Exception{
   MemoryWorld mw=new MemoryWorld();world=new fd(mw,"BeyondLifecycleDiagnostic",xa.a(0),seed);storage=mw.storage;
   if(!(world.w() instanceof ok))throw new IllegalStateException("stock default provider changed");
   provider=(ok)world.w();queue=(Set<Integer>)field(provider,"a");map=(Map<Integer,lm>)field(provider,"e");list=(List<lm>)field(provider,"f");
   need(queue.isEmpty(),"unexpected initial unload queue");
  }
 }
 static Object field(Object o,String name)throws Exception{Field f=o.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(o);}
 static String sha(byte[] b){try{StringBuilder s=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format("%02x",x&255));return s.toString();}catch(Exception e){throw new RuntimeException(e);}}
 static void need(boolean b,String s){if(!b)throw new IllegalStateException(s);}
 static byte[] direct(long seed,int x,int z)throws Exception{State s=new State(seed);lm c=s.world.t.b().b(x,z);need(c.j==x&&c.k==z,"direct raw coordinates");return c.b.clone();}
 static void raw(Path out,String name,byte[] b)throws Exception{need(b.length==32768,"chunk length");Files.write(out.resolve(name+".bin"),b);}
 static void check(Path out,long seed,String label,int ax,int az,int bx,int bz)throws Exception{
  State s=new State(seed);ok p=s.provider;int ka=yy.a(ax,az),kb=yy.a(bx,bz);boolean alias=ka==kb;
  need(!s.map.containsKey(ka)&&!s.map.containsKey(kb),"probe keys preexisting");int map0=s.map.size(),list0=s.list.size();
  byte[] da=direct(seed,ax,az),db=direct(seed,bx,bz);lm a=s.world.c(ax,az);need(a.j==ax&&a.k==az&&Arrays.equals(a.b,da),"A direct provider");
  int beforeTargetLoads=s.storage.loads.size();lm b=s.world.c(bx,bz);
  need((a==b)==alias,"alias identity differs");need(s.storage.loads.size()==beforeTargetLoads+(alias?0:1),"cached target load callback");
  need((b.j==bx&&b.k==bz)==!alias,"actual B requested coordinate mismatch");
  byte[] firstA=a.b.clone(),firstB=b.b.clone();need(Arrays.equals(firstB,alias?da:db),"resident B wrong raw state");
  need(s.map.size()==map0+(alias?1:2)&&s.list.size()==list0+(alias?1:2),"live map/list count");
  // Explicit diagnostic-only scheduling of existing native cache key. Native ok.c cancels queued key even when B aliases A.
  need(s.queue.add(ka),"enqueue A");lm canceled=p.c(bx,bz);
  boolean queueAfterExplicitLoad=s.queue.contains(ka);
  need(canceled==b&&queueAfterExplicitLoad!=alias,"explicit loader queue cancellation behavior");
  if(alias){p.a();need(s.map.get(ka)==a&&s.storage.primary.isEmpty(),"canceled unload evicted or saved");}
  else{ // control: B explicit load does not cancel A's different key; native drain evicts A only
   p.a();need(!s.map.containsKey(ka)&&s.map.get(kb)==b,"distinct control eviction");need(s.storage.primary.size()==1&&s.storage.extra.size()==1,"native save callbacks");
   need(s.storage.primary.get(0).equals(ax+":"+az+":"+sha(da))&&s.storage.extra.get(0).equals(s.storage.primary.get(0)),"save callback actual origin");
   lm ra=s.world.c(ax,az);need(ra!=a&&ra.j==ax&&ra.k==az&&Arrays.equals(ra.b,da),"distinct control A regenerated");
   raw(out,label+"_A_direct",da);raw(out,label+"_B_direct",db);raw(out,label+"_A_first",firstA);raw(out,label+"_B_resident",firstB);raw(out,label+"_A_reloaded",ra.b);
   System.out.printf("CONTROL_ROW,%d,%s,%d,%d,%d,%d,%d,%d,%s,%d,%d,%s,%s,%s,%s,%s,%s%n",seed,label,ax,az,bx,bz,ka,kb,queueAfterExplicitLoad,s.storage.primary.size(),s.storage.extra.size(),s.storage.primary.get(0),sha(da),sha(db),sha(firstA),sha(firstB),sha(ra.b));return;
  }
  // Native cached b() leaves queue intact unlike c(). The official unload drain then removes the sole key/object.
  need(s.queue.add(ka),"reenqueue A");lm cached=p.b(bx,bz);need(cached==a&&s.queue.contains(ka),"cached lookup should retain queued key");
  p.a();need(!s.map.containsKey(ka)&&!s.queue.contains(ka)&&!s.list.contains(a)&&!p.a(ax,az)&&!p.a(bx,bz),"native unload did not remove key/object");
  need(s.storage.primary.size()==1&&s.storage.extra.size()==1&&s.storage.primary.get(0).equals(ax+":"+az+":"+sha(da))&&s.storage.extra.get(0).equals(s.storage.primary.get(0)),"save called for wrong actual origin");
  int beforeReload=s.storage.loads.size();lm reload=s.world.c(bx,bz);need(s.storage.loads.size()==beforeReload+1&&s.storage.loads.get(beforeReload).equals(bx+":"+bz),"reload target callback");
  need(reload!=a&&reload.j==bx&&reload.k==bz&&Arrays.equals(reload.b,db),"B direct regeneration after native eviction");
  lm reverse=s.world.c(ax,az);need(reverse==reload&&reverse.j==bx&&reverse.k==bz&&Arrays.equals(reverse.b,db),"reverse alias");
  // Second native drain and forward restoration.
  need(s.queue.add(kb),"queue B");p.a();need(!s.map.containsKey(kb)&&!s.list.contains(reload),"B native eviction failed");need(s.storage.primary.size()==2&&s.storage.extra.size()==2&&s.storage.primary.get(1).equals(bx+":"+bz+":"+sha(db))&&s.storage.extra.get(1).equals(s.storage.primary.get(1)),"B callback actual origin");
  lm restored=s.world.c(ax,az);need(restored!=a&&restored!=reload&&restored.j==ax&&restored.k==az&&Arrays.equals(restored.b,da),"A regeneration after B eviction");
  raw(out,label+"_A_direct",da);raw(out,label+"_B_direct",db);raw(out,label+"_A_first",firstA);raw(out,label+"_B_resident",firstB);raw(out,label+"_B_reloaded",reload.b);raw(out,label+"_A_reverse_alias",reverse.b);raw(out,label+"_A_restored",restored.b);
  System.out.printf("ALIAS_LIFECYCLE_ROW,%d,%s,%d,%d,%d,%d,%d,%d,%s,%s,%d,%d,%s,%s,%s,%s,%s,%s,%s,%s,%s%n",seed,label,ax,az,bx,bz,ka,kb,queueAfterExplicitLoad,true,s.storage.primary.size(),s.storage.extra.size(),s.storage.primary.get(0),s.storage.primary.get(1),sha(da),sha(db),sha(firstA),sha(firstB),sha(reload.b),sha(reverse.b),sha(restored.b));
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);Path out=Paths.get(args[1]);Files.createDirectories(out);
  check(out,seed,"positive_diagonal_16_periods",784426,3,784426+524288,3+524288);
  check(out,seed,"mixed_diagonal_32_periods",784426,-3,784426+1048576,-3-1048576);
  check(out,seed,"negative_positive_diag_16_periods",-784426,3,-784426-524288,3+524288);
  check(out,seed,"negative_diagonal_32_periods",-784426,-3,-784426-1048576,-3-1048576);
  check(out,seed,"positive_x_64_periods_beyond_32m",1,-3,1+2097152,-3);
  check(out,seed,"negative_z_64_periods_beyond_32m",3,-1,3,-1-2097152);
  check(out,seed,"x_sign_seam_control",784426,3,784426-1048576,3);
  check(out,seed,"z_sign_seam_control",784426,-3,784426+524288,32765);
  check(out,seed,"diagonal_one_chunk_offset_control",784426,-3,784426+524288,-3-524288+1);
 }
}
