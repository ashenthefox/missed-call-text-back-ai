import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.core.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.biome.*;
import java.util.*;
import java.util.function.Supplier;
import java.lang.reflect.*;
import java.nio.file.*;
import java.io.*;
import java.security.*;
/** Executes native generator private doFill on an actual ProtoChunk. Isolated Beardifier.EMPTY and Blender.empty, before later stages. */
public class ModernNativeProtoChunkSweep {
 static String hex(byte[] b) { StringBuilder h=new StringBuilder();for(byte z:b)h.append(String.format("%02x",z&255));return h.toString(); }
 public static void main(String[] args) throws Exception {
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();HolderLookup.Provider lookup=VanillaRegistries.createWorldLookup();
  WorldDimensions worlds=WorldPresets.createNormalWorldDimensions(lookup);
  var biomes=lookup.lookupOrThrow(Registries.BIOME);IdMapper<Holder<Biome>> ids=new IdMapper<>();biomes.listElements().forEach(ids::add);
  var bstrat=Strategy.createForBlockStates(Block.BLOCK_STATE_REGISTRY);var ostrat=Strategy.createForBiomes(ids);
  var air=Blocks.AIR.defaultBlockState();Holder<Biome> plains=biomes.getOrThrow(Biomes.PLAINS);
  var factory=new PalettedContainerFactory(bstrat,air,PalettedContainer.codecRW(BlockState.CODEC,bstrat,air),ostrat,plains,null);
  var fld=NoiseBasedChunkGenerator.class.getDeclaredField("globalFluidPicker");fld.setAccessible(true);
  var fill=NoiseBasedChunkGenerator.class.getDeclaredMethod("doFill",NoiseChunk.class,ChunkAccess.class);fill.setAccessible(true);
  Path out=Paths.get(args[0]);Files.createDirectories(out);long currentSeed=Long.MIN_VALUE;
  String currentDim="";NoiseBasedChunkGenerator gen=null;NoiseGeneratorSettings settings=null;RandomState random=null;Aquifer.FluidPicker fluid=null;
  System.out.printf("PROTO_META,%s,%s,%d,%d,beardifier_empty,blender_empty%n",SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS,SharedConstants.WORLD_VERSION,SharedConstants.MAX_RENDER_DISTANCE);
  for(int i=1;i<args.length;i+=4){long seed=Long.parseLong(args[i]);String dim=args[i+1];int x=Integer.parseInt(args[i+2]),z=Integer.parseInt(args[i+3]);if(x%16!=0||z%16!=0)throw new IllegalArgumentException("chunk-aligned required");
   if(!currentDim.equals(dim)||seed!=currentSeed){ResourceKey<LevelStem> key=switch(dim){case "overworld"->LevelStem.OVERWORLD;case "the_nether"->LevelStem.NETHER;case "the_end"->LevelStem.END;default->throw new IllegalArgumentException(dim);};
    gen=(NoiseBasedChunkGenerator)worlds.get(key).orElseThrow().generator();settings=gen.generatorSettings().value();random=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),seed,settings);fluid=(Aquifer.FluidPicker)((Supplier<?>)fld.get(gen)).get();currentDim=dim;currentSeed=seed;}
   int minY=settings.noiseSettings().minY(),h=settings.noiseSettings().height();
   var pos=new ChunkPos(Math.floorDiv(x,16),Math.floorDiv(z,16));var acc=LevelHeightAccessor.create(minY,h);
   ProtoChunk chunk=new ProtoChunk(pos,UpgradeData.EMPTY,acc,factory,null);DensityVolume volume=new DensityVolume(16,h,16,x,minY,z);
   long beginFill=System.nanoTime();try(NoiseChunk noise=new NoiseChunk(random,Beardifier.EMPTY,settings,fluid,Blender.empty(),volume)){fill.invoke(gen,noise,chunk);}
   long doneFill=System.nanoTime();int solid=0,airCount=0,water=0,lava=0,minTop=Integer.MAX_VALUE,maxTop=Integer.MIN_VALUE,columnsWithoutSolid=0;
   Map<String,Integer> count=new TreeMap<>();ByteArrayOutputStream bytes=new ByteArrayOutputStream(16*16*h*4);DataOutputStream buf=new DataOutputStream(bytes);BlockPos.MutableBlockPos bp=new BlockPos.MutableBlockPos();
   for(int lx=0;lx<16;lx++)for(int lz=0;lz<16;lz++){int top=minY-1;for(int y=minY;y<minY+h;y++){
    bp.set(x+lx,y,z+lz);BlockState b=chunk.getBlockState(bp);buf.writeInt(Block.BLOCK_STATE_REGISTRY.getId(b));String id=BuiltInRegistries.BLOCK.getKey(b.getBlock()).toString();count.merge(id,1,Integer::sum);
    if(b.isAir())airCount++;else if(b.is(Blocks.WATER))water++;else if(b.is(Blocks.LAVA))lava++;else{solid++;top=y;}
   }minTop=Math.min(minTop,top);maxTop=Math.max(maxTop,top);if(top==minY-1)columnsWithoutSolid++;}
   byte[] raw=bytes.toByteArray();if(raw.length!=16*16*h*4||solid+airCount+water+lava!=16*16*h)throw new IllegalStateException("shape/count mismatch");
   Path dest=out.resolve(seed+"_"+dim+"_"+x+"_"+z+".states");Files.write(dest,raw);
   StringBuilder counts=new StringBuilder();for(var entry:count.entrySet()){if(counts.length()>0)counts.append(';');counts.append(entry.getKey()).append('=').append(entry.getValue());}
   System.out.printf("PROTO_PERF,%d,%s,%d,%d,%d,%d%n",seed,dim,x,z,doneFill-beginFill,System.nanoTime()-doneFill);
   System.out.printf("PROTO_ROW,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%s,%s%n",seed,dim,x,z,minY,h,solid,airCount,water,lava,minTop,maxTop,columnsWithoutSolid,hex(MessageDigest.getInstance("SHA-256").digest(raw)),counts.toString());
  }
  for(BlockState b:Block.BLOCK_STATE_REGISTRY){int id=Block.BLOCK_STATE_REGISTRY.getId(b);System.out.printf("STATE_ID,%d,%s%n",id,BuiltInRegistries.BLOCK.getKey(b.getBlock()));}
 }
}
