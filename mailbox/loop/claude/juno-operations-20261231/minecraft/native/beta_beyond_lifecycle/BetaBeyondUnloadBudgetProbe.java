import java.util.*;
/** Exact stock ok drain calls only; explicit diagnostic queue injection, not normal world tick or scheduler. */
public class BetaBeyondUnloadBudgetProbe {
 static void need(boolean v,String m){if(!v)throw new IllegalStateException(m);}
 public static void main(String[] args)throws Exception{
  long seed=Long.parseLong(args[0]);varProbe(seed);budget(seed);
 }
 static void varProbe(long seed)throws Exception{
  BetaBeyondLifecycleProbe.State s=new BetaBeyondLifecycleProbe.State(seed);
  int ax=784426,az=3,bx=ax+524288,bz=az+524288;
  lm a=s.world.c(ax,az),b=s.world.c(bx,bz);need(a==b,"expected alias");
  int m=s.map.size(),l=s.list.size(),loads=s.storage.loads.size();
  for(int i=0;i<64;i++){need(s.queue.isEmpty(),"unexpected queue");s.provider.a();need(s.world.c(bx,bz)==a&&s.map.size()==m&&s.list.size()==l&&s.storage.loads.size()==loads&&s.storage.primary.isEmpty()&&s.storage.extra.isEmpty(),"unqueued drain changed resident");}
  System.out.printf("EMPTY_DRAIN_ROW,%d,64,%d,%d,%d,%d,%s%n",seed,m,l,s.storage.primary.size(),s.storage.extra.size(),BetaBeyondLifecycleProbe.sha(a.b));
 }
 static void budget(long seed)throws Exception{
  BetaBeyondLifecycleProbe.State s=new BetaBeyondLifecycleProbe.State(seed);
  int initial=s.map.size();Map<Integer,String> expected=new HashMap<>();Map<Integer,lm> objects=new HashMap<>();
  for(int i=0;i<101;i++){int x=600000+3*i,z=700000;int k=yy.a(x,z);need(!s.map.containsKey(k),"unexpected existing key");lm c=s.world.c(x,z);need(c.j==x&&c.k==z,"wrong generated chunk");expected.put(k,x+":"+z+":"+BetaBeyondLifecycleProbe.sha(c.b));objects.put(k,c);}
  need(expected.size()==101&&s.map.size()==initial+101,"loaded count mismatch");
  for(int k:expected.keySet())need(s.queue.add(k),"flag queue duplication");
  s.provider.a();need(s.queue.size()==1&&s.map.size()==initial+1&&s.storage.primary.size()==100&&s.storage.extra.size()==100,"first drain budget mismatch");
  int survivor=s.queue.iterator().next();need(s.map.get(survivor)==objects.get(survivor),"survivor origin");
  Set<String> removed=new HashSet<>(s.storage.primary);Set<String> wanted=new HashSet<>(expected.values());wanted.remove(expected.get(survivor));
  need(removed.equals(wanted)&&removed.equals(new HashSet<>(s.storage.extra)),"first callback set mismatch");
  s.provider.a();need(s.queue.isEmpty()&&s.map.size()==initial&&s.storage.primary.size()==101&&s.storage.extra.size()==101,"second drain mismatch");
  need(s.storage.primary.get(100).equals(expected.get(survivor))&&s.storage.extra.get(100).equals(expected.get(survivor)),"survivor callback mismatch");
  for(lm c:objects.values())need(!s.list.contains(c),"removed object still on native list");
  System.out.printf("BUDGET_ROW,%d,101,100,1,%d,%s,101,101,0%n",seed,survivor,expected.get(survivor));
 }
}
