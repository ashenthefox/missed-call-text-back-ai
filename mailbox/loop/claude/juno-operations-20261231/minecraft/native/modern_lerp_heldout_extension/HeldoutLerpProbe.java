import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.densityfunction.generator.NoiseFunction;
import net.minecraft.world.level.levelgen.densityfunction.op.InterpolatedFunction;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.levelgen.synth.*;
import net.minecraft.util.Mth;
import java.lang.reflect.*;
import java.util.*;
public final class HeldoutLerpProbe{
 static long[] SEEDS={17,-98765,123456789,9223372036854775807L};static int[] XX={-4,0,4},ZZ={-2950000,-2900000,-2875000,-2850000,-2825000,-2800000,0,2800000,2825000,2850000,2875000,2900000,2950000};
 static Field fld(Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f;}
 static Method met(Class<?> c,String n,Class<?>... a)throws Exception{Method m=c.getDeclaredMethod(n,a);m.setAccessible(true);return m;}
 static void need(boolean b,String s){if(!b)throw new IllegalStateException(s);}
 static String h(float v){return String.format(Locale.ROOT,"%08x",Float.floatToRawIntBits(v));}static String hd(double v){return String.format(Locale.ROOT,"%016x",Double.doubleToRawLongBits(v));}
 static boolean bits(float a,float b){return Float.floatToRawIntBits(a)==Float.floatToRawIntBits(b);}
 static boolean equivalent(float a,float b){return bits(a,b)||Float.isNaN(a)&&Float.isNaN(b);}
 static Method perm,grad,wrap,sample;static Object[] gradients;static int[][] coefficients;
 static int per(PerlinNoise p,int i)throws Exception{return (Integer)perm.invoke(p,i);}
 static String key(long seed,int x,int z,int layer){return seed+","+x+","+z+","+layer;}
 static float lerp(String k,String stage,float t,float a,float b){float delta=b-a;float product=t*delta;float mirror=a+product;float nativeValue=Mth.lerp(t,a,b);need(equivalent(mirror,nativeValue),"native lerp mirror mismatch "+k+" "+stage);System.out.printf("LERP,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s%n",k,stage,h(t),h(a),h(b),h(delta),h(product),h(mirror),h(nativeValue),hd((double)t*(double)delta));return nativeValue;}
 static void inspect(long seed,int x,int z,int layer,PerlinNoise p,double freq)throws Exception{
  String k=key(seed,x,z,layer);double[] coords={x*1500.0*freq,0,z*1500.0*freq};double[] o=new double[3];int[] floor=new int[3];float[] f=new float[3],fade=new float[3];String[] names={"offsetX","offsetY","offsetZ"};
  for(int a=0;a<3;a++){o[a]=(Double)wrap.invoke(null,coords[a])+fld(GradientNoise.class,names[a]).getDouble(p);floor[a]=Mth.floor(o[a]);f[a]=(float)(o[a]-floor[a]);fade[a]=Mth.smoothstep(f[a]);System.out.printf("AXIS,%s,%d,%s,%s,%d,%s,%s%n",k,a,hd(coords[a]),hd(o[a]),floor[a],h(f[a]),h(fade[a]));}
  int p0=per(p,floor[0]),p1=per(p,floor[0]+1),p00=per(p,p0+floor[1]),p01=per(p,p0+floor[1]+1),p10=per(p,p1+floor[1]),p11=per(p,p1+floor[1]+1);int[] xy={p00,p10,p01,p11};float[] g=new float[8];
  for(int cz=0;cz<2;cz++)for(int cy=0;cy<2;cy++)for(int cx=0;cx<2;cx++){int j=cz*4+cy*2+cx;int hash=per(p,xy[cy*2+cx]+floor[2]+cz),gi=hash&15;float fx=f[0]-cx,fy=f[1]-cy,fz=f[2]-cz;int[] gc=coefficients[gi];float tx=gc[0]*fx,ty=gc[1]*fy,tz=gc[2]*fz,partial=tx+ty,mirror=partial+tz;g[j]=(Float)grad.invoke(null,hash,fx,fy,fz);need(equivalent(mirror,g[j]),"native grad mirror mismatch");System.out.printf("CORNER,%s,%d,%d,%d,%d,%d,%d,%d,%d,%s,%s,%s,%s,%s,%s,%s,%s,%s%n",k,j,cx,cy,cz,hash,gi,gc[0],gc[1],h(fx),h(fy),h(fz),h(tx),h(ty),h(tz),h(partial),h(mirror),h(g[j]));}
  float l00=lerp(k,"X00",fade[0],g[0],g[1]),l10=lerp(k,"X10",fade[0],g[2],g[3]),l01=lerp(k,"X01",fade[0],g[4],g[5]),l11=lerp(k,"X11",fade[0],g[6],g[7]);
  float lo=lerp(k,"Y0",fade[1],l00,l10),hi=lerp(k,"Y1",fade[1],l01,l11);float loNative=Mth.lerp2(fade[0],fade[1],g[0],g[1],g[2],g[3]),hiNative=Mth.lerp2(fade[0],fade[1],g[4],g[5],g[6],g[7]);need(equivalent(lo,loNative)&&equivalent(hi,hiNative),"native lerp2 mismatch");
  float v=lerp(k,"Z",fade[2],lo,hi),native3=Mth.lerp3(fade[0],fade[1],fade[2],g[0],g[1],g[2],g[3],g[4],g[5],g[6],g[7]);float nativeSample=(Float)sample.invoke(p,floor[0],floor[1],floor[2],f[0],f[1],f[2],f[1]),nativeRaw=p.get(coords[0],coords[1],coords[2]);need(equivalent(v,native3)&&bits(native3,nativeSample)&&bits(nativeSample,nativeRaw),"exact native lerp3/sample/scalar mismatch "+k);
  System.out.printf("RESULT,%s,%s,%s,%s,%s,%s,%s,%s,%s%n",k,h(loNative),h(hiNative),h(v),h(native3),h(nativeSample),h(nativeRaw),Float.isFinite(fade[2]),Float.isFinite(nativeRaw));
 }
 public static void main(String[] args)throws Exception{Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();need(SharedConstants.DEBUG_ENABLED&&SharedConstants.DEBUG_ENABLE_FARLANDS,"flags");var lookup=VanillaRegistries.createWorldLookup();var gen=(NoiseBasedChunkGenerator)WorldPresets.createNormalWorldDimensions(lookup).get(LevelStem.OVERWORLD).orElseThrow().generator();OperandChainProbe.settings=gen.generatorSettings().value();Object n=JaggedNoiseProbe.at(OperandChainProbe.settings.noiseRouter().finalDensity(),"function.left.left.input");need(n instanceof InterpolatedFunction,"interp");n=JaggedNoiseProbe.at(((InterpolatedFunction)n).input(),"left.input.second.second.input.function.input.left.left.input.left.right.input.right.input");need(n instanceof NoiseFunction,"native leaf");NoiseFunction fn=(NoiseFunction)n;need(fn.xzScale()==1500&&fn.yScale()==0,"native scale");var k=fn.noise().unwrapKey().orElseThrow();need(k.identifier().toString().equals("minecraft:jagged"),"registered jagged");
  perm=met(GradientNoise.class,"permute",int.class);grad=met(GradientNoise.class,"gradDot",int.class,float.class,float.class,float.class);wrap=met(GradientNoise.class,"wrap",double.class);sample=met(PerlinNoise.class,"sampleAndLerp",int.class,int.class,int.class,float.class,float.class,float.class,float.class);gradients=(Object[])fld(GradientNoise.class,"GRADIENT").get(null);coefficients=new int[gradients.length][3];need(gradients.length==16,"gradient table");for(int i=0;i<16;i++){Object g=gradients[i];coefficients[i][0]=fld(g.getClass(),"x").getInt(g);coefficients[i][1]=fld(g.getClass(),"y").getInt(g);coefficients[i][2]=fld(g.getClass(),"z").getInt(g);System.out.printf("GRAD,%d,%d,%d,%d%n",i,coefficients[i][0],coefficients[i][1],coefficients[i][2]);}
  boolean reverse=args.length>0&&args[0].equals("reverse");System.out.printf("META,%s,%s,%s,312%n",SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS,k.identifier());for(int si=0;si<SEEDS.length;si++){long seed=SEEDS[reverse?SEEDS.length-1-si:si];OperandChainProbe.random=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),seed,OperandChainProbe.settings);Object sampler=OperandChainProbe.random.getSampler(fn);if(sampler.getClass().getName().endsWith("SliceFunction$YSampler")){need(fld(sampler.getClass(),"y").getInt(sampler)==0,"native slice Y");sampler=fld(sampler.getClass(),"input").get(sampler);}need(sampler instanceof NoiseFunction.Sampler,"native bound");Noise actual=((NoiseFunction.Sampler)sampler).noise();need(actual==OperandChainProbe.random.getOrCreateNoise(k)&&actual instanceof NoiseStack,"native noise identity");Object[] layers=(Object[])fld(NoiseStack.class,"layers").get(actual);need(layers.length==32,"native layers");
   for(int li=0;li<2;li++){int layer=reverse?31-li:30+li;Object l=layers[layer];Object noise=fld(l.getClass(),"noise").get(l);need(noise instanceof PerlinNoise,"native constituent");PerlinNoise p=(PerlinNoise)noise;double freq=fld(l.getClass(),"frequency").getDouble(l);byte[] perms=(byte[])fld(GradientNoise.class,"perms").get(p);need(perms.length==256,"native permutation size");System.out.printf("LAYER_META,%d,%d,%s,%s%n",seed,layer,hd(freq),HexFormat.of().formatHex(perms));for(int zi=0;zi<ZZ.length;zi++)for(int xi=0;xi<XX.length;xi++)inspect(seed,XX[reverse?2-xi:xi],ZZ[reverse?ZZ.length-1-zi:zi],layer,p,freq);}
  }System.out.println("PASS");}
}
