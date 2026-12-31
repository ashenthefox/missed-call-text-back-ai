import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.component.DataComponentInitializers;
import net.minecraft.resources.RegistryDataLoader;
import net.minecraft.resources.RegistryOps;
import net.minecraft.server.RegistryLayer;
import net.minecraft.server.ReloadableServerRegistries;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.ServerPacksSource;
import net.minecraft.server.packs.resources.MultiPackResourceManager;
import net.minecraft.tags.TagLoader;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.item.*;
import net.minecraft.world.scores.*;
import net.minecraft.world.scores.criteria.ObjectiveCriteria;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.entity.EntityLookup;
import net.minecraft.world.level.storage.SavedDataStorage;
import net.minecraft.util.datafix.DataFixers;
import net.minecraft.nbt.*;
import java.nio.file.*;
import java.util.*;
/** AUTHORED fictional completion controller on stock native inventory/score data; no player, world, server, game or account. */
public final class AuthoredStorehouseLedgerFixture {
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static class PackingBridge extends Scoreboard{
  ScoreboardSaveData.Packed pack(){return new ScoreboardSaveData.Packed(packObjectives(),packPlayerScores(),packDisplaySlots(),packPlayerTeams());}
  void load(ScoreboardSaveData.Packed p){p.objectives().forEach(this::loadObjective);p.scores().forEach(this::loadPlayerScore);p.displaySlots().forEach((slot,name)->setDisplayObjective(slot,getObjective(name)));p.teams().forEach(this::loadPlayerTeam);}
 }
 static int playerEntries(EntityLookup<Entity> e){int n=0;for(Entity x:e.getAllEntities())if(x instanceof Player)n++;return n;}
 static String itemName(ItemStack s){return s.isEmpty()?"minecraft:air":BuiltInRegistries.ITEM.getKey(s.getItem()).toString();}
 static boolean match(ItemStack s,Item expected){return !s.isEmpty()&&s.is(expected)&&s.getCount()>=1;}
 static class Fixture{
  final RegistryAccess regs;final Path out;final String run;final SimpleContainer a=new SimpleContainer(1),b=new SimpleContainer(1);
  final PackingBridge board=new PackingBridge();final Objective objective=board.addObjective("authored_work",ObjectiveCriteria.DUMMY,Component.literal("Authored team ledger"),ObjectiveCriteria.RenderType.INTEGER,false,null);
  final ScoreHolder ledger=ScoreHolder.forNameOnly("StorehouseLedgerFixture"),witness=ScoreHolder.forNameOnly("StorehouseWitnessFixture");
  final ScoreAccess score=board.getOrCreatePlayerScore(ledger,objective),control=board.getOrCreatePlayerScore(witness,objective);
  final EntityLookup<Entity> entities=new EntityLookup<>();
  final Set<String> usedBatchIds=new HashSet<>(),completed=new LinkedHashSet<>(),seenEventIds=new HashSet<>();
  String batch=null;int sequence=0,increments=0;
  Fixture(RegistryAccess regs,Path out,String run)throws Exception{
   this.regs=regs;this.out=out;this.run=run;Files.createDirectory(out);Files.createDirectory(out.resolve("event_records"));
   score.set(0);control.set(0);score.display(Component.literal("Work tally fixture"));control.display(Component.literal("Work tally fixture"));board.setDisplayObjective(DisplaySlot.SIDEBAR,objective);
   log("STOCK_MATCHED_LEDGER_SETUP","-","-","-");
  }
  void log(String action,String requestedBatch,String event,String reason)throws Exception{
   ItemStack ai=a.getItem(0),bi=b.getItem(0);need(score.get()==increments&&control.get()==0&&entities.count()==0&&playerEntries(entities)==0,"independent native witness/empty entity index");
   CompoundTag tag=new CompoundTag();tag.putString("scope","AUTHORED_FICTION_FIXTURE");tag.putString("run",run);tag.putInt("sequence",sequence);tag.putString("action",action);tag.putString("active_batch",batch==null?"-":batch);tag.putString("requested_batch",requestedBatch);tag.putString("event_id",event);tag.putString("reason",reason);
   tag.put("bin_a_native_item",ItemStack.OPTIONAL_CODEC.encodeStart(RegistryOps.create(NbtOps.INSTANCE,regs),ai).getOrThrow());
   tag.put("bin_b_native_item",ItemStack.OPTIONAL_CODEC.encodeStart(RegistryOps.create(NbtOps.INSTANCE,regs),bi).getOrThrow());
   tag.putInt("native_ledger_score",score.get());tag.putInt("native_control_score",control.get());tag.putInt("authored_inc_count",increments);tag.putInt("completed_batch_count",completed.size());tag.putInt("native_empty_entity_index_count",entities.count());tag.putInt("native_empty_player_index_entries",playerEntries(entities));tag.putBoolean("condition_satisfied",match(ai,Items.COBBLESTONE)&&match(bi,Items.OAK_PLANKS));
   Path file=out.resolve("event_records").resolve(String.format(Locale.ROOT,"%03d.dat",sequence));NbtIo.writeCompressed(tag,file);
   System.out.printf(Locale.ROOT,"LEDGER_ROW,%s,%d,AUTHORED_FICTION_FIXTURE,%s,%s,%s,%s,%s,%s,%d,%s,%d,%s,%d,%d,%d,%d,%d,%d%n",run,sequence++,action,batch==null?"-":batch,requestedBatch,event,reason,itemName(ai),ai.getCount(),itemName(bi),bi.getCount(),match(ai,Items.COBBLESTONE)&&match(bi,Items.OAK_PLANKS),score.get(),control.get(),increments,completed.size(),entities.count(),playerEntries(entities));
  }
  boolean begin(String id)throws Exception{
   if(batch!=null){log("AUTHORED_BEGIN_REJECT_ACTIVE",id,"-","active_batch_exists");return false;}
   if(usedBatchIds.contains(id)){log("AUTHORED_BEGIN_REJECT_REUSED",id,"-","batch_id_already_used");return false;}
   need(a.isEmpty()&&b.isEmpty(),"fresh batch needs empty native bins");need(usedBatchIds.add(id),"unexpected reused batch");batch=id;log("AUTHORED_BEGIN_NEW_BATCH",id,"-","empty_bins");return true;
  }
  void set(String which,Item item,int count,String event)throws Exception{
   need(batch!=null,"native input staging requires active batch");SimpleContainer c=which.equals("A")?a:b;need(which.equals("A")||which.equals("B"),"bin");
   c.setItem(0,count==0?ItemStack.EMPTY:new ItemStack(item,count));ItemStack actual=c.getItem(0);need(actual.getCount()==count&&(count==0||actual.is(item)),"actual native bin readback");
   log("DIAGNOSTIC_NATIVE_STAGE_BIN_"+which,batch,event,"explicit_fixture_input");
  }
  void evaluate(String requested,String event)throws Exception{
   if(!Objects.equals(batch,requested)){log("AUTHORED_EVENT_REJECT_STALE_BATCH",requested,event,"not_current_batch");return;}
   if(!seenEventIds.add(event)){log("AUTHORED_EVENT_REJECT_DUPLICATE_ID",requested,event,"event_already_seen");return;}
   if(completed.contains(batch)){log("AUTHORED_EVENT_NOOP_CONSUMED_BATCH",requested,event,"batch_already_completed");return;}
   if(!match(a.getItem(0),Items.COBBLESTONE)||!match(b.getItem(0),Items.OAK_PLANKS)){log("AUTHORED_EVENT_NOOP_INCOMPLETE",requested,event,"required_native_items_not_both_present");return;}
   // ONLY authored rule: stock score increment when both actual native bins satisfy and fresh batch latch consumed.
   need(completed.add(batch),"idempotent completion latch failed");int before=score.get();int after=score.increment();need(after==before+1,"stock native increment");increments++;
   log("AUTHORED_EXPLICIT_NATIVE_SCORE_INCREMENT",requested,event,"new_complete_batch");
  }
  void close(boolean complete)throws Exception{
   need(batch!=null&&completed.contains(batch)==complete,"close status mismatch");String old=batch;log("AUTHORED_CLOSE_BATCH_BEFORE_CLEAR",old,"-",complete?"completed":"aborted_incomplete");
   a.clearContent();b.clearContent();need(a.isEmpty()&&b.isEmpty(),"native clear");batch=null;log("DIAGNOSTIC_NATIVE_CLEAR_BINS",old,"-","close_complete_or_abort");
  }
  void done()throws Exception{
   need(batch==null&&increments==2&&completed.equals(Set.of("batch_1","batch_2"))&&usedBatchIds.size()==3&&a.isEmpty()&&b.isEmpty(),"terminal authored state");
   log("FIXTURE_COMPLETE","-","-","two_fresh_batches_only");
   try(var store=new SavedDataStorage(out.resolve("native_final_scoreboard"),DataFixers.getDataFixer(),regs)){
    store.set(ScoreboardSaveData.TYPE,new ScoreboardSaveData(board.pack()));store.saveAndJoin();
   }
   try(var store=new SavedDataStorage(out.resolve("native_final_scoreboard"),DataFixers.getDataFixer(),regs)){
    var saved=store.get(ScoreboardSaveData.TYPE);need(saved!=null,"native scoreboard save");PackingBridge restored=new PackingBridge();restored.load(saved.getData());var o=restored.getObjective("authored_work");
    need(restored.getPlayerScoreInfo(ledger,o).value()==2&&restored.getPlayerScoreInfo(witness,o).value()==0&&restored.getTrackedPlayers().size()==2,"native final score persistence");System.out.printf("LEDGER_NATIVE_SAVE_RESTORE,%s,2,0,2,0%n",run);
   }
  }
 }
 static void test(RegistryAccess regs,Path root,String run)throws Exception{
  Fixture f=new Fixture(regs,root.resolve(run),run);need(f.begin("batch_1"),"batch1");
  f.evaluate("batch_1","e0_empty");f.set("A",Items.COBBLESTONE,1,"input_1");f.evaluate("batch_1","e1_only_A");
  f.set("B",Items.DIRT,1,"input_2");f.evaluate("batch_1","e2_wrong_B");
  f.set("A",Items.OAK_PLANKS,1,"input_3");f.set("B",Items.COBBLESTONE,1,"input_4");f.evaluate("batch_1","e3_swapped_bins");
  f.set("A",Items.COBBLESTONE,1,"input_5");f.evaluate("batch_1","e4_only_A_correct");
  f.set("B",Items.OAK_PLANKS,1,"input_6");f.evaluate("batch_1","e5_complete");
  f.evaluate("batch_1","e5_complete");f.evaluate("batch_1","e6_repeat_same_complete");
  f.set("A",Items.COBBLESTONE,8,"input_7");f.evaluate("batch_1","e7_extra_items_same_batch");
  need(!f.begin("batch_2"),"active rejected");f.close(true);need(!f.begin("batch_1"),"reused rejected");
  need(f.begin("batch_2"),"fresh batch2");f.evaluate("batch_1","e8_stale_old_batch");
  f.set("B",Items.OAK_PLANKS,2,"input_8");f.evaluate("batch_2","e9_only_B");f.set("A",Items.COBBLESTONE,3,"input_9");f.evaluate("batch_2","e10_complete");
  f.evaluate("batch_2","e10_complete");f.evaluate("batch_2","e11_repeat");f.close(true);
  need(f.begin("batch_3"),"new incomplete batch");f.set("A",Items.COBBLESTONE,1,"input_10");f.evaluate("batch_3","e12_incomplete");f.close(false);
  need(!f.begin("batch_3"),"aborted reused rejected");f.evaluate("batch_3","e13_stale_after_close");f.done();
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();Path out=Paths.get(args[0]);Files.createDirectory(out);
  var layers=RegistryLayer.createRegistryAccess();var staticRegs=layers.getLayer(RegistryLayer.STATIC);
  try(var resources=new MultiPackResourceManager(PackType.SERVER_DATA,List.of(ServerPacksSource.createVanillaPackSource().fullResources()))){
   var tags=TagLoader.loadTagsForExistingRegistries(resources,staticRegs);var lookups=TagLoader.buildUpdatedLookups(staticRegs,tags);var worldRegs=RegistryDataLoader.load(resources,lookups,RegistryDataLoader.WORLD_REGISTRIES,Runnable::run).join();
   var loaded=ReloadableServerRegistries.reload(layers.replaceFrom(RegistryLayer.WORLD,worldRegs),tags,resources,Runnable::run).join();var pending=BuiltInRegistries.DATA_COMPONENT_INITIALIZERS.build(loaded.lookupWithUpdatedTags());for(var t:tags)t.apply();for(var c:pending)c.apply();RegistryAccess regs=loaded.layers().compositeAccess();
   System.out.printf("LEDGER_NATIVE_REGISTRIES,%d,%d%n",regs.registries().count(),pending.size());test(regs,out,"run1");test(regs,out,"run2");
  }
  System.out.println("AUTHORED_STOREHOUSE_LEDGER_FIXTURE_PASS");
 }
}
