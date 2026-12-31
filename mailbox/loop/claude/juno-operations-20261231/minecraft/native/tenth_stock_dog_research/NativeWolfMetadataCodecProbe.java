import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.nbt.*;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.entity.*;
import net.minecraft.world.level.storage.*;
import net.minecraft.world.item.DyeColor;
import java.nio.file.*;
import java.util.*;
/** Native modern metadata codecs/storage, not a Wolf object or actual game/client/server/owner. */
public final class NativeWolfMetadataCodecProbe {
 static final UUID A=new UUID(0,101),B=new UUID(0,102),DOG1=new UUID(0,201),DOG2=new UUID(0,202),DOG3=new UUID(0,203);
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static record Rec(String id,UUID animal,UUID owner,DyeColor collar,String name,boolean sitting){}
 static void test(Path out,RegistryAccess regs,EntityLookup<Entity> empty,Rec r)throws Exception{
  TagValueOutput value=TagValueOutput.createWithContext(ProblemReporter.DISCARDING,regs);
  value.store("UUID",UUIDUtil.CODEC,r.animal);
  EntityReference<LivingEntity> ref=r.owner==null?null:EntityReference.of(r.owner);
  EntityReference.store(ref,value,"Owner");
  if(r.collar!=null)value.store("CollarColor",DyeColor.LEGACY_ID_CODEC,r.collar);
  if(r.name!=null)value.store("CustomName",ComponentSerialization.CODEC,Component.literal(r.name));
  value.putBoolean("Sitting",r.sitting);
  Path p=out.resolve(r.id+".dat");NbtIo.writeCompressed(value.buildResult(),p);
  CompoundTag nativeTag=NbtIo.readCompressed(p,NbtAccounter.unlimitedHeap());
  ValueInput in=TagValueInput.create(ProblemReporter.DISCARDING,regs,nativeTag);
  UUID dog=in.read("UUID",UUIDUtil.CODEC).orElseThrow();
  EntityReference<LivingEntity> own=EntityReference.readWithOldOwnerConversion(in,"Owner",null); // modern UUID/missing only; no legacy username conversion
  DyeColor color=in.read("CollarColor",DyeColor.LEGACY_ID_CODEC).orElse(DyeColor.RED); // source Wolf default
  String name=in.read("CustomName",ComponentSerialization.CODEC).map(Component::getString).orElse("-");
  boolean sit=in.getBooleanOr("Sitting",false);
  need(dog.equals(r.animal)&&Objects.equals(own==null?null:own.getUUID(),r.owner)&&color==(r.collar==null?DyeColor.RED:r.collar)&&name.equals(r.name==null?"-":r.name)&&sit==r.sitting,"native metadata roundtrip");
  UUIDLookup<Entity> lookup=empty::getEntity;
  need(empty.count()==0&&(own==null||own.getEntity(lookup,LivingEntity.class)==null),"independent empty native owner lookup");
  need(own==null||own.equals(ref),"native owner reference equality");
  System.out.printf("MODERN_WOLF_CODEC_ROW,%s,%s,%s,%s,%d,%s,%s,%s,%d%n",r.id,dog,own==null?"-":own.getUUID(),color.getName(),color.getId(),name,sit,own!=null,empty.count());
 }
 public static void main(String[]args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();Path out=Paths.get(args[0]);Files.createDirectory(out);
  RegistryAccess regs=RegistryAccess.fromRegistryOfRegistries(BuiltInRegistries.REGISTRY);
  EntityLookup<Entity> empty=new EntityLookup<>();
  test(out,regs,empty,new Rec("same_name_collar_a",DOG1,A,DyeColor.BLUE,"GardenDogFixture",true));
  test(out,regs,empty,new Rec("same_name_collar_b",DOG2,B,DyeColor.BLUE,"GardenDogFixture",true));
  test(out,regs,empty,new Rec("same_owner_distinct_dog",DOG3,A,DyeColor.BLUE,"GardenDogFixture",true));
  test(out,regs,empty,new Rec("same_dog_recolored_renamed",DOG1,A,DyeColor.GREEN,"RenamedDogFixture",false));
  test(out,regs,empty,new Rec("missing_owner_default_collar",new UUID(0,204),null,null,null,false));
  System.out.println("NATIVE_MODERN_WOLF_METADATA_CODECS_PASS");
 }
}
