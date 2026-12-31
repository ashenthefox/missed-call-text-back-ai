import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.dimension.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.chunk.status.*;
import net.minecraft.world.level.storage.LevelResource;
import java.nio.file.Paths;
import java.util.*;
/** Pure official native metadata and stage dependency table; no world, server, game, save creation, storage lock or generation. */
public class NativeFullSavePrereqs{
 static String list(ChunkDependencies d){StringJoiner s=new StringJoiner(";");for(ChunkStatus st:d.asList())s.add(st.getName());return s.toString();}
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();
  System.out.printf("META,%d,%d,%s,%s%n",SharedConstants.WORLD_VERSION,SharedConstants.MAX_RENDER_DISTANCE,SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS);
  for(ChunkStatus st:ChunkStatus.getStatusList())System.out.printf("STATUS,%d,%s,%s,%s%n",st.getIndex(),st.getName(),st.getParent().getName(),st.getChunkType());
  for(String label:new String[]{"generation","loading"}){
   var pyr=label.equals("generation")?ChunkPyramid.GENERATION_PYRAMID:ChunkPyramid.LOADING_PYRAMID;
   for(ChunkStep st:pyr.steps())System.out.printf("STEP,%s,%s,%d,%d,%d,%s,%s%n",label,st.targetStatus().getName(),st.blockStateWriteRadius(),st.directDependencies().getRadius(),st.accumulatedDependencies().getRadius(),list(st.directDependencies()),list(st.accumulatedDependencies()));
  }
  var lookup=VanillaRegistries.createWorldLookup();var worlds=WorldPresets.createNormalWorldDimensions(lookup);
  for(var key:List.of(LevelStem.OVERWORLD,LevelStem.NETHER,LevelStem.END)){
   var stem=worlds.get(key).orElseThrow();var type=stem.type().value();var gen=(NoiseBasedChunkGenerator)stem.generator();var ns=gen.generatorSettings().value().noiseSettings();
   var level=key.equals(LevelStem.OVERWORLD)?Level.OVERWORLD:key.equals(LevelStem.NETHER)?Level.NETHER:Level.END;
   System.out.printf("DIM,%s,%d,%d,%d,%s,%s,%d,%d,%s%n",key.identifier(),type.minY(),type.height(),type.logicalHeight(),type.hasSkyLight(),type.hasCeiling(),ns.minY(),ns.height(),DimensionType.getStorageFolder(level,Paths.get("DISPOSABLE_WORLD")));
  }
  System.out.printf("SAVED_DATA,%s,%s,%s,%s,%s%n",WorldGenSettings.TYPE.id(),LevelResource.LEVEL_DATA_FILE.id(),LevelResource.DATA.id(),LevelResource.PLAYER_DATA_DIR.id(),LevelResource.LOCK_FILE.id());
  System.out.println("PASS_NO_WORLD_CREATED");
 }
}
