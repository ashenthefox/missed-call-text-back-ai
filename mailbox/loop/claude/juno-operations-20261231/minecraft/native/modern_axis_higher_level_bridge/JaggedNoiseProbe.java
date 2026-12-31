import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.densityfunction.*;
import net.minecraft.world.level.levelgen.densityfunction.generator.NoiseFunction;
import net.minecraft.world.level.levelgen.densityfunction.op.InterpolatedFunction;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.levelgen.synth.*;
import net.minecraft.util.Mth;
import java.nio.file.*;
import java.util.*;
import java.lang.reflect.*;
import java.util.function.Supplier;
public class JaggedNoiseProbe{
 static record LocalLayer(Noise noise,double frequency,float amplitude){}
 static String h(float v){return String.format(Locale.ROOT,"%08x",Float.floatToRawIntBits(v));}
 static String hd(double v){return String.format(Locale.ROOT,"%016x",Double.doubleToRawLongBits(v));}
 static Field fld(Class<?> c,String k)throws Exception{Field f=c.getDeclaredField(k);f.setAccessible(true);return f;}
 static Object at(Object n,String path)throws Exception{for(String k:path.split("\\."))n=OperandChainProbe.get(n,k);return n;}
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();if(!SharedConstants.DEBUG_ENABLED||!SharedConstants.DEBUG_ENABLE_FARLANDS)throw new IllegalStateException("flags");
  var lookup=VanillaRegistries.createWorldLookup();var gen=(NoiseBasedChunkGenerator)WorldPresets.createNormalWorldDimensions(lookup).get(LevelStem.OVERWORLD).orElseThrow().generator();OperandChainProbe.settings=gen.generatorSettings().value();OperandChainProbe.random=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),20261230L,OperandChainProbe.settings);Field f=NoiseBasedChunkGenerator.class.getDeclaredField("globalFluidPicker");f.setAccessible(true);OperandChainProbe.fluid=(Aquifer.FluidPicker)((Supplier<?>)f.get(gen)).get();
  Object n=at(OperandChainProbe.settings.noiseRouter().finalDensity(),"function.left.left.input");if(!(n instanceof InterpolatedFunction interp))throw new IllegalStateException("interp");
  n=at(interp.input(),"left.input.second.second.input.function.input.left.left.input.left.right.input.right.input");if(!(n instanceof NoiseFunction fn))throw new IllegalStateException("noise");
  var key=fn.noise().unwrapKey().orElseThrow();Object samp=OperandChainProbe.random.getSampler(fn);if(samp.getClass().getName().endsWith("SliceFunction$YSampler")){if(fld(samp.getClass(),"y").getInt(samp)!=0)throw new IllegalStateException("unexpected native slice y");samp=fld(samp.getClass(),"input").get(samp);}if(!(samp instanceof NoiseFunction.Sampler bound))throw new IllegalStateException("unexpected actual bound sampler "+samp.getClass());
  Noise actual=bound.noise();if(actual!=OperandChainProbe.random.getOrCreateNoise(key)||!(actual instanceof NoiseStack stack))throw new IllegalStateException("bound noise identity/type");
  Object[] nativeLayers=(Object[])fld(NoiseStack.class,"layers").get(stack);LocalLayer[] layers=new LocalLayer[nativeLayers.length];for(int i=0;i<layers.length;i++){Object o=nativeLayers[i];layers[i]=new LocalLayer((Noise)fld(o.getClass(),"noise").get(o),fld(o.getClass(),"frequency").getDouble(o),fld(o.getClass(),"amplitude").getFloat(o));}
  Method wrap=GradientNoise.class.getDeclaredMethod("wrap",double.class);wrap.setAccessible(true);
  Method interpFn=PerlinNoise.class.getDeclaredMethod("sampleAndLerp",int.class,int.class,int.class,float.class,float.class,float.class,float.class);interpFn.setAccessible(true);
  System.out.printf("META,%s,%s,%s,%.17g,%.17g,%s,%d%n",SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS,key.identifier(),fn.xzScale(),fn.yScale(),actual.getClass().getName(),layers.length);
  if(fn.xzScale()!=1500||fn.yScale()!=0||!key.identifier().toString().equals("minecraft:jagged"))throw new IllegalStateException("actual registered mapping");
  for(int i=0;i<layers.length;i++)System.out.printf("LAYER_META,%d,%s,%s,%s%n",i,layers[i].noise().getClass().getName(),hd(layers[i].frequency()),h(layers[i].amplitude()));
  for(int z:new int[]{0,-3000000,-3200000})for(int x:new int[]{0,4}){
   double sx=x*fn.xzScale(),sy=0,sz=z*fn.xzScale();var vol=new DensityVolume(1,1,1,x,0,z);float scalar=actual.get(sx,sy,sz),scalar2=actual.get(sx,sz),uncached=OperandChainProbe.random.sampleBlockValueUncached(fn,x,0,z);
   int[] nativeVolume=OperandChainProbe.sample(fn,vol,vol);DensityBuffer acc=DensityBuffer.createUnpooled(1);acc.fill(0);float sa=0;for(int i=0;i<layers.length;i++){var layer=layers[i];double freq=layer.frequency(),lx=sx*freq,ly=sy*freq,lz=sz*freq;float value=layer.noise().get(lx,ly,lz);sa+=layer.amplitude()*value;
    DensityBuffer one=DensityBuffer.createUnpooled(1);one.fill(0);layer.noise().addToVolume(one,vol,fn.xzScale()*freq,fn.yScale()*freq,1);layer.noise().addToVolume(acc,vol,fn.xzScale()*freq,fn.yScale()*freq,layer.amplitude());
    System.out.printf("LAYER,%d,%d,%d,%s,%s,%s,%s,%s,%s,%s%n",x,z,i,hd(lx),hd(ly),hd(lz),h(value),h(one.get(0)),h(sa),h(acc.get(0)));
    if(layer.noise() instanceof PerlinNoise p){double[] coords={lx,ly,lz},wrapped=new double[3],offset=new double[3];int[] floor=new int[3];float[] frac=new float[3],fade=new float[3];String[] names={"offsetX","offsetY","offsetZ"};
     for(int a=0;a<3;a++){wrapped[a]=(Double)wrap.invoke(null,coords[a]);offset[a]=wrapped[a]+fld(GradientNoise.class,names[a]).getDouble(p);floor[a]=Mth.floor(offset[a]);frac[a]=(float)(offset[a]-floor[a]);fade[a]=Mth.smoothstep(frac[a]);}
     float direct=(Float)interpFn.invoke(p,floor[0],floor[1],floor[2],frac[0],frac[1],frac[2],frac[1]);if(Float.floatToRawIntBits(direct)!=Float.floatToRawIntBits(value))throw new IllegalStateException("native source route mismatch");
     for(int a=0;a<3;a++)System.out.printf("AXIS,%d,%d,%d,%d,%s,%s,%d,%s,%s%n",x,z,i,a,hd(wrapped[a]),hd(offset[a]),floor[a],h(frac[a]),h(fade[a]));
    }
   }
   if(Float.floatToRawIntBits(sa)!=Float.floatToRawIntBits(scalar)||Float.floatToRawIntBits(acc.get(0))!=nativeVolume[0])throw new IllegalStateException("native layer recombination mismatch");
   System.out.printf("CASE,%d,%d,%s,%s,%s,%s,%s,%s,%08x,%s,%s%n",x,z,hd(sx),hd(sy),hd(sz),h(scalar),h(scalar2),h(uncached),nativeVolume[0],h(sa),h(acc.get(0)));
  }
  System.out.println("PASS");
 }
}
