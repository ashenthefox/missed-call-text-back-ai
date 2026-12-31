import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.nbt.*;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.entity.EntityReference;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.storage.*;
import net.minecraft.world.item.DyeColor;
import java.nio.file.*;
import java.util.*;
/** Fictional authorized shelter move ledger. Native UUID codec records, never actual animal relocation or stock owner changes. */
public final class AuthoredShelterLedger {
 static final UUID DOG_A=new UUID(0,201),DOG_B=new UUID(0,202);
 static final String[] PENS={"REST_A","REST_B","SPARE"};
 static final Map<UUID,Meta> metadata=new HashMap<>();static RegistryAccess regs;
 static record Meta(UUID owner,String name,DyeColor collar){}
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static String text(UUID x){return x==null?"-":x.toString();}
 static class Fixture{
  final String run;final Path out;final UUID[] pens={DOG_A,DOG_B,null};final Set<String> consumed=new HashSet<>();int seq=0,moves=0;
  Fixture(String run,Path out)throws Exception{this.run=run;this.out=out;Files.createDirectory(out);row("AUTHORED_SHELTER_SETUP","-",false,null,-1,-1,"setup",false);}
  void row(String phase,String event,boolean authorized,UUID dog,int from,int to,String reason,boolean predicted)throws Exception{
   need(!Objects.equals(pens[0],pens[1])&&new HashSet<>(Arrays.asList(pens)).containsAll(List.of(DOG_A,DOG_B))&&Arrays.stream(pens).filter(Objects::isNull).count()==1,"fictional safe record occupancy");
   TagValueOutput value=TagValueOutput.createWithContext(ProblemReporter.DISCARDING,regs);
   value.putString("scope","AUTHORED_FICTION_SHELTER_LEDGER");value.putString("run",run);value.putInt("sequence",seq);value.putString("phase",phase);value.putString("event",event);value.putBoolean("authorized",authorized);value.putString("dog",text(dog));value.putInt("from",from);value.putInt("to",to);value.putString("reason",reason);value.putBoolean("predicted_move",predicted);value.putInt("move_count",moves);
   for(int i=0;i<3;i++)if(pens[i]!=null)value.store(PENS[i],UUIDUtil.CODEC,pens[i]);
   for(UUID p:List.of(DOG_A,DOG_B)){Meta m=metadata.get(p);var child=value.child(p.equals(DOG_A)?"DOG_A":"DOG_B");child.store("UUID",UUIDUtil.CODEC,p);EntityReference.store(EntityReference.<LivingEntity>of(m.owner),child,"Owner");child.store("CollarColor",DyeColor.LEGACY_ID_CODEC,m.collar);child.store("CustomName",ComponentSerialization.CODEC,Component.literal(m.name));}
   Path file=out.resolve(String.format(Locale.ROOT,"%03d.dat",seq));NbtIo.writeCompressed(value.buildResult(),file);
   ValueInput read=TagValueInput.create(ProblemReporter.DISCARDING,regs,NbtIo.readCompressed(file,NbtAccounter.unlimitedHeap()));
   for(int i=0;i<3;i++)need(Objects.equals(read.read(PENS[i],UUIDUtil.CODEC).orElse(null),pens[i]),"native UUID codec ledger readback");
   for(UUID p:List.of(DOG_A,DOG_B)){ValueInput v=read.childOrEmpty(p.equals(DOG_A)?"DOG_A":"DOG_B");Meta m=metadata.get(p);EntityReference<LivingEntity> owner=EntityReference.read(v,"Owner");need(p.equals(v.read("UUID",UUIDUtil.CODEC).orElseThrow())&&owner.getUUID().equals(m.owner)&&v.read("CollarColor",DyeColor.LEGACY_ID_CODEC).orElseThrow()==m.collar&&v.read("CustomName",ComponentSerialization.CODEC).orElseThrow().getString().equals(m.name),"immutable native codec metadata");}
   System.out.printf(Locale.ROOT,"SHELTER_ROW,%s,%d,%s,%s,%s,%s,%d,%d,%s,%s,%d,%s,%s,%s%n",run,seq++,phase,event,authorized,text(dog),from,to,reason,predicted,moves,text(pens[0]),text(pens[1]),text(pens[2]));
  }
  void move(String e,boolean authorized,UUID dog,int from,int to)throws Exception{
   String reason;
   if(!authorized)reason="fictional_authorization_required";
   else if(consumed.contains(e))reason="duplicate_event";
   else if(from<0||to<0||from>=3||to>=3||from==to)reason="invalid_pen";
   else if(!metadata.containsKey(dog)||!dog.equals(pens[from]))reason="identity_or_source_mismatch";
   else if(pens[to]!=null)reason="destination_occupied";
   else reason="authorized_recorded_move";
   boolean valid=reason.equals("authorized_recorded_move");
   row("PREDICT_BEFORE_AUTHORED_MOVE",e,authorized,dog,from,to,reason,valid);
   if(valid){need(consumed.add(e),"idempotence");pens[from]=null;pens[to]=dog;moves++;row("AUTHORED_EXPLICIT_LEDGER_MOVE",e,authorized,dog,from,to,reason,true);}
   row("OBSERVED_NATIVE_CODEC_LEDGER_READBACK",e,authorized,dog,from,to,reason,valid);
  }
  void run()throws Exception{
   move("no_permission",false,DOG_A,0,2);
   move("wrong_identity",true,DOG_B,0,2);
   move("occupied",true,DOG_A,0,1);
   move("move1",true,DOG_A,0,2);
   move("move1",true,DOG_B,1,0);
   move("stale_source",true,DOG_A,0,1);
   move("move2",true,DOG_B,1,0);
   move("invalid_same_pen",true,DOG_B,0,0);
   move("move3",true,DOG_A,2,1);
   move("move3",true,DOG_A,1,2);
   need(pens[0].equals(DOG_B)&&pens[1].equals(DOG_A)&&pens[2]==null&&moves==3,"paired pen records swapped exactly");
   row("FIXTURE_COMPLETE","-",false,null,-1,-1,"complete",false);
  }
 }
 static void load(Path p)throws Exception{
  ValueInput v=TagValueInput.create(ProblemReporter.DISCARDING,regs,NbtIo.readCompressed(p,NbtAccounter.unlimitedHeap()));
  UUID id=v.read("UUID",UUIDUtil.CODEC).orElseThrow();EntityReference<LivingEntity> owner=EntityReference.read(v,"Owner");
  metadata.put(id,new Meta(owner.getUUID(),v.read("CustomName",ComponentSerialization.CODEC).orElseThrow().getString(),v.read("CollarColor",DyeColor.LEGACY_ID_CODEC).orElseThrow()));
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();regs=RegistryAccess.fromRegistryOfRegistries(BuiltInRegistries.REGISTRY);
  Path input=Paths.get(args[0]),out=Paths.get(args[1]);Files.createDirectory(out);
  load(input.resolve("same_name_collar_a.dat"));load(input.resolve("same_name_collar_b.dat"));
  need(metadata.size()==2&&metadata.get(DOG_A).name.equals(metadata.get(DOG_B).name)&&metadata.get(DOG_A).collar==metadata.get(DOG_B).collar&&!metadata.get(DOG_A).owner.equals(metadata.get(DOG_B).owner),"actual prior native metadata codec source records");
  new Fixture("run1",out.resolve("run1")).run();new Fixture("run2",out.resolve("run2")).run();
  System.out.println("AUTHORED_SHELTER_LEDGER_PASS");
 }
}
