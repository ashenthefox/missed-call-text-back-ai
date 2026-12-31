import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.resources.ResourceKey;
import java.util.Locale;
/** Original tiny diagnostic: invoke exact native density sampler. Not a world, chunk or footage generator. */
public class FarlandsDensityProbe {
  public static void main(String[] args) throws Exception {
    Locale.setDefault(Locale.ROOT); SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
    HolderLookup.Provider lookup = VanillaRegistries.createWorldLookup();
    long seed = Long.parseLong(args[0]);
    int[] coords = {0, 2_700_000, 2_800_000, 3_000_000, 12_540_000, 12_550_824, 12_560_000, 12_600_000, 12_700_000, 12_750_000, 12_800_000, 13_000_000};
    @SuppressWarnings("unchecked") ResourceKey<NoiseGeneratorSettings>[] keys = new ResourceKey[]{NoiseGeneratorSettings.OVERWORLD,NoiseGeneratorSettings.NETHER,NoiseGeneratorSettings.END};
    String[] dims={"overworld","the_nether","the_end"};
    int[] minY={-64,0,0},maxY={319,255,255};
    System.out.printf("PROBE_META,%s,%s,%d,%d%n",SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS,SharedConstants.WORLD_VERSION,SharedConstants.MAX_RENDER_DISTANCE);
    for (int i=0;i<keys.length;i++) {
      NoiseGeneratorSettings s=lookup.lookupOrThrow(Registries.NOISE_SETTINGS).getOrThrow(keys[i]).value();
      RandomState r=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),seed,s);
      for(int x:coords){
        int count=0,positive=0,nonfinite=0; float min=Float.POSITIVE_INFINITY,max=Float.NEGATIVE_INFINITY;
        // Sample same y/z grid, do not claim interpolation or final block occupancy.
        for(int z=-16;z<=16;z+=8)for(int y=minY[i];y<=maxY[i];y+=8){
          float n=r.sampleBlockValueUncached(s.noiseRouter().finalDensity(),x,y,z);
          count++; if(!Float.isFinite(n)){nonfinite++;continue;} if(n>0)positive++;
          min=Math.min(min,n);max=Math.max(max,n);
        }
        System.out.printf("PROBE_ROW,%d,%s,%d,%d,%d,%d,%.9g,%.9g%n",seed,dims[i],x,count,positive,nonfinite,min,max);
      }
    }
  }
}
