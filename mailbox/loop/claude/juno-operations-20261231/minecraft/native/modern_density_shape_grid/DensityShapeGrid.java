import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.densityfunction.*;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import java.nio.file.*;
import java.io.*;
import java.util.*;
import java.util.function.Supplier;
import java.lang.reflect.*;
public class DensityShapeGrid {
 static int[] W={1,2,4,8,16};static int[] Z={-3000000,-3200000};
 static RandomState random;static NoiseGeneratorSettings settings;static Aquifer.FluidPicker fluid;
 static void dump(Path p,int[] a)throws Exception{try(var out=new DataOutputStream(Files.newOutputStream(p))){for(int i:a)out.writeInt(i);}}
 static record Snapshot(int[] raw,int[] states,int nans){}
 static Snapshot eval(DensityFunction fn,int z,int wx,int wz,boolean blocks)throws Exception{
  var volume=new DensityVolume(wx,384,wz,0,-64,z);int[] sb=new int[384],db=new int[384];int nan=0;
  try(var noise=new NoiseChunk(random,Beardifier.EMPTY,settings,fluid,Blender.empty(),volume);var density=noise.cachingSamplers().get(fn).sampleVolume(volume)){
   for(int i=383;i>=0;i--){float v=density.get(volume.indexUnchecked(0,i,0));db[i]=Float.floatToRawIntBits(v);if(Float.isNaN(v))nan++;if(blocks){BlockState b=noise.aquifer().computeSubstance(0,i-64,z,v);if(b==null)b=settings.defaultBlock();sb[i]=Block.BLOCK_STATE_REGISTRY.getId(b);}}
  }return new Snapshot(db,sb,nan);
 }
 static record Node(String path,DensityFunction f,int depth){}
 static List<Node> children(Node n)throws Exception{
  List<Node> out=new ArrayList<>();Field[] ff=n.f.getClass().getDeclaredFields();Arrays.sort(ff,Comparator.comparing(Field::getName));
  for(Field f:ff){if(Modifier.isStatic(f.getModifiers()))continue;if(!(DensityFunction.class.isAssignableFrom(f.getType())||Holder.class.isAssignableFrom(f.getType())))continue;f.setAccessible(true);Object val=f.get(n.f);if(val instanceof Holder<?> h)val=h.value();if(val instanceof DensityFunction d)out.add(new Node(n.path+"."+f.getName(),d,n.depth+1));}
  return out;
 }
 static void graph(Path out)throws Exception{
  ArrayDeque<Node> queue=new ArrayDeque<>();queue.add(new Node("finalDensity",settings.noiseRouter().finalDensity(),0));Set<DensityFunction> seen=Collections.newSetFromMap(new IdentityHashMap<>());int count=0;
  while(!queue.isEmpty()&&count<48){Node n=queue.removeFirst();if(!seen.add(n.f))continue;
   Snapshot one=eval(n.f,-3200000,1,1,false),wide=eval(n.f,-3200000,16,16,false);
   int id=count++;dump(out.resolve("graph_"+id+"_1.density"),one.raw);dump(out.resolve("graph_"+id+"_16.density"),wide.raw);
   var ch=children(n);System.out.printf("NODE,%d,%s,%s,%d,%d,%d,%d%n",id,n.path,n.f.getClass().getName(),n.depth,one.nans,wide.nans,ch.size());
   if(wide.nans>0&&n.depth<12)queue.addAll(ch);
  }
  System.out.printf("GRAPH_END,%d,%d%n",count,queue.size());
 }
 public static void main(String[] args)throws Exception{
  SharedConstants.tryDetectVersion();Bootstrap.bootStrap();if(!SharedConstants.DEBUG_ENABLED||!SharedConstants.DEBUG_ENABLE_FARLANDS)throw new IllegalStateException("exact debug flags");
  var lookup=VanillaRegistries.createWorldLookup();var worlds=WorldPresets.createNormalWorldDimensions(lookup);var gen=(NoiseBasedChunkGenerator)worlds.get(LevelStem.OVERWORLD).orElseThrow().generator();settings=gen.generatorSettings().value();random=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),20261230L,settings);
  var f=NoiseBasedChunkGenerator.class.getDeclaredField("globalFluidPicker");f.setAccessible(true);fluid=(Aquifer.FluidPicker)((Supplier<?>)f.get(gen)).get();
  Path out=Paths.get(args[0]);Files.createDirectories(out);boolean rev=args.length>1&&args[1].equals("reverse");
  System.out.printf("META,20261230,%s,%s,%d,-64,384,Beardifier.EMPTY,Blender.empty%n",SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS,SharedConstants.WORLD_VERSION);
  for(int zi=0;zi<2;zi++)for(int xi=0;xi<5;xi++)for(int yi=0;yi<5;yi++){int z=Z[rev?1-zi:zi],wx=W[rev?4-xi:xi],wz=W[rev?4-yi:yi];Snapshot r=eval(settings.noiseRouter().finalDensity(),z,wx,wz,true);String label=z+"_"+wx+"x"+wz;dump(out.resolve(label+".density"),r.raw);dump(out.resolve(label+".states"),r.states);System.out.printf("ROW,%s,%d%n",label,r.nans);}
  graph(out);
  System.out.println("PASS");
 }
}
