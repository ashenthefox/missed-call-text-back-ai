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
import java.util.*;
import java.lang.reflect.*;
import java.util.function.Supplier;
public class OperandChainProbe{
 static RandomState random;static NoiseGeneratorSettings settings;static Aquifer.FluidPicker fluid;
 static final int Z=-3200000;
 static Object get(Object o,String n)throws Exception{Field f=o.getClass().getDeclaredField(n);f.setAccessible(true);Object v=f.get(o);return v instanceof Holder<?> h?h.value():v;}
 static record Node(String path,DensityFunction fn,int depth){}
 static List<Node> children(Node n)throws Exception{List<Node> out=new ArrayList<>();Field[] fields=n.fn.getClass().getDeclaredFields();Arrays.sort(fields,Comparator.comparing(Field::getName));for(Field f:fields){if(Modifier.isStatic(f.getModifiers()))continue;if(!(DensityFunction.class.isAssignableFrom(f.getType())||Holder.class.isAssignableFrom(f.getType())))continue;f.setAccessible(true);Object v=f.get(n.fn);if(v instanceof Holder<?> h)v=h.value();if(v instanceof DensityFunction d)out.add(new Node(n.path+"."+f.getName(),d,n.depth+1));}return out;}
 static int[] sample(DensityFunction d,DensityVolume req,DensityVolume vol)throws Exception{int[] a=new int[vol.sizeX()*vol.sizeY()*vol.sizeZ()];int i=0;try(var noise=new NoiseChunk(random,Beardifier.EMPTY,settings,fluid,Blender.empty(),req);var s=noise.cachingSamplers().get(d).sampleVolume(vol)){for(int x=0;x<vol.sizeX();x++)for(int y=0;y<vol.sizeY();y++)for(int z=0;z<vol.sizeZ();z++)a[i++]=Float.floatToRawIntBits(s.get(vol.indexUnchecked(x,y,z)));}return a;}
 static void dump(Path p,int[] a)throws Exception{try(var d=new DataOutputStream(Files.newOutputStream(p))){for(int v:a)d.writeInt(v);}}
 static int nonfinite(int[] a,int offset,int size){int n=0;for(int i=offset;i<offset+size;i++)if(!Float.isFinite(Float.intBitsToFloat(a[i])))n++;return n;}
 public static void main(String[] args)throws Exception{
  SharedConstants.tryDetectVersion();Bootstrap.bootStrap();if(!SharedConstants.DEBUG_ENABLED||!SharedConstants.DEBUG_ENABLE_FARLANDS)throw new IllegalStateException("flags");
  var lookup=VanillaRegistries.createWorldLookup();var gen=(NoiseBasedChunkGenerator)WorldPresets.createNormalWorldDimensions(lookup).get(LevelStem.OVERWORLD).orElseThrow().generator();settings=gen.generatorSettings().value();random=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),20261230L,settings);Field f=NoiseBasedChunkGenerator.class.getDeclaredField("globalFluidPicker");f.setAccessible(true);fluid=(Aquifer.FluidPicker)((Supplier<?>)f.get(gen)).get();
  var df=settings.noiseRouter().finalDensity();Object n=get(get(get(get(df,"function"),"left"),"left"),"input");if(!(n instanceof InterpolatedFunction interp)||interp.cellSizeXz()!=4||interp.cellSizeY()!=8)throw new IllegalStateException("expected exact native graph");
  Path out=Paths.get(args[0]);Files.createDirectories(out);var req=new DensityVolume(2,384,1,0,-64,Z);var lattice=new DensityVolume(2,49,1,0,-64,Z,4,8,4);
  System.out.printf("META,20261230,%d,%s,%s,4,8,2,49,1%n",Z,SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS);
  var queue=new ArrayDeque<Node>();queue.add(new Node("supportInput",interp.input(),0));var seen=Collections.newSetFromMap(new IdentityHashMap<DensityFunction,Boolean>());int i=0,holds=0;while(!queue.isEmpty()&&i<48){Node node=queue.removeFirst();if(!seen.add(node.fn))continue;int id=i++;try{
    int[] a=sample(node.fn,req,lattice);dump(out.resolve(id+".lattice"),a);int[] points=new int[4];int k=0;for(int x:new int[]{0,4})for(int y:new int[]{-64,0}){var p=new DensityVolume(1,1,1,x,y,Z);points[k++]=sample(node.fn,p,p)[0];}dump(out.resolve(id+".points"),points);
    var ch=children(node);int n0=nonfinite(a,0,49),n4=nonfinite(a,49,49);System.out.printf("NODE,%d,%s,%s,%d,%d,%d,%d%n",id,node.path,node.fn.getClass().getName(),node.depth,n0,n4,ch.size());if(n4>0&&node.depth<12)queue.addAll(ch);
   }catch(Throwable t){holds++;System.out.printf("HOLD,%d,%s,%s,%s%n",id,node.path,t.getClass().getName(),String.valueOf(t.getMessage()).replace('\n',' '));}
  }
  System.out.printf("GRAPH_END,%d,%d,%d%n",i,queue.size(),holds);System.out.println("PASS");
 }
}
