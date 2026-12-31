import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.WorldDimensions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.Blocks;
import java.util.Locale;
import java.util.TreeMap;
import java.util.Map;
/** Direct exact-build native base-column API probe. Not a client, server, saved-world or final chunk generator. */
public class FarlandsBaseColumnProbe {
  public static void main(String[] args) throws Exception {
    Locale.setDefault(Locale.ROOT); SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
    HolderLookup.Provider lookup = VanillaRegistries.createWorldLookup();
    WorldDimensions worlds=WorldPresets.createNormalWorldDimensions(lookup);
    long seed = Long.parseLong(args[0]);
    int[] coords={0, 2700000, 2800000, 3000000, 12540000, 12550824, 12560000, 12600000, 12700000, 12750000, 12800000, 13000000};
    int[] transverse={-16,0,16};
    @SuppressWarnings("unchecked") ResourceKey<LevelStem>[] keys=new ResourceKey[]{LevelStem.OVERWORLD,LevelStem.NETHER,LevelStem.END};
    String[] dims={"overworld","the_nether","the_end"};
    int[] minY={-64,0,0},height={384,256,256};
    System.out.printf("COLUMN_META,%s,%s,%d,%d%n",SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS,SharedConstants.WORLD_VERSION,SharedConstants.MAX_RENDER_DISTANCE);
    for (int i=0;i<keys.length;i++) {
      LevelStem stem=worlds.get(keys[i]).orElseThrow();
      if (!(stem.generator() instanceof NoiseBasedChunkGenerator gen)) throw new IllegalStateException("not normal noise generator");
      NoiseGeneratorSettings s=gen.generatorSettings().value();
      RandomState r=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),seed,s);
      LevelHeightAccessor acc=LevelHeightAccessor.create(minY[i],height[i]);
      for(int x:coords)for(int z:transverse){
        NoiseColumn col=gen.getBaseColumn(x,z,acc,r);int air=0,water=0,lava=0,other=0;int lowest=Integer.MAX_VALUE,highest=Integer.MIN_VALUE;
        Map<String,Integer> counts=new TreeMap<>();
        for(int y=minY[i];y<minY[i]+height[i];y++){
          BlockState block=col.getBlock(y);String id=BuiltInRegistries.BLOCK.getKey(block.getBlock()).toString();counts.merge(id,1,Integer::sum);
          if(block.isAir()){air++;continue;} if(block.is(Blocks.WATER)){water++;continue;} if(block.is(Blocks.LAVA)){lava++;continue;}
          other++;lowest=Math.min(lowest,y);highest=Math.max(highest,y);
        }
        if(air+water+lava+other!=height[i])throw new IllegalStateException("count mismatch");
        StringBuilder c=new StringBuilder();for(var e:counts.entrySet()){if(c.length()>0)c.append(';');c.append(e.getKey()).append('=').append(e.getValue());}
        System.out.printf("COLUMN_ROW,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%s,%s,%s%n",seed,dims[i],x,z,minY[i],height[i],air,water,lava,other,other==0?"none":Integer.toString(lowest),other==0?"none":Integer.toString(highest),c);
      }
    }
  }
}
