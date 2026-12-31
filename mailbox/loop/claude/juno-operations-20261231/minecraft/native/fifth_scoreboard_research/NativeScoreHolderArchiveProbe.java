import com.mojang.authlib.GameProfile;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.entity.EntityLookup;
import net.minecraft.world.scores.*;
import net.minecraft.world.scores.criteria.ObjectiveCriteria;
import net.minecraft.world.level.storage.SavedDataStorage;
import net.minecraft.util.datafix.DataFixers;
import java.nio.file.*;
import java.util.*;
/** Actual native stock Scoreboard and independent empty EntityLookup; no player, ServerLevel, PlayerList, connection or account. */
public final class NativeScoreHolderArchiveProbe {
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static class StockPackingBridge extends Scoreboard {
  ScoreboardSaveData.Packed nativePack(){return new ScoreboardSaveData.Packed(packObjectives(),packPlayerScores(),packDisplaySlots(),packPlayerTeams());}
  void nativeLoad(ScoreboardSaveData.Packed p){p.objectives().forEach(this::loadObjective);p.scores().forEach(this::loadPlayerScore);p.displaySlots().forEach((slot,name)->setDisplayObjective(slot,getObjective(name)));p.teams().forEach(this::loadPlayerTeam);}
 }
 static Objective dummy(Scoreboard s,String id){return s.addObjective(id,ObjectiveCriteria.DUMMY,Component.literal(id),ObjectiveCriteria.RenderType.INTEGER,false,null);}
 static Set<String> holders(Scoreboard s){var q=new TreeSet<String>();for(ScoreHolder x:s.getTrackedPlayers())q.add(x.getScoreboardName());return q;}
 static int playersInIndex(EntityLookup<Entity> idx){int n=0;for(Entity e:idx.getAllEntities())if(e instanceof Player)n++;return n;}
 static void empty(EntityLookup<Entity> idx){need(idx.count()==0&&playersInIndex(idx)==0&&!idx.getAllEntities().iterator().hasNext(),"independent empty native entity index changed");}
 static String value(Scoreboard s,ScoreHolder h,Objective o){var v=s.getPlayerScoreInfo(h,o);return v==null?"NONE":Integer.toString(v.value());}
 static void values(Scoreboard s,Objective o,String phase){
  List<PlayerScoreEntry> rows=new ArrayList<>(s.listPlayerScores(o));rows.sort(Comparator.comparing(PlayerScoreEntry::owner));
  for(var e:rows)System.out.printf("SCORE_ROW,%s,%s,%s,%d,%s,%s%n",phase,o.getName(),e.owner(),e.value(),e.isHidden(),e.ownerName().getString());
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();Path out=Paths.get(args[0]);Files.createDirectory(out);
  EntityLookup<Entity> entities=new EntityLookup<>();empty(entities); // no World, Entity or Player object constructed by this fixture.
  StockPackingBridge s=new StockPackingBridge();Objective work=dummy(s,"diagnostic_work"),other=dummy(s,"diagnostic_other");
  ScoreHolder h=ScoreHolder.forNameOnly("LedgerProbe_01"),same=ScoreHolder.forNameOnly("LedgerProbe_01"),caseVariant=ScoreHolder.forNameOnly("ledgerprobe_01"),hidden=ScoreHolder.forNameOnly("#ledger_internal"),absent=ScoreHolder.forNameOnly("DiagnosticNeverAdded");
  need(h!=same&&holders(s).isEmpty()&&s.getPlayerScoreInfo(h,work)==null,"initial stock absent score");
  System.out.printf("STOCK_INITIAL,%d,%d,%d,%s%n",holders(s).size(),entities.count(),playersInIndex(entities),value(s,h,work));
  ScoreAccess x=s.getOrCreatePlayerScore(h,work);need(x.get()==0&&holders(s).equals(Set.of("LedgerProbe_01")),"zero score still tracked");empty(entities);
  System.out.printf("STOCK_ZERO_ROW,%d,%d,%d,%d%n",holders(s).size(),entities.count(),playersInIndex(entities),x.get());
  x.set(7);need(s.getPlayerScoreInfo(same,work).value()==7,"name-only alias access");
  // Synthetic GameProfile data objects only, fixed diagnostic UUIDs; no authentication or player existence.
  var gp1=new GameProfile(new UUID(0,1),"LedgerProbe_01");var gp2=new GameProfile(new UUID(0,2),"LedgerProbe_01");
  ScoreHolder ph1=ScoreHolder.fromGameProfile(gp1),ph2=ScoreHolder.fromGameProfile(gp2);
  need(!gp1.id().equals(gp2.id())&&s.getPlayerScoreInfo(ph1,work).value()==7&&s.getPlayerScoreInfo(ph2,work).value()==7,"stock key depends on score-holder name not profile UUID");
  need(s.getOrCreatePlayerScore(ph2,work).increment()==8&&x.get()==8&&holders(s).size()==1,"same name native score alias");
  System.out.printf("STOCK_NAME_ALIAS,%s,%d,%s,%d,%d%n",h.getScoreboardName(),x.get(),!gp1.id().equals(gp2.id()),entities.count(),playersInIndex(entities));
  var v=s.getOrCreatePlayerScore(caseVariant,work);v.set(17);var hiddenScore=s.getOrCreatePlayerScore(hidden,work);hiddenScore.set(4);
  x.display(Component.literal("Diagnostic roster label"));v.display(Component.literal("Diagnostic roster label"));
  s.getOrCreatePlayerScore(h,other).set(99);need(s.getPlayerScoreInfo(absent,work)==null,"absent control");
  s.setDisplayObjective(DisplaySlot.SIDEBAR,work);
  need(holders(s).equals(Set.of("LedgerProbe_01","ledgerprobe_01","#ledger_internal"))&&s.listPlayerScores(work).size()==3&&s.listPlayerScores(other).size()==1,"stock separate record counts");empty(entities);
  System.out.printf("STOCK_DISTINCT_COUNTS,%d,%d,%d,%d,%d%n",holders(s).size(),s.listPlayerScores(work).size(),s.listPlayerScores(other).size(),entities.count(),playersInIndex(entities));
  values(s,work,"before_save");values(s,other,"before_save");
  RegistryAccess regs=RegistryAccess.fromRegistryOfRegistries(BuiltInRegistries.REGISTRY);
  try(var storage=new SavedDataStorage(out.resolve("native_scoreboard_data"),DataFixers.getDataFixer(),regs)){
   var packed=s.nativePack();need(packed.scores().size()==4&&packed.objectives().size()==2,"native packing counts");storage.set(ScoreboardSaveData.TYPE,new ScoreboardSaveData(packed));storage.saveAndJoin();
  }
  try(var storage=new SavedDataStorage(out.resolve("native_scoreboard_data"),DataFixers.getDataFixer(),regs)){
   var saved=storage.get(ScoreboardSaveData.TYPE);need(saved!=null,"native saved scoreboard missing");StockPackingBridge restored=new StockPackingBridge();restored.nativeLoad(saved.getData());
   Objective rw=restored.getObjective("diagnostic_work"),ro=restored.getObjective("diagnostic_other");need(rw!=null&&ro!=null&&restored.getDisplayObjective(DisplaySlot.SIDEBAR)==rw,"native objective/slot restore");
   need(holders(restored).equals(holders(s))&&restored.getPlayerScoreInfo(same,rw).value()==8&&restored.getPlayerScoreInfo(ph1,rw).value()==8&&restored.getPlayerScoreInfo(caseVariant,rw).value()==17&&restored.getPlayerScoreInfo(hidden,rw).value()==4&&restored.getPlayerScoreInfo(h,ro).value()==99&&restored.getPlayerScoreInfo(absent,rw)==null,"native restored record identity");
   empty(entities);values(restored,rw,"after_restore");values(restored,ro,"after_restore");
   System.out.printf("STOCK_RESTORE_COUNTS,%d,%d,%d,%d,%d%n",holders(restored).size(),restored.listPlayerScores(rw).size(),restored.listPlayerScores(ro).size(),entities.count(),playersInIndex(entities));
   // Disposable in-memory removal control after readback; persisted file not overwritten.
   restored.resetAllPlayerScores(h);need(restored.getPlayerScoreInfo(same,rw)==null&&restored.getPlayerScoreInfo(h,ro)==null&&restored.getPlayerScoreInfo(caseVariant,rw).value()==17&&holders(restored).size()==2,"exact name reset control");
   empty(entities);System.out.printf("STOCK_RESET_CONTROL,%d,%d,%d,%s,%d%n",holders(restored).size(),entities.count(),playersInIndex(entities),value(restored,h,rw),restored.getPlayerScoreInfo(caseVariant,rw).value());
  }
  System.out.println("NATIVE_SCORE_HOLDER_ARCHIVE_PASS");
 }
}
