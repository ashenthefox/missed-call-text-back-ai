import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.server.RegistryLayer;
import net.minecraft.resources.*;
import net.minecraft.server.packs.repository.ServerPacksSource;
import net.minecraft.server.packs.resources.MultiPackResourceManager;
import net.minecraft.server.packs.PackType;
import net.minecraft.tags.TagLoader;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.levelgen.material.rule.MaterialRule;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.core.*;
import net.minecraft.core.registries.*;
import net.minecraft.world.level.*;
import net.minecraft.world.level.dimension.*;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.biome.*;
import java.util.*;
import java.util.function.*;
import java.lang.reflect.*;
import java.nio.file.*;
import java.io.*;
import java.security.*;
public class ModernChunkBridge {
 static final long SEED=20261230L;static final int[][] ORIGINS={{0,-3000000},{0,-3200000}};
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static Method fn(Class<?> c,String n,Class<?>... a)throws Exception{var m=c.getDeclaredMethod(n,a);m.setAccessible(true);return m;}
 static TreeMap<Integer,String> states=new TreeMap<>();
 static void write(DataOutputStream out,BlockState s)throws Exception{int id=Block.BLOCK_STATE_REGISTRY.getId(s);need(id>=0,"state ID");out.writeInt(id);states.put(id,BuiltInRegistries.BLOCK.getKey(s.getBlock())+":"+s.isAir()+":"+s.is(Blocks.WATER)+":"+s.is(Blocks.LAVA)+":"+s.isSolid()+":"+s.getFluidState().isEmpty());}
 static byte[] captureChunk(ProtoChunk c)throws Exception{var b=new ByteArrayOutputStream();try(var out=new DataOutputStream(b)){var p=new BlockPos.MutableBlockPos();for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=c.getMinY();y<c.getMinY()+c.getHeight();y++){p.set(c.getPos().getMinBlockX()+x,y,c.getPos().getMinBlockZ()+z);write(out,c.getBlockState(p));}}return b.toByteArray();}
 static byte[] captureBase(NoiseColumn c,LevelHeightAccessor a)throws Exception{var b=new ByteArrayOutputStream();try(var out=new DataOutputStream(b)){for(int y=a.getMinY();y<a.getMinY()+a.getHeight();y++)write(out,c.getBlock(y));}return b.toByteArray();}
 static void emit(Path out,String stage,int x,int z,byte[] raw)throws Exception{String name=x+"_"+z+"_"+stage+".states";Files.write(out.resolve(name),raw);System.out.printf("ROW,%s,%d,%d,%d,%s%n",stage,x,z,raw.length,sha(raw));}
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();boolean far=args[0].equals("farlands_debug");need(SharedConstants.DEBUG_ENABLED&&SharedConstants.DEBUG_ENABLE_FARLANDS==far,"flag mismatch");Path out=Paths.get(args[1]);Files.createDirectories(out);
  var layers=RegistryLayer.createRegistryAccess();var staticRegs=layers.getLayer(RegistryLayer.STATIC);
  try(var resources=new MultiPackResourceManager(PackType.SERVER_DATA,List.of(ServerPacksSource.createVanillaPackSource().fullResources()))){
   var tags=TagLoader.loadTagsForExistingRegistries(resources,staticRegs);var lookups=TagLoader.buildUpdatedLookups(staticRegs,tags);var worldRegs=RegistryDataLoader.load(resources,lookups,RegistryDataLoader.WORLD_REGISTRIES,Runnable::run).join();for(var t:tags)t.apply();var regs=layers.replaceFrom(RegistryLayer.WORLD,worldRegs).compositeAccess();long uncarvable=java.util.stream.StreamSupport.stream(BuiltInRegistries.BLOCK.getTagOrEmpty(BlockTags.UNCARVABLE).spliterator(),false).count();need(uncarvable>0&&regs.registries().count()>=140,"native tags/registries");
   var worlds=WorldPresets.createNormalWorldDimensions(regs);var stem=worlds.get(LevelStem.OVERWORLD).orElseThrow();var type=stem.type().value();var acc=LevelHeightAccessor.create(type.minY(),type.height());var gen=(NoiseBasedChunkGenerator)stem.generator();var settings=gen.generatorSettings().value();var random=RandomState.create(regs.lookupOrThrow(Registries.NOISE),SEED,settings);var factory=PalettedContainerFactory.create(regs);
   Field f=NoiseBasedChunkGenerator.class.getDeclaredField("globalFluidPicker");f.setAccessible(true);var fluid=(Aquifer.FluidPicker)((Supplier<?>)f.get(gen)).get();
   var makeBiomes=fn(ChunkGenerator.class,"doCreateBiomes",Blender.class,RandomState.class,ChunkAccess.class);var fill=fn(NoiseBasedChunkGenerator.class,"doFill",NoiseChunk.class,ChunkAccess.class);var surface=fn(NoiseBasedChunkGenerator.class,"buildSurface",ChunkAccess.class,NoiseChunk.class,RandomState.class,BiomeManager.class,Set.class,MaterialRule.class);var carvers=fn(NoiseBasedChunkGenerator.class,"generateCarvers",ChunkAccess.class,Blender.class,NoiseChunk.class,RandomState.class,BiomeManager.class,WorldGenRegion.class,MaterialRule.class);
   System.out.printf("META,%d,%s,%s,%d,%d,%d,%d,%d,%d%n",SEED,SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS,SharedConstants.WORLD_VERSION,acc.getMinY(),acc.getHeight(),tags.size(),regs.registries().count(),uncarvable);
   var ns=settings.noiseSettings().clampToHeightAccessor(acc);need(ns.height()==acc.getHeight()&&ns.minY()==acc.getMinY(),"noise dimension range");
   boolean rev=args.length>2&&args[2].equals("reverse");for(int i=0;i<ORIGINS.length;i++){int[] p=ORIGINS[rev?ORIGINS.length-1-i:i];int x=p[0],z=p[1];
    for(int k:new int[]{0,8})emit(out,"base_local"+k,x,z,captureBase(gen.getBaseColumn(x+k,z+k,acc,random),acc));
    var pos=new ChunkPos(x>>4,z>>4);var c=new ProtoChunk(pos,UpgradeData.EMPTY,acc,factory,null);makeBiomes.invoke(gen,Blender.empty(),random,c);
    var bm=new BiomeManager(gen.getBiomeSource().createUncachedResolver(random),BiomeManager.obfuscateSeed(SEED));Set<Holder<Biome>> biomes=new HashSet<>();c.collectBiomesInPalette(biomes);need(!biomes.isEmpty(),"native biome palette");
    var volume=new DensityVolume(16,ns.height(),16,x,ns.minY(),z);
    try(NoiseChunk noise=new NoiseChunk(random,Beardifier.EMPTY,settings,fluid,Blender.empty(),volume)){
     fill.invoke(gen,noise,c);emit(out,"fill",x,z,captureChunk(c));
     surface.invoke(gen,c,noise,random,bm,biomes,settings.materialRule().value());emit(out,"surface",x,z,captureChunk(c));
     carvers.invoke(gen,c,Blender.empty(),noise,random,bm,null,settings.materialRule().value());emit(out,"carvers",x,z,captureChunk(c));
    }
   }
   for(var e:states.entrySet())System.out.printf("STATE,%d,%s%n",e.getKey(),e.getValue());
   System.out.println("PASS");
  }
 }
}
