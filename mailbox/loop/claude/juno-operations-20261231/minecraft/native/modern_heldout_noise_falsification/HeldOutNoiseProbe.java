import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.densityfunction.*;
import net.minecraft.world.level.levelgen.densityfunction.generator.NoiseFunction;
import net.minecraft.world.level.levelgen.densityfunction.op.InterpolatedFunction;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.levelgen.synth.*;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.util.Mth;
import java.nio.file.*;
import java.util.*;
import java.lang.reflect.*;
import java.util.function.Supplier;
public class HeldOutNoiseProbe {
 static long[] SEEDS={-1,987654321};static int[] XX={-4,0,4},ZZ={-2900000,-2850000,-2800000,0,2800000,2850000,2900000};
 static String h(float v){return JaggedNoiseProbe.h(v);}static String hd(double v){return JaggedNoiseProbe.hd(v);}
 static record Layer(Noise noise,double frequency,float amp){}
 static void finalDensity(Path out,long seed,int x,int z,int width)throws Exception{
  var vol=new DensityVolume(width,384,1,x,-64,z);int[] db=new int[384],sb=new int[384];int nan=0,inf=0;
  try(var noise=new NoiseChunk(OperandChainProbe.random,Beardifier.EMPTY,OperandChainProbe.settings,OperandChainProbe.fluid,Blender.empty(),vol);var density=noise.cachingSamplers().get(OperandChainProbe.settings.noiseRouter().finalDensity()).sampleVolume(vol)){
   for(int i=383;i>=0;i--){float v=density.get(vol.indexUnchecked(0,i,0));db[i]=Float.floatToRawIntBits(v);if(Float.isNaN(v))nan++;if(Float.isInfinite(v))inf++;BlockState b=noise.aquifer().computeSubstance(x,i-64,z,v);if(b==null)b=OperandChainProbe.settings.defaultBlock();sb[i]=Block.BLOCK_STATE_REGISTRY.getId(b);}
  }
  String name=seed+"_"+x+"_"+z+"_"+width;OperandChainProbe.dump(out.resolve(name+".density"),db);OperandChainProbe.dump(out.resolve(name+".states"),sb);System.out.printf("FINAL,%d,%d,%d,%d,%d,%d%n",seed,x,z,width,nan,inf);
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();if(!SharedConstants.DEBUG_ENABLED||!SharedConstants.DEBUG_ENABLE_FARLANDS)throw new IllegalStateException("flags");var lookup=VanillaRegistries.createWorldLookup();var gen=(NoiseBasedChunkGenerator)WorldPresets.createNormalWorldDimensions(lookup).get(LevelStem.OVERWORLD).orElseThrow().generator();OperandChainProbe.settings=gen.generatorSettings().value();Field f=NoiseBasedChunkGenerator.class.getDeclaredField("globalFluidPicker");f.setAccessible(true);OperandChainProbe.fluid=(Aquifer.FluidPicker)((Supplier<?>)f.get(gen)).get();
  Object n=JaggedNoiseProbe.at(OperandChainProbe.settings.noiseRouter().finalDensity(),"function.left.left.input");if(!(n instanceof InterpolatedFunction interp))throw new IllegalStateException("interp");n=JaggedNoiseProbe.at(interp.input(),"left.input.second.second.input.function.input.left.left.input.left.right.input.right.input");if(!(n instanceof NoiseFunction fn)||fn.xzScale()!=1500||fn.yScale()!=0)throw new IllegalStateException("actual noise");
  var key=fn.noise().unwrapKey().orElseThrow();if(!key.identifier().toString().equals("minecraft:jagged"))throw new IllegalStateException("key");Method wrap=GradientNoise.class.getDeclaredMethod("wrap",double.class);wrap.setAccessible(true);Path out=Paths.get(args[0]);Files.createDirectories(out);boolean rev=args.length>1&&args[1].equals("reverse");
  System.out.printf("META,%s,%s,%s,1500,0,42%n",SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS,key.identifier());
  for(int si=0;si<2;si++){long seed=SEEDS[rev?1-si:si];OperandChainProbe.random=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),seed,OperandChainProbe.settings);Object sampler=OperandChainProbe.random.getSampler(fn);if(sampler.getClass().getName().endsWith("SliceFunction$YSampler")){if(JaggedNoiseProbe.fld(sampler.getClass(),"y").getInt(sampler)!=0)throw new IllegalStateException("slice Y");sampler=JaggedNoiseProbe.fld(sampler.getClass(),"input").get(sampler);}if(!(sampler instanceof NoiseFunction.Sampler bound))throw new IllegalStateException("bound type");Noise actual=bound.noise();if(actual!=OperandChainProbe.random.getOrCreateNoise(key)||!(actual instanceof NoiseStack stack))throw new IllegalStateException("actual noise identity");
   Object[] nativeLayers=(Object[])JaggedNoiseProbe.fld(NoiseStack.class,"layers").get(stack);Layer[] layers=new Layer[nativeLayers.length];if(layers.length!=32)throw new IllegalStateException("layers");for(int i=0;i<layers.length;i++){Object l=nativeLayers[i];layers[i]=new Layer((Noise)JaggedNoiseProbe.fld(l.getClass(),"noise").get(l),JaggedNoiseProbe.fld(l.getClass(),"frequency").getDouble(l),JaggedNoiseProbe.fld(l.getClass(),"amplitude").getFloat(l));System.out.printf("LAYER_META,%d,%d,%s,%s,%s%n",seed,i,layers[i].noise.getClass().getName(),hd(layers[i].frequency),h(layers[i].amp));}
   for(int zi=0;zi<ZZ.length;zi++)for(int xi=0;xi<XX.length;xi++){int z=ZZ[rev?ZZ.length-1-zi:zi],x=XX[rev?XX.length-1-xi:xi];double sx=x*1500.0,sz=z*1500.0;float direct=actual.get(sx,0,sz),sum=0;var point=new DensityVolume(1,1,1,x,0,z);int leaf=OperandChainProbe.sample(fn,point,point)[0];
    for(int i=0;i<layers.length;i++){Layer l=layers[i];if(!(l.noise instanceof PerlinNoise p))throw new IllegalStateException("non-perlin layer");double lx=sx*l.frequency,lz=sz*l.frequency;float raw=p.get(lx,0,lz);sum+=raw*l.amp;
     double[] c={lx,0,lz};String[] names={"offsetX","offsetY","offsetZ"};int invalidAxes=0;double offsetZ=0;int floorZ=0;float fracZ=0,fadeZ=0;
     for(int a=0;a<3;a++){double o=(Double)wrap.invoke(null,c[a])+JaggedNoiseProbe.fld(GradientNoise.class,names[a]).getDouble(p);int floor=Mth.floor(o);float frac=(float)(o-floor),fade=Mth.smoothstep(frac);if(!Float.isFinite(fade))invalidAxes++;if(a==2){offsetZ=o;floorZ=floor;fracZ=frac;fadeZ=fade;}}
     System.out.printf("LAYER,%d,%d,%d,%d,%s,%d,%s,%s,%d,%s,%s%n",seed,x,z,i,hd(offsetZ),floorZ,h(fracZ),h(fadeZ),invalidAxes,h(raw),h(sum));
    }
    if(Float.floatToRawIntBits(sum)!=Float.floatToRawIntBits(direct))throw new IllegalStateException("scalar layer accumulation");
    System.out.printf("CASE,%d,%d,%d,%s,%08x%n",seed,x,z,h(direct),leaf);
    for(int width:new int[]{1,2})finalDensity(out,seed,x,z,width);
   }
  }
  System.out.println("PASS");
 }
}
