import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.densityfunction.*;
import net.minecraft.world.level.levelgen.densityfunction.op.InterpolatedFunction;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import java.nio.file.*;
import java.io.*;
import java.lang.reflect.*;
import java.util.function.Supplier;
public class InterpolationSupportProbe{
 static Object get(Object o,String n)throws Exception{Field f=o.getClass().getDeclaredField(n);f.setAccessible(true);Object v=f.get(o);return v instanceof Holder<?> h?h.value():v;}
 static int count(int min,int max,int cell){return Math.floorDiv(max,cell)-Math.floorDiv(min,cell)+1+(Math.floorMod(max,cell)!=0?1:0);}
 public static void main(String[] args)throws Exception{
  SharedConstants.tryDetectVersion();Bootstrap.bootStrap();if(!SharedConstants.DEBUG_ENABLED||!SharedConstants.DEBUG_ENABLE_FARLANDS)throw new IllegalStateException("flags");
  var lookup=VanillaRegistries.createWorldLookup();var gen=(NoiseBasedChunkGenerator)WorldPresets.createNormalWorldDimensions(lookup).get(LevelStem.OVERWORLD).orElseThrow().generator();var settings=gen.generatorSettings().value();var random=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),20261230L,settings);Field f=NoiseBasedChunkGenerator.class.getDeclaredField("globalFluidPicker");f.setAccessible(true);var fluid=(Aquifer.FluidPicker)((Supplier<?>)f.get(gen)).get();
  var df=settings.noiseRouter().finalDensity();Object n=get(get(get(get(df,"function"),"left"),"left"),"input");if(!(n instanceof InterpolatedFunction interp))throw new IllegalStateException("expected actual native graph node");
  int c=interp.cellSizeXz(),v=interp.cellSizeY();System.out.printf("META,%d,%d,%s%n",c,v,interp.input().getClass().getName());Path out=Paths.get(args[0]);Files.createDirectories(out);
  for(int z:new int[]{-3000000,-3200000})for(int[] a:new int[][]{{1,1},{2,1},{1,2},{2,2}}){
   int wx=a[0],wz=a[1];DensityVolume req=new DensityVolume(wx,384,wz,0,-64,z);int ux=count(0,wx-1,c),uy=count(-64,319,v),uz=count(z,z+wz-1,c);
   DensityVolume lattice=new DensityVolume(ux,uy,uz,0,Math.floorDiv(-64,v)*v,Math.floorDiv(z,c)*c,c,v,c);String tag=z+"_"+wx+"x"+wz;
   try(var noise=new NoiseChunk(random,Beardifier.EMPTY,settings,fluid,Blender.empty(),req);var support=noise.cachingSamplers().get(interp.input()).sampleVolume(lattice);var o=new DataOutputStream(Files.newOutputStream(out.resolve(tag+".lattice")))){
    for(int x=0;x<ux;x++)for(int y=0;y<uy;y++)for(int iz=0;iz<uz;iz++)o.writeInt(Float.floatToRawIntBits(support.get(lattice.indexUnchecked(x,y,iz))));
   }
   try(var noise=new NoiseChunk(random,Beardifier.EMPTY,settings,fluid,Blender.empty(),req);var d=noise.cachingSamplers().get(interp).sampleVolume(req);var o=new DataOutputStream(Files.newOutputStream(out.resolve(tag+".interpolated")))){
    for(int y=0;y<384;y++)o.writeInt(Float.floatToRawIntBits(d.get(req.indexUnchecked(0,y,0))));
   }
   System.out.printf("LATTICE,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d%n",tag,ux,uy,uz,lattice.minBlockX(),lattice.minBlockY(),lattice.minBlockZ(),lattice.stepBlockX(),lattice.stepBlockY(),lattice.stepBlockZ());
  }
  System.out.println("PASS");
 }
}
