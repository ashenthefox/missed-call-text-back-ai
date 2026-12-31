import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import java.nio.file.*;
import java.io.*;
import java.util.function.Supplier;
public class DensityVolumeIsolation {
 public static void main(String[] args)throws Exception{
  SharedConstants.tryDetectVersion();Bootstrap.bootStrap();
  if(!SharedConstants.DEBUG_ENABLED||!SharedConstants.DEBUG_ENABLE_FARLANDS)throw new IllegalStateException("exact debug flags");
  var lookup=VanillaRegistries.createWorldLookup();var worlds=WorldPresets.createNormalWorldDimensions(lookup);var gen=(NoiseBasedChunkGenerator)worlds.get(LevelStem.OVERWORLD).orElseThrow().generator();var settings=gen.generatorSettings().value();var random=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),20261230L,settings);
  var f=NoiseBasedChunkGenerator.class.getDeclaredField("globalFluidPicker");f.setAccessible(true);var fluid=(Aquifer.FluidPicker)((Supplier<?>)f.get(gen)).get();
  Path out=Paths.get(args[0]);Files.createDirectories(out);
  for(int z:new int[]{-3000000,-3200000})for(int width:new int[]{1,16})for(boolean empty:new boolean[]{false,true}){
   var volume=new DensityVolume(width,384,width,0,-64,z);int[] sb=new int[384],db=new int[384];
   try(var noise=new NoiseChunk(random,empty?Beardifier.EMPTY:null,settings,fluid,Blender.empty(),volume);var density=noise.cachingSamplers().get(settings.noiseRouter().finalDensity()).sampleVolume(volume)){
    for(int i=383;i>=0;i--){float v=density.get(volume.indexUnchecked(0,i,0));db[i]=Float.floatToRawIntBits(v);BlockState b=noise.aquifer().computeSubstance(0,i-64,z,v);if(b==null)b=settings.defaultBlock();sb[i]=Block.BLOCK_STATE_REGISTRY.getId(b);}
   }
   String label=z+"_"+width+"_"+(empty?"empty":"null");try(var d=new DataOutputStream(Files.newOutputStream(out.resolve(label+".density"))); var s=new DataOutputStream(Files.newOutputStream(out.resolve(label+".states")))){for(int i=0;i<384;i++){d.writeInt(db[i]);s.writeInt(sb[i]);}}
   System.out.printf("ROW,%s%n",label);
  }
  System.out.println("PASS");
 }
}
