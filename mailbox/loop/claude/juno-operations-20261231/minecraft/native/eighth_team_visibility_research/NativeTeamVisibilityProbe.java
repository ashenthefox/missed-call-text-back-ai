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
/** Actual native Scoreboard/Team API, source-derived renderer branch only, no renderer/client or player. */
public final class NativeTeamVisibilityProbe {
 static final String SUBJECT="ExhibitSubjectFixture", SAME="ExhibitSameObserverFixture", OTHER="ExhibitOtherObserverFixture", NONE="ExhibitNoTeamObserverFixture";
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static class StockPackingBridge extends Scoreboard {
  ScoreboardSaveData.Packed nativePack(){return new ScoreboardSaveData.Packed(packObjectives(),packPlayerScores(),packDisplaySlots(),packPlayerTeams());}
  void nativeLoad(ScoreboardSaveData.Packed p){p.objectives().forEach(this::loadObjective);p.scores().forEach(this::loadPlayerScore);p.displaySlots().forEach((slot,name)->setDisplayObjective(slot,getObjective(name)));p.teams().forEach(this::loadPlayerTeam);}
 }
 // Source-derived narrow branch of exact LivingEntityRenderer bytecode, NOT a native renderer invocation.
 // visible means !isInvisibleTo, not raw invisibility. This deliberately models the already-evaluated branch input.
 static boolean branch(PlayerTeam subject,PlayerTeam observer,boolean visible){
  return switch(subject.getNameTagVisibility()){
   case ALWAYS -> visible;
   case NEVER -> false;
   case HIDE_FOR_OTHER_TEAMS -> observer==null?visible:subject.isAlliedTo(observer)&&(subject.canSeeFriendlyInvisibles()||visible);
   case HIDE_FOR_OWN_TEAM -> observer==null?visible:!subject.isAlliedTo(observer)&&visible;
  };
 }
 static void verifyState(StockPackingBridge s,EntityLookup<Entity> idx){
  PlayerTeam a=s.getPlayerTeam("exhibit_a"),b=s.getPlayerTeam("exhibit_b");
  need(a!=null&&b!=null&&s.getPlayersTeam(SUBJECT)==a&&s.getPlayersTeam(SAME)==a&&s.getPlayersTeam(OTHER)==b&&s.getPlayersTeam(NONE)==null,"native membership");
  need(a.getPlayers().equals(Set.of(SUBJECT,SAME))&&b.getPlayers().equals(Set.of(OTHER))&&a.isAlliedTo(a)&&!a.isAlliedTo(b)&&!a.isAlliedTo(null),"native teams alliance");
  need(s.getPlayerScoreInfo(ScoreHolder.forNameOnly(SUBJECT),s.getObjective("exhibit_credit")).value()==17&&s.getTrackedPlayers().size()==1&&s.listPlayerScores(s.getObjective("exhibit_credit")).size()==1,"independent native score");
  need(idx.count()==0&&!idx.getAllEntities().iterator().hasNext(),"independent empty entity lookup");
 }
 static void table(StockPackingBridge s,String phase,EntityLookup<Entity> idx,boolean sweep){
  PlayerTeam a=s.getPlayerTeam("exhibit_a");
  for(Team.Visibility v:Team.Visibility.values()){
   if(!sweep&&v!=a.getNameTagVisibility())continue;
   if(sweep)a.setNameTagVisibility(v);
   need(a.getNameTagVisibility()==v,"native enum setter readback");
   for(boolean friendly:new boolean[]{false,true}){
    if(!sweep&&friendly!=a.canSeeFriendlyInvisibles())continue;
    if(sweep)a.setSeeFriendlyInvisibles(friendly);
    for(String label:new String[]{SAME,OTHER,NONE}){
     PlayerTeam observer=s.getPlayersTeam(label);
     for(boolean vis:new boolean[]{false,true}){
      verifyState(s,idx);
      System.out.printf(Locale.ROOT,"VISIBILITY_ROW,%s,%s,%s,%d,%s,%s,%s,%s,%s,%s,%d,%d,%d%n",phase,v.name(),v.getSerializedName(),v.id,friendly,label,observer==null?"NONE":observer.getName(),a.isAlliedTo(observer),vis,branch(a,observer,vis),17,s.getTrackedPlayers().size(),idx.count());
     }
    }
   }
  }
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();
  Path out=Paths.get(args[0]);Files.createDirectory(out);
  EntityLookup<Entity> idx=new EntityLookup<>();
  StockPackingBridge s=new StockPackingBridge();PlayerTeam a=s.addPlayerTeam("exhibit_a"),b=s.addPlayerTeam("exhibit_b");
  need(s.addPlayerToTeam(SUBJECT,a)&&s.addPlayerToTeam(SAME,a)&&s.addPlayerToTeam(OTHER,b),"native team setup");
  Objective o=s.addObjective("exhibit_credit",ObjectiveCriteria.DUMMY,Component.literal("exhibit credit fixture"),ObjectiveCriteria.RenderType.INTEGER,false,null);
  s.getOrCreatePlayerScore(ScoreHolder.forNameOnly(SUBJECT),o).set(17);verifyState(s,idx);
  table(s,"sweep",idx,true);
  RegistryAccess regs=RegistryAccess.fromRegistryOfRegistries(BuiltInRegistries.REGISTRY);
  for(Team.Visibility v:Team.Visibility.values()){
   a.setNameTagVisibility(v);a.setSeeFriendlyInvisibles(false);
   Path folder=out.resolve(v.name());
   try(var storage=new SavedDataStorage(folder,DataFixers.getDataFixer(),regs)){
    var p=s.nativePack();need(p.teams().size()==2&&p.scores().size()==1,"native packing");storage.set(ScoreboardSaveData.TYPE,new ScoreboardSaveData(p));storage.saveAndJoin();
   }
   try(var storage=new SavedDataStorage(folder,DataFixers.getDataFixer(),regs)){
    var saved=storage.get(ScoreboardSaveData.TYPE);need(saved!=null,"native persisted data");StockPackingBridge restored=new StockPackingBridge();restored.nativeLoad(saved.getData());verifyState(restored,idx);
    need(restored.getPlayerTeam("exhibit_a").getNameTagVisibility()==v&&!restored.getPlayerTeam("exhibit_a").canSeeFriendlyInvisibles(),"native persistence exact");
    table(restored,"restored",idx,false);
   }
  }
  // Native team removal changes membership, not the independent score record.
  s.removePlayerTeam(a);need(s.getPlayersTeam(SUBJECT)==null&&s.getPlayersTeam(SAME)==null&&s.getPlayerScoreInfo(ScoreHolder.forNameOnly(SUBJECT),o).value()==17&&s.getTrackedPlayers().size()==1&&idx.count()==0,"native team removal score control");
  System.out.println("STOCK_TEAM_REMOVAL_SCORE_UNCHANGED,17,1,0");
  System.out.println("NATIVE_TEAM_VISIBILITY_PROBE_PASS");
 }
}
