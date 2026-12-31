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
import net.minecraft.world.level.chunk.status.*;
import net.minecraft.world.level.chunk.storage.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.biome.*;
import net.minecraft.world.level.border.WorldBorder;
import net.minecraft.world.level.lighting.*;
import net.minecraft.world.level.storage.LevelData;
import net.minecraft.world.level.material.*;
import net.minecraft.world.ticks.*;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.Difficulty;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.util.RandomSource;
import net.minecraft.nbt.*;
import it.unimi.dsi.fastutil.shorts.ShortList;
import java.util.*;
import java.util.function.*;
import java.lang.reflect.*;
import java.nio.file.*;
import java.io.*;
import java.security.*;

/** Actual official terrain, native feature placement using bounded in-memory WorldGenLevel adapter (no ServerLevel), native light solver and native region serializer. No game/server launch, EULA acceptance, user-world edits, final loaded world or gameplay. Unsupported adapter dependencies cause explicit hold; no speculative return values. */
public class ModernNativeFeatureLightRegionProbe {
 static final String hex(byte[] b){return HexFormat.of().formatHex(b);} static String sha(byte[] b)throws Exception{return hex(MessageDigest.getInstance("SHA-256").digest(b));}
 static void require(boolean b,String s){if(!b)throw new IllegalStateException(s);}
 static ResourceKey<LevelStem> stemKey(String dim){return switch(dim){case "overworld"->LevelStem.OVERWORLD;case "the_nether"->LevelStem.NETHER;case "the_end"->LevelStem.END;default->throw new IllegalArgumentException(dim);};}
 static ResourceKey<Level> levelKey(String dim){return switch(dim){case "overworld"->Level.OVERWORLD;case "the_nether"->Level.NETHER;case "the_end"->Level.END;default->throw new IllegalArgumentException(dim);};}
 static Method fn(Class<?> c,String n,Class<?>... a)throws Exception{var m=c.getDeclaredMethod(n,a);m.setAccessible(true);return m;}
 static class TerrainFactory {
  final RegistryAccess regs;final PalettedContainerFactory factory;final NoiseBasedChunkGenerator gen;final NoiseGeneratorSettings settings;final RandomState random;final Aquifer.FluidPicker fluid;final DimensionType type;final LevelHeightAccessor acc;final LevelStem stem;final long seed;
  final Method makeBiomes,fill,surface,carvers;
  TerrainFactory(RegistryAccess r, WorldDimensions worlds,long seed,String dim)throws Exception{
   this.regs=r;this.seed=seed;stem=worlds.get(stemKey(dim)).orElseThrow();type=stem.type().value();acc=LevelHeightAccessor.create(type.minY(),type.height());gen=(NoiseBasedChunkGenerator)stem.generator();settings=gen.generatorSettings().value();random=RandomState.create(regs.lookupOrThrow(Registries.NOISE),seed,settings);factory=PalettedContainerFactory.create(regs);
   Field f=NoiseBasedChunkGenerator.class.getDeclaredField("globalFluidPicker");f.setAccessible(true);fluid=(Aquifer.FluidPicker)((Supplier<?>)f.get(gen)).get();
   makeBiomes=fn(ChunkGenerator.class,"doCreateBiomes",Blender.class,RandomState.class,ChunkAccess.class);fill=fn(NoiseBasedChunkGenerator.class,"doFill",NoiseChunk.class,ChunkAccess.class);surface=fn(NoiseBasedChunkGenerator.class,"buildSurface",ChunkAccess.class,NoiseChunk.class,RandomState.class,BiomeManager.class,Set.class,MaterialRule.class);carvers=fn(NoiseBasedChunkGenerator.class,"generateCarvers",ChunkAccess.class,Blender.class,NoiseChunk.class,RandomState.class,BiomeManager.class,WorldGenRegion.class,MaterialRule.class);
  }
  ProtoChunk generate(int cx,int cz)throws Exception{
   var pos=new ChunkPos(cx,cz);var c=new ProtoChunk(pos,UpgradeData.EMPTY,acc,factory,null);makeBiomes.invoke(gen,Blender.empty(),random,c);var bm=new BiomeManager(gen.getBiomeSource().createUncachedResolver(random),BiomeManager.obfuscateSeed(seed));Set<Holder<Biome>> biomes=new HashSet<>();c.collectBiomesInPalette(biomes);require(!biomes.isEmpty(),"native biome palette empty");var noiseSettings=settings.noiseSettings().clampToHeightAccessor(acc);
   var volume=new DensityVolume(16,noiseSettings.height(),16,pos.getMinBlockX(),noiseSettings.minY(),pos.getMinBlockZ());
   try(NoiseChunk noise=new NoiseChunk(random,Beardifier.EMPTY,settings,fluid,Blender.empty(),volume)){fill.invoke(gen,noise,c);surface.invoke(gen,c,noise,random,bm,biomes,settings.materialRule().value());carvers.invoke(gen,c,Blender.empty(),noise,random,bm,null,settings.materialRule().value());}
   c.setPersistedStatus(ChunkStatus.TERRAIN);Heightmap.primeHeightmaps(c,ChunkStatus.FINAL_HEIGHTMAPS);return c;
  }
 }
 /** Minimal strictly bounded adapter for vanilla feature data plane, not a world/server substitute. Explicit unsupported calls are fatal. */
 static class BoundedRegion implements InvocationHandler {
  final TerrainFactory tf; final LinkedHashMap<ChunkPos,ProtoChunk> map; final WorldGenLevel world; final int writeRadius; final WorldBorder border=new WorldBorder();
  final BiomeResolver resolver; final BiomeManager biomeManager; final WorldGenTickAccess<Block> blockTicks; final WorldGenTickAccess<Fluid> fluidTicks;
  final LevelData levelData; final ChunkSource chunkSource; ChunkPos center; RandomSource random; Supplier<String> currentlyGenerating; long subTick; long calls, writes, rejectedWrites, featureCalls, poiStateChangesOmitted, blockEntitiesWritten; LevelLightEngine lighting; String failure;
  final Map<String,Long> methodCounts=new TreeMap<>(); final Map<String,Long> featuresSeen=new TreeMap<>();
  BoundedRegion(TerrainFactory tf,LinkedHashMap<ChunkPos,ProtoChunk> m){this.tf=tf;map=m;writeRadius=ChunkPyramid.GENERATION_PYRAMID.getStepTo(ChunkStatus.FEATURES).blockStateWriteRadius();resolver=tf.gen.getBiomeSource().createUncachedResolver(tf.random);
   world=(WorldGenLevel)Proxy.newProxyInstance(WorldGenLevel.class.getClassLoader(),new Class<?>[]{WorldGenLevel.class},this);biomeManager=new BiomeManager(world,BiomeManager.obfuscateSeed(tf.seed));
   blockTicks=new WorldGenTickAccess<>(p->chunk(p).getBlockTicks());fluidTicks=new WorldGenTickAccess<>(p->chunk(p).getFluidTicks());
   levelData=new LevelData(){public RespawnData getRespawnData(){return RespawnData.DEFAULT;}public long getGameTime(){return 0;}public boolean isHardcore(){return false;}public Difficulty getDifficulty(){return Difficulty.NORMAL;}public boolean isDifficultyLocked(){return false;}};
   chunkSource=new ChunkSource(){public ChunkAccess getChunk(int x,int z,ChunkStatus status,boolean create){return findChunk(x,z,status,create);}public void tick(BooleanSupplier b,boolean c){throw unsupported("ChunkSource.tick");}public String gatherStats(){return "isolated in-memory source";}public int getLoadedChunksCount(){return map.size();}public LevelLightEngine getLightEngine(){if(lighting==null)throw unsupported("ChunkSource.getLightEngine before native light");return lighting;}public BlockGetter getLevel(){return world;}public LightChunk getChunkForLighting(int x,int z){return map.get(new ChunkPos(x,z));}};
  }
  ProtoChunk chunk(BlockPos p){return chunk(p.getX()>>4,p.getZ()>>4);}
  ProtoChunk chunk(int cx,int cz){var c=map.get(new ChunkPos(cx,cz));if(c==null)throw unsupported("read outside generated bounded region "+cx+","+cz);return c;}
  ProtoChunk findChunk(int cx,int cz,ChunkStatus st,boolean create){var c=map.get(new ChunkPos(cx,cz));if(c==null){if(!create)return null;throw unsupported("requested absent chunk "+cx+","+cz);}if(c.getPersistedStatus().isOrBefore(st)&&c.getPersistedStatus()!=st){if(!create)return null;throw unsupported("requested status "+st+" but chunk stage "+c.getPersistedStatus());}return c;}
  RuntimeException unsupported(String n){failure=n+" currentlyGenerating="+(currentlyGenerating==null?"none":currentlyGenerating.get());return new UnsupportedOperationException(failure);}
  void select(ChunkPos p){center=p;require(map.containsKey(p),"missing center");random=tf.random.getOrCreateRandomFactory(Identifier.withDefaultNamespace("worldgen_region_random")).at(p.getWorldPosition());subTick=0;}
  boolean canWrite(BlockPos p){return center!=null&&Math.max(Math.abs(center.x()-(p.getX()>>4)),Math.abs(center.z()-(p.getZ()>>4)))<=writeRadius;}
  boolean set(BlockPos p,BlockState b,int flags){if(!canWrite(p)||tf.acc.isOutsideBuildHeight(p)){rejectedWrites++;return false;}var c=chunk(p);BlockState old=c.setBlockState(p,b,flags);writes++;if(old!=null&&old!=b)poiStateChangesOmitted++; // no actual POI index exists in isolated adapter, documented
   if(b.hasBlockEntity()){CompoundTag tag=new CompoundTag();tag.putInt("x",p.getX());tag.putInt("y",p.getY());tag.putInt("z",p.getZ());tag.putString("id","DUMMY");c.setBlockEntityNbt(tag);blockEntitiesWritten++;}else if(old!=null&&old.hasBlockEntity())c.removeBlockEntity(p);
   if((flags&16)==0){BlockPos post=b.getPostProcessPos(world,p);if(post!=null)chunk(post).markPosForPostProcessing(post);}return true;
  }
  BlockEntity blockEntity(BlockPos p){var c=chunk(p);var e=c.getBlockEntity(p);if(e!=null)return e;var tag=c.getBlockEntityNbt(p);var state=c.getBlockState(p);if(tag!=null){if("DUMMY".equals(tag.getStringOr("id",""))){if(!state.hasBlockEntity())return null;e=((EntityBlock)state.getBlock()).newBlockEntity(p,state);}else e=BlockEntity.loadStatic(p,state,tag,tf.regs);if(e!=null)c.setBlockEntity(e);}return e;}
  @SuppressWarnings("unchecked") public Object invoke(Object proxy,Method m,Object[] args)throws Throwable{
   String n=m.getName();int len=args==null?0:args.length;calls++;methodCounts.merge(n,1L,Long::sum);
   switch(n){
    case "toString":return "strict isolated native feature-region adapter";case "hashCode":return System.identityHashCode(this);case "equals":return proxy==args[0];
    case "getSeed":return tf.seed;case "registryAccess":return tf.regs;case "enabledFeatures":return FeatureFlags.VANILLA_SET;case "dimensionType":return tf.type;case "getMinY":return tf.type.minY();case "getHeight":if(len==0)return tf.type.height();if(len==3){int x=(Integer)args[1],z=(Integer)args[2];return chunk(x>>4,z>>4).getHeight((Heightmap.Types)args[0],x&15,z&15)+1;}break;
    case "getSeaLevel":return tf.gen.getSeaLevel();case "isClientSide":return false;case "getSkyDarken":return 0;case "getBiomeManager":return biomeManager;case "getUncachedNoiseBiome":return resolver.getNoiseBiome((Integer)args[0],(Integer)args[1],(Integer)args[2]);case "getChunk":if(len==1)return chunk((BlockPos)args[0]);if(len==2)return chunk((Integer)args[0],(Integer)args[1]);if(len>=3)return findChunk((Integer)args[0],(Integer)args[1],(ChunkStatus)args[2],len==3||Boolean.TRUE.equals(args[3]));break;
    case "hasChunk":return map.containsKey(new ChunkPos((Integer)args[0],(Integer)args[1]));case "getChunkForCollisions":return chunk((Integer)args[0],(Integer)args[1]);case "getBlockState":return chunk((BlockPos)args[0]).getBlockState((BlockPos)args[0]);case "getFluidState":return chunk((BlockPos)args[0]).getFluidState((BlockPos)args[0]);case "getBlockEntity":if(len==1)return blockEntity((BlockPos)args[0]);break;
    case "isStateAtPosition":return ((Predicate<BlockState>)args[1]).test(chunk((BlockPos)args[0]).getBlockState((BlockPos)args[0]));case "isFluidAtPosition":return ((Predicate<FluidState>)args[1]).test(chunk((BlockPos)args[0]).getFluidState((BlockPos)args[0]));
    case "ensureCanWrite":return canWrite((BlockPos)args[0]);case "setBlock":return set((BlockPos)args[0],(BlockState)args[1],(Integer)args[2]);case "setBlockAndUpdate":return set((BlockPos)args[0],(BlockState)args[1],3);case "removeBlock":return set((BlockPos)args[0],Blocks.AIR.defaultBlockState(),3);
    case "getRandom":return random;case "getLevelData":return levelData;case "getCurrentDifficultyAt":return new DifficultyInstance(Difficulty.NORMAL,0,0,0);case "getWorldBorder":return border;case "getChunkSource":return chunkSource;case "nextSubTickCount":return subTick++;case "getBlockTicks":return blockTicks;case "getFluidTicks":return fluidTicks;
    case "setCurrentlyGenerating":currentlyGenerating=(Supplier<String>)args[0];if(currentlyGenerating!=null){featureCalls++;featuresSeen.merge(currentlyGenerating.get(),1L,Long::sum);}return null;
    case "players":case "getEntities":case "getEntityCollisions":return List.of(); // no entities/player in the initial in-memory block-only region
    case "getLightEngine":if(lighting==null)throw unsupported("getLightEngine before native lighting stage");return lighting;
    case "getLevel":case "getServer":case "environmentAttributes":case "addFreshEntity":case "destroyBlock":case "playSound":case "addParticle":case "levelEvent":case "gameEvent":throw unsupported(n);
   }
   if(m.isDefault())return InvocationHandler.invokeDefault(proxy,m,args);throw unsupported(n+"/"+len);
  }
 }
 static LinkedHashMap<ChunkPos,ProtoChunk> makeRegion(TerrainFactory tf,int cx,int cz,int radius)throws Exception{var map=new LinkedHashMap<ChunkPos,ProtoChunk>();for(int x=cx-radius;x<=cx+radius;x++)for(int z=cz-radius;z<=cz+radius;z++){ProtoChunk c=tf.generate(x,z);map.put(c.getPos(),c);}return map;}
 static byte[] raw(ProtoChunk c)throws Exception{var bytes=new ByteArrayOutputStream(c.getHeight()*256*4);var out=new DataOutputStream(bytes);var p=new BlockPos.MutableBlockPos();for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=c.getMinY();y<c.getMinY()+c.getHeight();y++){p.set(c.getPos().getMinBlockX()+x,y,c.getPos().getMinBlockZ()+z);out.writeInt(Block.BLOCK_STATE_REGISTRY.getId(c.getBlockState(p)));}return bytes.toByteArray();}
 static void light(BoundedRegion r)throws Exception{
  // Native LightChunkGetter/BlockGetter data provider, bounded to the real generated ProtoChunk backing map.
  r.lighting=new LevelLightEngine(r.chunkSource,true,r.tf.type.hasSkyLight());
  for(ProtoChunk c:r.map.values()){c.initializeLightSources();c.setLightEngine(r.lighting);for(int i=0;i<c.getSectionsCount();i++)if(!c.getSection(i).hasOnlyAir())r.lighting.updateSectionStatus(SectionPos.of(c.getPos(),c.getSectionYFromSectionIndex(i)),false);}
  for(ProtoChunk c:r.map.values())r.lighting.setLightEnabled(c.getPos(),true);
  for(ProtoChunk c:r.map.values())r.lighting.propagateLightSources(c.getPos());
  int iterations=0;long work=0;while(r.lighting.hasLightWork()){work+=r.lighting.runLightUpdates();if(++iterations>1000)throw new IllegalStateException("lighting failed to converge");}System.out.printf("LIGHT_META,%d,%d,%d,%s%n",r.map.size(),iterations,work,r.tf.type.hasSkyLight());
 }
 static String solidStats(byte[] arr)throws Exception{var counts=new TreeMap<String,Integer>();int s=0,a=0,w=0,l=0;var in=new DataInputStream(new ByteArrayInputStream(arr));for(int i=0;i<arr.length/4;i++){var bs=Block.BLOCK_STATE_REGISTRY.byId(in.readInt());require(bs!=null,"invalid native state ID");var name=BuiltInRegistries.BLOCK.getKey(bs.getBlock()).toString();counts.merge(name,1,Integer::sum);if(bs.isAir())a++;else if(bs.is(Blocks.WATER))w++;else if(bs.is(Blocks.LAVA))l++;else s++;}StringBuilder c=new StringBuilder();for(var e:counts.entrySet()){if(c.length()>0)c.append(';');c.append(e.getKey()).append('=').append(e.getValue());}return s+","+a+","+w+","+l+","+c;}
 static record NativeSerial(SerializableChunkData data, int blockLightSections,int skyLightSections){}
 static NativeSerial serial(TerrainFactory tf,ProtoChunk c,LevelLightEngine le,boolean includeLighting)throws Exception{
  List<SerializableChunkData.SectionData> sections=new ArrayList<>();int blockSections=0,skySections=0;
  for(int sy=c.getMinSectionY()-1;sy<=c.getMaxSectionY()+1;sy++){
   LevelChunkSection section=(sy>=c.getMinSectionY()&&sy<=c.getMaxSectionY())?c.getSection(sy-c.getMinSectionY()).copy():null;DataLayer block=null,sky=null;
   if(includeLighting){SectionPos pos=SectionPos.of(c.getPos(),sy);block=le.getLayerListener(LightLayer.BLOCK).getDataLayerData(pos);sky=tf.type.hasSkyLight()?le.getLayerListener(LightLayer.SKY).getDataLayerData(pos):null;if(block!=null){block=block.copy();blockSections++;}if(sky!=null){sky=sky.copy();skySections++;}}
   if(section!=null||block!=null||sky!=null)sections.add(new SerializableChunkData.SectionData(sy,section,block,sky));
  }
  Map<Heightmap.Types,long[]> heights=new EnumMap<>(Heightmap.Types.class);for(var q:c.getHeightmaps())heights.put(q.getKey(),q.getValue().getRawData().clone());List<CompoundTag> blockEntities=new ArrayList<>();for(BlockPos pos:c.getBlockEntitiesPos()){var n=c.getBlockEntityNbtForSaving(pos,tf.regs);if(n!=null)blockEntities.add(n);}
  CompoundTag structures=new CompoundTag();structures.put("starts",new CompoundTag());structures.put("References",new CompoundTag());
  var data=new SerializableChunkData(tf.factory,c.getPos(),c.getMinSectionY(),0,c.getInhabitedTime(),c.getPersistedStatus(),null,null,c.getUpgradeData(),heights,c.getTicksForSerialization(0),c.getPostProcessing(),false,sections,c.getEntities(),blockEntities,structures);return new NativeSerial(data,blockSections,skySections);
 }
 static void verifySerial(NativeSerial original,SerializableChunkData parsed,ProtoChunk c)throws Exception{
  require(parsed!=null&&parsed.chunkPos().equals(c.getPos())&&parsed.chunkStatus()==c.getPersistedStatus()&&!parsed.lightCorrect(),"native NBT parse metadata mismatch");Map<Integer,SerializableChunkData.SectionData> p=new TreeMap<>();for(var d:parsed.sectionData())require(p.put(d.y(),d)==null,"duplicate parsed section");
  for(var orig:original.data.sectionData()) {var d=p.get(orig.y());require(d!=null,"native parsed missing section");if(orig.chunkSection()!=null){require(d.chunkSection()!=null,"parsed no chunk section");for(int y=0;y<16;y++)for(int x=0;x<16;x++)for(int z=0;z<16;z++)require(orig.chunkSection().getBlockState(x,y,z)==d.chunkSection().getBlockState(x,y,z),"native parsed block-state identity mismatch");for(int y=0;y<4;y++)for(int x=0;x<4;x++)for(int z=0;z<4;z++)require(orig.chunkSection().getNoiseBiome(x,y,z).unwrapKey().equals(d.chunkSection().getNoiseBiome(x,y,z).unwrapKey()),"native parsed biome mismatch");}
   if(orig.blockLight()!=null)require(d.blockLight()!=null&&Arrays.equals(orig.blockLight().getData(),d.blockLight().getData()),"block light byte mismatch");if(orig.skyLight()!=null)require(d.skyLight()!=null&&Arrays.equals(orig.skyLight().getData(),d.skyLight().getData()),"sky light byte mismatch");
  }require(parsed.heightmaps().size()==original.data.heightmaps().size(),"heightmap count mismatch");for(var e:original.data.heightmaps().entrySet())require(Arrays.equals(e.getValue(),parsed.heightmaps().get(e.getKey())),"heightmap bytes mismatch");require(parsed.packedTicks().equals(original.data.packedTicks()),"native tick packing mismatch");
 }
 static void writeRegion(TerrainFactory tf,BoundedRegion r,ProtoChunk c,Path folder,String dim,byte[] pre,boolean decorated)throws Exception{
  Files.createDirectories(folder);byte[] post=raw(c);var pos=c.getPos();String prefix=pos.getMinBlockX()+"_"+pos.getMinBlockZ();Files.write(folder.resolve(prefix+".pre.states"),pre);Files.write(folder.resolve(prefix+".post.states"),post);int changed=0;for(int i=0;i<pre.length;i+=4)if(pre[i]!=post[i]||pre[i+1]!=post[i+1]||pre[i+2]!=post[i+2]||pre[i+3]!=post[i+3])changed++;
  Heightmap.primeHeightmaps(c,ChunkStatus.FINAL_HEIGHTMAPS);NativeSerial ser=serial(tf,c,r.lighting,true);CompoundTag tag=ser.data.write();Path region=folder.resolve("region");Files.createDirectories(region);Path file=region.resolve("r."+Math.floorDiv(pos.x(),32)+"."+Math.floorDiv(pos.z(),32)+".mca");RegionStorageInfo info=new RegionStorageInfo("isolated_diagnostic_not_loaded_world",levelKey(dim),"chunk");
  try(RegionFile rf=new RegionFile(info,file,region,false)){try(DataOutputStream out=rf.getChunkDataOutputStream(pos)){NbtIo.write(tag,out);}rf.flush();}
  CompoundTag back;try(RegionFile rf=new RegionFile(info,file,region,false)){require(rf.hasChunk(pos),"native region header missing saved chunk");try(DataInputStream in=rf.getChunkDataInputStream(pos)){back=NbtIo.read(in);}}
  SerializableChunkData parsed=SerializableChunkData.parse(tf.acc,tf.factory,back);verifySerial(ser,parsed,c); // native palette codec and region-file readback; not ServerLevel.read()
  Map<Integer,SerializableChunkData.SectionData> parsedByY=new HashMap<>();for(var d:parsed.sectionData())parsedByY.put(d.y(),d);ByteArrayOutputStream rb=new ByteArrayOutputStream(post.length);try(var out=new DataOutputStream(rb)){for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=c.getMinY();y<c.getMinY()+c.getHeight();y++){var sec=parsedByY.get(Math.floorDiv(y,16));out.writeInt(Block.BLOCK_STATE_REGISTRY.getId(sec.chunkSection().getBlockState(x,Math.floorMod(y,16),z)));}}
  byte[] rebuilt=rb.toByteArray();require(Arrays.equals(rebuilt,post),"native parsed raw block-state stream mismatch");Files.write(folder.resolve(prefix+".parsed.states"),rebuilt);
  int blockMax=0,skyMax=0,emissionCount=0,emissionViolations=0;ByteArrayOutputStream lights=new ByteArrayOutputStream(c.getHeight()*256*2);BlockPos.MutableBlockPos bp=new BlockPos.MutableBlockPos();for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=c.getMinY();y<c.getMinY()+c.getHeight();y++){bp.set(pos.getMinBlockX()+x,y,pos.getMinBlockZ()+z);int bl=r.lighting.getLayerListener(LightLayer.BLOCK).getLightValue(bp),sl=tf.type.hasSkyLight()?r.lighting.getLayerListener(LightLayer.SKY).getLightValue(bp):0;require(bl>=0&&bl<=15&&sl>=0&&sl<=15,"native light outside nibble");int emission=c.getBlockState(bp).getLightEmission();if(emission>0){emissionCount++;if(bl<emission)emissionViolations++;}blockMax=Math.max(blockMax,bl);skyMax=Math.max(skyMax,sl);lights.write(bl);lights.write(sl);}byte[] lightRaw=lights.toByteArray();Files.write(folder.resolve(prefix+".light.bytes"),lightRaw);
  require(emissionViolations==0,"source light propagation violations "+emissionViolations);
  System.out.printf("SAVE_ROW,%d,%s,%d,%d,%d,%d,%s,%s,%s,%d,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%s%n",tf.seed,dim,pos.getMinBlockX(),pos.getMinBlockZ(),c.getMinY(),c.getHeight(),c.getPersistedStatus().getName(),sha(pre),sha(post),changed,sha(rebuilt),sha(lightRaw),ser.blockLightSections,ser.skyLightSections,blockMax,skyMax,emissionCount,emissionViolations,ser.data.packedTicks().blocks().size(),ser.data.packedTicks().fluids().size(),ser.data.blockEntities().size(),solidStats(post));
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();var layers=RegistryLayer.createRegistryAccess();var staticRegs=layers.getLayer(RegistryLayer.STATIC);
  try(var resources=new MultiPackResourceManager(PackType.SERVER_DATA,List.of(ServerPacksSource.createVanillaPackSource().fullResources()))){var tags=TagLoader.loadTagsForExistingRegistries(resources,staticRegs);var lookups=TagLoader.buildUpdatedLookups(staticRegs,tags);var worldRegs=RegistryDataLoader.load(resources,lookups,RegistryDataLoader.WORLD_REGISTRIES,Runnable::run).join();for(var t:tags)t.apply();var regs=layers.replaceFrom(RegistryLayer.WORLD,worldRegs).compositeAccess();require(regs.registries().count()>=140,"native data registries incomplete");long uncarvable=java.util.stream.StreamSupport.stream(BuiltInRegistries.BLOCK.getTagOrEmpty(BlockTags.UNCARVABLE).spliterator(),false).count();require(uncarvable>0,"block tags missing");var worlds=WorldPresets.createNormalWorldDimensions(regs);
   Path out=Paths.get(args[0]);Files.createDirectories(out);System.out.printf("NATIVE_META,%s,%s,%d,%d,%d,%d,%d,%s%n",SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS,SharedConstants.WORLD_VERSION,tags.size(),regs.registries().count(),uncarvable,ChunkPyramid.GENERATION_PYRAMID.getStepTo(ChunkStatus.FEATURES).blockStateWriteRadius(),Boolean.getBoolean("ashen.probe.allowPreFeatureEmptyLight"));
   int radius=Integer.parseInt(args[1]);require(radius>=2&&radius<=4,"supported halo radius 2..4");
   for(int i=2;i<args.length;i+=4){long seed=Long.parseLong(args[i]);String dim=args[i+1];int x=Integer.parseInt(args[i+2]),z=Integer.parseInt(args[i+3]);require(x%16==0&&z%16==0,"chunk alignment");int cx=x>>4,cz=z>>4;TerrainFactory tf=new TerrainFactory(regs,worlds,seed,dim);var start=System.nanoTime();var map=makeRegion(tf,cx,cz,radius);int exportRadius=radius-2;Map<ChunkPos,byte[]> pre=new HashMap<>();for(int qx=cx-exportRadius;qx<=cx+exportRadius;qx++)for(int qz=cz-exportRadius;qz<=cz+exportRadius;qz++){var c=map.get(new ChunkPos(qx,qz));pre.put(c.getPos(),raw(c));}
    BoundedRegion region=new BoundedRegion(tf,map);if(Boolean.getBoolean("ashen.probe.allowPreFeatureEmptyLight")) region.lighting=new LevelLightEngine(region.chunkSource,true,tf.type.hasSkyLight());StructureManager structures=new StructureManager(region.world,new WorldOptions(seed,false,false),null);require(!structures.shouldGenerateStructures(),"structures must be excluded");boolean done=false;int featureChunkCount=0;String featureFailure="none";try{for(int qx=cx-radius+1;qx<=cx+radius-1;qx++)for(int qz=cz-radius+1;qz<=cz+radius-1;qz++){ChunkPos pos=new ChunkPos(qx,qz);var c=map.get(pos);region.select(pos);tf.gen.applyBiomeDecoration(region.world,c,structures);c.setPersistedStatus(ChunkStatus.FEATURES);featureChunkCount++;}done=true;}catch(Throwable e){featureFailure=String.valueOf(region.failure==null?e:region.failure).replace('\n',' ');System.out.println("FEATURE_HOLD,"+seed+","+dim+","+x+","+z+","+featureFailure);e.printStackTrace(System.err);}
    if(!done){ System.out.printf("FAILED_ATTEMPT,%d,%s,%d,%d,%d,%d,%d,%d,%d%n",seed,dim,x,z,featureChunkCount,region.featureCalls,region.writes,region.rejectedWrites,region.methodCounts.size()); // never silently promote partially mutated terrain: regenerate clean native terrain and serialize that distinct stage.
      map=makeRegion(tf,cx,cz,radius);region=new BoundedRegion(tf,map);for(var q:pre.entrySet())require(Arrays.equals(q.getValue(),raw(map.get(q.getKey()))),"clean native terrain replay differs after adapter failure");
    }
    System.out.printf("FEATURE_META,%d,%s,%d,%d,%s,%d,%d,%d,%d,%d,%d,%d%n",seed,dim,x,z,done,featureChunkCount,region.featureCalls,region.featuresSeen.size(),region.writes,region.rejectedWrites,region.poiStateChangesOmitted,region.blockEntitiesWritten);
    if(done)for(var q:region.featuresSeen.entrySet())System.out.printf("FEATURE_ID,%d,%s,%d,%d,%s,%d%n",seed,dim,x,z,q.getKey(),q.getValue());
    light(region);Path folder=out.resolve(seed+"_"+dim+"_"+x+"_"+z);List<ChunkPos> toExport=new ArrayList<>(pre.keySet());toExport.sort(Comparator.comparingInt(ChunkPos::x).thenComparingInt(ChunkPos::z));for(ChunkPos q:toExport)writeRegion(tf,region,map.get(q),folder,dim,pre.get(q),done);
    System.out.printf("CASE_COMPLETE,%d,%s,%d,%d,%d,%d,%s,%f%n",seed,dim,x,z,map.size(),pre.size(),done,(System.nanoTime()-start)/1e9);
   }
   for(BlockState b:Block.BLOCK_STATE_REGISTRY)System.out.printf("STATE_ID,%d,%s%n",Block.BLOCK_STATE_REGISTRY.getId(b),BuiltInRegistries.BLOCK.getKey(b.getBlock()));
  }
 }
}
