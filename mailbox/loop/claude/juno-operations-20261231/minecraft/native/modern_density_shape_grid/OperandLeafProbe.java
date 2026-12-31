import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.densityfunction.*;
import net.minecraft.world.level.levelgen.densityfunction.op.InterpolatedFunction;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import java.nio.file.*;
import java.util.*;
import java.lang.reflect.*;
import java.util.function.Supplier;
public class OperandLeafProbe{
 public static void main(String[] args)throws Exception{
  SharedConstants.tryDetectVersion();Bootstrap.bootStrap();if(!SharedConstants.DEBUG_ENABLED||!SharedConstants.DEBUG_ENABLE_FARLANDS)throw new IllegalStateException("flags");var lookup=VanillaRegistries.createWorldLookup();var gen=(NoiseBasedChunkGenerator)WorldPresets.createNormalWorldDimensions(lookup).get(LevelStem.OVERWORLD).orElseThrow().generator();OperandChainProbe.settings=gen.generatorSettings().value();OperandChainProbe.random=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),20261230L,OperandChainProbe.settings);Field f=NoiseBasedChunkGenerator.class.getDeclaredField("globalFluidPicker");f.setAccessible(true);OperandChainProbe.fluid=(Aquifer.FluidPicker)((Supplier<?>)f.get(gen)).get();
  Object n=OperandChainProbe.settings.noiseRouter().finalDensity();String root="function.left.left.input";for(String k:root.split("\\."))n=OperandChainProbe.get(n,k);if(!(n instanceof InterpolatedFunction interp))throw new IllegalStateException("interpolated path");
  n=interp.input();String path="left.input.second.second.input.function.input.left.left.input.left.right";for(String k:path.split("\\."))n=OperandChainProbe.get(n,k);if(!(n instanceof DensityFunction cache)||!cache.getClass().getSimpleName().equals("CacheFunction"))throw new IllegalStateException("target cache");
  Path out=Paths.get(args[0]);Files.createDirectories(out);var req=new DensityVolume(2,384,1,0,-64,-3200000);var lattice=new DensityVolume(2,49,1,0,-64,-3200000,4,8,4);
  var queue=new ArrayDeque<OperandChainProbe.Node>();queue.add(new OperandChainProbe.Node("supportInput."+path,cache,0));var seen=Collections.newSetFromMap(new IdentityHashMap<DensityFunction,Boolean>());int i=0,holds=0;
  while(!queue.isEmpty()&&i<12){var node=queue.removeFirst();if(!seen.add(node.fn()))continue;int id=i++;try{int[] a=OperandChainProbe.sample(node.fn(),req,lattice);OperandChainProbe.dump(out.resolve(id+".lattice"),a);int[] points=new int[4];int j=0;for(int x:new int[]{0,4})for(int y:new int[]{-64,0}){var p=new DensityVolume(1,1,1,x,y,-3200000);points[j++]=OperandChainProbe.sample(node.fn(),p,p)[0];}OperandChainProbe.dump(out.resolve(id+".points"),points);var ch=OperandChainProbe.children(node);int n0=OperandChainProbe.nonfinite(a,0,49),n4=OperandChainProbe.nonfinite(a,49,49);System.out.printf("NODE,%d,%s,%s,%d,%d,%d,%d%n",id,node.path(),node.fn().getClass().getName(),node.depth(),n0,n4,ch.size());if(n4>0&&node.depth()<6)queue.addAll(ch);
  }catch(Throwable t){holds++;System.out.printf("HOLD,%d,%s,%s,%s%n",id,node.path(),t.getClass().getName(),String.valueOf(t.getMessage()).replace('\n',' '));}}
  System.out.printf("GRAPH_END,%d,%d,%d%n",i,queue.size(),holds);System.out.println("PASS");
 }
}
