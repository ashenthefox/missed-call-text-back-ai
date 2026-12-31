import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.maps.*;
import net.minecraft.world.level.storage.SavedDataStorage;
import net.minecraft.util.datafix.DataFixers;
import java.nio.file.*;
import java.util.*;
import java.security.MessageDigest;
/** Separate native SavedDataStorage namespaces, exact numeric ID reuse; no world/client/player. */
public class NativeMapStorageScopeProbe {
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 public static void main(String[] args)throws Exception{
  SharedConstants.tryDetectVersion();Bootstrap.bootStrap();Path prior=Paths.get(args[0]),target=Paths.get(args[1]);Files.createDirectory(target);Path copy=target.resolve("copied_archive"),fresh=target.resolve("fresh_namespace");Files.createDirectories(copy);Files.createDirectories(fresh);
  try(var s=Files.walk(prior)){for(Path p:s.toList()){Path q=copy.resolve(prior.relativize(p));if(Files.isDirectory(p))Files.createDirectories(q);else Files.copy(p,q);}}
  var regs=BuiltInRegistries.REGISTRY; // SavedData map codec uses dimension key, primitive fields; no ServerLevel.
  net.minecraft.core.RegistryAccess access=net.minecraft.core.RegistryAccess.fromRegistryOfRegistries(BuiltInRegistries.REGISTRY);
  byte[] old;
  try(var a=new SavedDataStorage(copy,DataFixers.getDataFixer(),access);var b=new SavedDataStorage(fresh,DataFixers.getDataFixer(),access)){
   MapId key=new MapId(0);var archived=a.get(MapItemSavedData.type(key));need(archived!=null,"copied map ID0 missing");old=archived.colors.clone();
   MapId newKey=b.computeIfAbsent(MapIndex.TYPE).getNextMapId();need(newKey.equals(key),"new namespace first ID");
   var unrelated=MapItemSavedData.createFresh(-512,512,(byte)2,false,false,Level.OVERWORLD);unrelated.updateColor(1,1,(byte)99);b.set(MapItemSavedData.type(newKey),unrelated);b.saveAndJoin();
   need(!Arrays.equals(old,unrelated.colors)&&archived!=unrelated,"different namespaces must diverge");
   Files.write(target.resolve("copied_id0.colors.bin"),old);Files.write(target.resolve("fresh_id0.colors.bin"),unrelated.colors);
   System.out.printf("MAP_SCOPE,%d,%d,%s,%s,%d,%d,%d,%d%n",key.id(),newKey.id(),sha(old),sha(unrelated.colors),archived.centerX,archived.centerZ,unrelated.centerX,unrelated.centerZ);
  }
  System.out.println("MAP_STORAGE_SCOPE_PASS");
 }
}
