import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.Blocks;
import java.util.*;
import java.io.*;
import java.nio.file.*;
import java.lang.reflect.Field;
import java.security.*;
/** Exact modern native base-column only. Condition flags differ only in Farlands debug property. */
public final class ModernExpandedColumnProbe{
 static final long[] SEEDS={0,1,-1,20261230,987654321,-987654321,2147483647L,-2147483648L};
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte q:b)s.append(String.format(Locale.ROOT,"%02x",q&255));return s.toString();}
 static class Counts {
  int air=0,water=0,lava=0,solid=0,other=0,low=Integer.MAX_VALUE,top=Integer.MIN_VALUE;
  void add(BlockState b,int y){if(b.isAir())air++;else if(b.is(Blocks.WATER))water++;else if(b.is(Blocks.LAVA))lava++;else if(b.isSolid()){solid++;low=Math.min(low,y);top=Math.max(top,y);}else other++;}
  int size(){return air+water+lava+solid+other;}
  String data(){return air+","+water+","+lava+","+solid+","+other+","+(solid==0?"none":Integer.toString(low))+","+(solid==0?"none":Integer.toString(top));}
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();
  HolderLookup.Provider lookup=VanillaRegistries.createWorldLookup();WorldDimensions worlds=WorldPresets.createNormalWorldDimensions(lookup);
  String mode=args[0];need(SharedConstants.DEBUG_ENABLED&&SharedConstants.DEBUG_ENABLE_FARLANDS==mode.equals("farlands_debug"),"exact matched toggle flags"); 
  Path out=Paths.get(args[1]);Files.createDirectory(out);
  List<String> coordinates=new ArrayList<>(Files.readAllLines(Paths.get(args[2])));
  if(args.length>3&&args[3].equals("reverse"))Collections.reverse(coordinates);
  var minField=NoiseColumn.class.getDeclaredField("minY");minField.setAccessible(true);
  var arrayField=NoiseColumn.class.getDeclaredField("column");arrayField.setAccessible(true);
  TreeMap<Integer,String> encountered=new TreeMap<>();
  System.out.printf("MODERN_GRID_META,%s,%s,%s,%d,%d,%d,%d%n",mode,SharedConstants.DEBUG_ENABLED,SharedConstants.DEBUG_ENABLE_FARLANDS,SharedConstants.WORLD_VERSION,SharedConstants.MAX_RENDER_DISTANCE,SEEDS.length,coordinates.size());
  for(long seed:SEEDS){
   String current="";NoiseBasedChunkGenerator gen=null;RandomState random=null;int mn=0,h=0,noiseMin=0,noiseH=0;Set<String> seen=new HashSet<>();
   for(String l:coordinates){
    String[] pair=l.split("\t");String dim=pair[0];int x=Integer.parseInt(pair[1]),z=Integer.parseInt(pair[2]);need(seen.add(l),"unique grid");
    if(!dim.equals(current)){
     ResourceKey<LevelStem> key=switch(dim){case "overworld"->LevelStem.OVERWORLD;case "the_nether"->LevelStem.NETHER;case "the_end"->LevelStem.END;default->throw new IllegalArgumentException(dim);};
     LevelStem stem=worlds.get(key).orElseThrow();gen=(NoiseBasedChunkGenerator)stem.generator();var settings=gen.generatorSettings().value();
     random=RandomState.create(lookup.lookupOrThrow(Registries.NOISE),seed,settings);
     mn=stem.type().value().minY();h=stem.type().value().height();noiseMin=settings.noiseSettings().minY();noiseH=settings.noiseSettings().height();current=dim;
    }
    NoiseColumn column=gen.getBaseColumn(x,z,LevelHeightAccessor.create(mn,h),random);
    int actualMin=minField.getInt(column);BlockState[] active=(BlockState[])arrayField.get(column);int actualH=active.length;
    need(actualMin>=mn&&actualMin+actualH<=mn+h,"native active interval within dimension");
    Counts counts=new Counts(),activeCounts=new Counts();TreeMap<Integer,Integer> ids=new TreeMap<>();
    ByteArrayOutputStream bytes=new ByteArrayOutputStream(h*4);DataOutputStream b=new DataOutputStream(bytes);
    for(int y=mn;y<mn+h;y++){
     BlockState state=column.getBlock(y);int id=Block.BLOCK_STATE_REGISTRY.getId(state);need(id>=0,"native state id");b.writeInt(id);
     ids.merge(id,1,Integer::sum);counts.add(state,y);
     if(y>=actualMin&&y<actualMin+actualH){need(state==active[y-actualMin],"column state equality");activeCounts.add(state,y);}else need(state.isAir(),"native accessor padding air");
     encountered.put(id,BuiltInRegistries.BLOCK.getKey(state.getBlock())+":"+state.isAir()+":"+state.is(Blocks.WATER)+":"+state.is(Blocks.LAVA)+":"+state.isSolid()+":"+state.getFluidState().isEmpty());
    }
    byte[] raw=bytes.toByteArray();need(raw.length==4*h&&counts.size()==h&&activeCounts.size()==actualH,"raw shape");
    StringBuilder idCount=new StringBuilder();for(var e:ids.entrySet()){if(idCount.length()>0)idCount.append(';');idCount.append(e.getKey()).append(':').append(e.getValue());}
    String name=seed+"_"+dim+"_"+x+"_"+z+".states";Files.write(out.resolve(name),raw);
    System.out.printf("MODERN_GRID_ROW,%s,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%s,%s,%s,%s%n",mode,seed,dim,x,z,mn,h,noiseMin,noiseH,actualMin,actualH,counts.data(),activeCounts.data(),hex(MessageDigest.getInstance("SHA-256").digest(raw)),idCount);
   }
   System.out.printf("MODERN_GRID_SEED_PASS,%s,%d,%d%n",mode,seed,seen.size());
  }
  for(var e:encountered.entrySet())System.out.printf("MODERN_GRID_STATE,%s,%d,%s%n",mode,e.getKey(),e.getValue());
  System.out.printf("MODERN_GRID_PASS,%s,%d%n",mode,SEEDS.length*coordinates.size());
 }
}
