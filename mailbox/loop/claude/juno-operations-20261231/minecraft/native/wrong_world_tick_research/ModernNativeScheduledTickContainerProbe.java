import java.util.*;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.ticks.*;
/** Official 26.3-pre2 actual scheduler containers, controlled predicate/callback only; no ServerLevel or block state/world mutation. */
public class ModernNativeScheduledTickContainerProbe {
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static void tick(LevelTicks<Block> t,long n,int budget,List<String> got){t.tick(n,budget,(p,b)->{need(b==Blocks.REPEATER,"unexpected callback block type");got.add(p.getX()+":"+p.getY()+":"+p.getZ()+":"+n);});}
 public static void main(String[] args){
  SharedConstants.tryDetectVersion();Bootstrap.bootStrap();
  Set<Long> eligible=new HashSet<>();LevelTicks<Block> t=new LevelTicks<>(eligible::contains);
  BlockPos pa=new BlockPos(8,100,8),pb=new BlockPos(24,100,8);ChunkPos a=new ChunkPos(0,0),b=new ChunkPos(1,0);
  LevelChunkTicks<Block> ca=new LevelChunkTicks<>(),cb=new LevelChunkTicks<>();t.addContainer(a,ca);t.addContainer(b,cb);eligible.add(ChunkPos.pack(pa));
  t.schedule(new ScheduledTick<>(Blocks.REPEATER,pa,10,0));t.schedule(new ScheduledTick<>(Blocks.REPEATER,pb,10,1));
  t.schedule(new ScheduledTick<>(Blocks.REPEATER,pb,5,2));need(t.count()==2&&cb.peek().triggerTick()==10,"duplicate shouldn't replace existing trigger");
  List<String> got=new ArrayList<>();tick(t,9,1000,got);need(got.isEmpty()&&t.count()==2,"early tick");
  tick(t,10,1000,got);need(got.equals(List.of("8:100:8:10"))&&t.count()==1&&t.hasScheduledTick(pb,Blocks.REPEATER),"ineligible resident tick lost");
  tick(t,20,1000,got);need(got.size()==1&&t.hasScheduledTick(pb,Blocks.REPEATER),"resident tick did not remain pending");
  System.out.println("MODERN_ELIGIBILITY,10,20,true,1,10");
  eligible.add(ChunkPos.pack(pb));tick(t,21,1000,got);need(got.equals(List.of("8:100:8:10","24:100:8:21"))&&t.count()==0,"resumed eligibility callback");
  System.out.println("MODERN_ELIGIBILITY_RESUME,21,2,0");
  // Native relative-delay packing/unpacking with explicit detached/restored container; not real world save/load.
  t.schedule(new ScheduledTick<>(Blocks.REPEATER,pb,110,3));var saved=cb.pack(104);need(saved.size()==1&&saved.getFirst().delay()==6,"native packed delay");
  t.removeContainer(b);need(t.count()==0,"detached container count");tick(t,130,1000,got);need(got.size()==2,"callback while detached");
  LevelChunkTicks<Block> reload=new LevelChunkTicks<>(saved);reload.unpack(140);need(reload.peek().triggerTick()==146,"native restored relative due tick");
  t.addContainer(b,reload);tick(t,145,1000,got);need(got.size()==2,"premature restored tick");
  tick(t,146,1000,got);need(got.size()==3&&got.getLast().equals("24:100:8:146")&&t.count()==0,"restored callback");
  System.out.println("MODERN_PACK_UNPACK,110,104,6,130,140,146,0");
  // Native budget defers, unlike missing container; no fake exact timing under load.
  t.schedule(new ScheduledTick<>(Blocks.REPEATER,pa,200,4));t.schedule(new ScheduledTick<>(Blocks.REPEATER,pb,200,5));
  tick(t,200,1,got);need(got.size()==4&&t.count()==1,"native budget leftover");tick(t,201,1,got);need(got.size()==5&&t.count()==0,"native budget resumed");
  System.out.println("MODERN_BUDGET,200,1,1,201,0");
  System.out.println("MODERN_TICK_CONTAINER_PASS");
 }
}
