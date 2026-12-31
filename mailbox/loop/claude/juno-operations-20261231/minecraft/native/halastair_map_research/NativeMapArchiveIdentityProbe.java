import com.google.gson.JsonParser;
import com.mojang.serialization.JsonOps;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.*;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.ReloadableServerRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.RegistryOps;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.resources.MultiPackResourceManager;
import net.minecraft.server.packs.repository.ServerPacksSource;
import net.minecraft.tags.TagLoader;
import net.minecraft.resources.RegistryDataLoader;
import net.minecraft.server.RegistryLayer;
import net.minecraft.world.item.*;
import net.minecraft.world.item.crafting.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.maps.*;
import net.minecraft.world.level.storage.SavedDataStorage;
import net.minecraft.util.datafix.DataFixers;
import net.minecraft.network.chat.Component;
import net.minecraft.nbt.*;
import java.nio.file.*;
import java.util.*;
import java.util.function.Predicate;
import java.security.MessageDigest;
/** Native official 26.3-pre2 map recipe, ID/saved record persistence and direct APIs in disposable folders, no ServerLevel/player/client. */
public final class NativeMapArchiveIdentityProbe {
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static String sha(byte[] a)throws Exception{return java.util.HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(a));}
 static MapId id(ItemStack s){return Objects.requireNonNull(s.get(DataComponents.MAP_ID));}
 static ItemStack item(MapId id){ItemStack s=new ItemStack(Items.FILLED_MAP);s.set(DataComponents.MAP_ID,id);return s;}
 static CraftingInput craft(ItemStack input,int blanks){List<ItemStack> a=new ArrayList<>();a.add(input);for(int i=0;i<blanks;i++)a.add(new ItemStack(Items.MAP));while(a.size()<9)a.add(ItemStack.EMPTY);return CraftingInput.of(3,3,a);}
 static MapItemSavedData fresh(){return MapItemSavedData.createFresh(32,48,(byte)1,true,false,Level.OVERWORLD);}
 static void seedColors(MapItemSavedData d){need(d.updateColor(4,5,(byte)12)&&d.updateColor(8,9,(byte)24)&&d.updateColor(12,13,(byte)36),"native sparse color set");}
 static int decorCount(MapItemSavedData d){int n=0;for(var x:d.getDecorations())n++;return n;}
 static void bytes(Path dir,String tag,MapItemSavedData d)throws Exception{need(d.colors.length==16384,"native map pixels");Files.write(dir.resolve(tag+".colors.bin"),d.colors);}
 static MapItemSavedData get(SavedDataStorage storage,ItemStack s){return storage.get(MapItemSavedData.type(id(s)));}
 static void writeItem(Path p,RegistryAccess regs,ItemStack s)throws Exception{
  Tag q=ItemStack.CODEC.encodeStart(RegistryOps.create(NbtOps.INSTANCE,regs),s).getOrThrow();need(q instanceof CompoundTag,"item codec NBT compound");NbtIo.writeCompressed((CompoundTag)q,p);
 }
 static ItemStack readItem(Path p,RegistryAccess regs)throws Exception{return ItemStack.CODEC.parse(RegistryOps.create(NbtOps.INSTANCE,regs),NbtIo.readCompressed(p,NbtAccounter.unlimitedHeap())).getOrThrow();}
 @SuppressWarnings("unchecked") static Predicate<ItemStack> nativeMatcher(ItemStack s)throws Exception{
  var m=MapItemSavedData.class.getDeclaredMethod("mapMatcher",ItemStack.class);m.setAccessible(true);return (Predicate<ItemStack>)m.invoke(null,s);
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);SharedConstants.tryDetectVersion();Bootstrap.bootStrap();Path out=Paths.get(args[0]);Files.createDirectory(out);Path storeDir=out.resolve("native_map_data"),itemDir=out.resolve("native_item_records");Files.createDirectories(storeDir);Files.createDirectories(itemDir);
  var layers=RegistryLayer.createRegistryAccess();var staticRegs=layers.getLayer(RegistryLayer.STATIC);
  try(var resources=new MultiPackResourceManager(PackType.SERVER_DATA,List.of(ServerPacksSource.createVanillaPackSource().fullResources()))){
   var tags=TagLoader.loadTagsForExistingRegistries(resources,staticRegs);var lookups=TagLoader.buildUpdatedLookups(staticRegs,tags);var worldRegs=RegistryDataLoader.load(resources,lookups,RegistryDataLoader.WORLD_REGISTRIES,Runnable::run).join();var loaded=ReloadableServerRegistries.reload(layers.replaceFrom(RegistryLayer.WORLD,worldRegs),tags,resources,Runnable::run).join();var pendingComponents=BuiltInRegistries.DATA_COMPONENT_INITIALIZERS.build(loaded.lookupWithUpdatedTags());for(var t:tags)t.apply();for(var pending:pendingComponents)pending.apply();RegistryAccess regs=loaded.layers().compositeAccess();System.out.printf("MAP_REGISTRIES,%d,%d%n",regs.registries().count(),pendingComponents.size());
   String json;try(var r=resources.getResourceOrThrow(Identifier.withDefaultNamespace("recipe/map_cloning.json")).openAsReader()){StringBuilder q=new StringBuilder();for(int c;(c=r.read())>=0;)q.append((char)c);json=q.toString();}
   var recipe=Recipe.DIRECT_CODEC.parse(RegistryOps.create(JsonOps.INSTANCE,regs),JsonParser.parseString(json)).getOrThrow();need(recipe instanceof TransmuteRecipe,"native map clone recipe");var clone=(TransmuteRecipe)recipe;System.out.printf("MAP_RECIPE,%s,%s%n",recipe.getClass().getName(),sha(json.getBytes(java.nio.charset.StandardCharsets.UTF_8)));
   MapId a,b,c,d,e;byte[] initial,changed,lockedMutated;ItemStack original,copy1,copy2,independent,archive,directLocked,scaled;
   try(var storage=new SavedDataStorage(storeDir,DataFixers.getDataFixer(),regs)){
    MapIndex index=storage.computeIfAbsent(MapIndex.TYPE);
    a=index.getNextMapId();b=index.getNextMapId();c=index.getNextMapId();d=index.getNextMapId();e=index.getNextMapId();
    need(a.id()==0&&b.id()==1&&c.id()==2&&d.id()==3&&e.id()==4,"native sequential independent ID allocator");
    var ma=fresh();var mb=fresh();seedColors(ma);seedColors(mb);need(Arrays.equals(ma.colors,mb.colors)&&ma!=mb,"same pixels/different data objects");
    initial=ma.colors.clone();var mc=ma.locked();var md=ma.locked();var me=ma.scaled();need(mc.locked&&md.locked&&!me.locked&&mc.colors!=ma.colors&&Arrays.equals(mc.colors,initial)&&Arrays.equals(md.colors,initial)&&me.scale==ma.scale+1,"native locked copy/scaled status");
    need(Arrays.equals(me.colors,new byte[16384]),"native scaled map starts empty");
    storage.set(MapItemSavedData.type(a),ma);storage.set(MapItemSavedData.type(b),mb);storage.set(MapItemSavedData.type(c),mc);storage.set(MapItemSavedData.type(d),md);storage.set(MapItemSavedData.type(e),me);
    original=item(a);original.set(DataComponents.CUSTOM_NAME,Component.literal("ARCHIVAL_DIAGNOSTIC_ORIGINAL"));
    MapItemSavedData.addTargetDecoration(original,new BlockPos(4,64,5),"diagnostic_target_only",MapDecorationTypes.RED_MARKER);
    CraftingInput single=craft(original,1),eight=craft(original,8);need(clone.matches(single,null)&&clone.matches(eight,null)&&!clone.matches(craft(original,0),null),"actual native clone recipe matches");
    var r=clone.assemble(single);var r8=clone.assemble(eight);need(r.getCount()==2&&r8.getCount()==9&&id(r).equals(a)&&id(r8).equals(a),"actual clone output counts/shared ID");
    need(Objects.equals(r.get(DataComponents.MAP_DECORATIONS),original.get(DataComponents.MAP_DECORATIONS))&&Objects.equals(r.get(DataComponents.CUSTOM_NAME),original.get(DataComponents.CUSTOM_NAME)),"clone components preserved");
    List<ItemStack> wrong=new ArrayList<>(List.of(original,new ItemStack(Items.PAPER)));while(wrong.size()<9)wrong.add(ItemStack.EMPTY);need(!clone.matches(CraftingInput.of(3,3,wrong),null),"wrong material accepted");
    List<ItemStack> two=new ArrayList<>(List.of(original,item(b),new ItemStack(Items.MAP)));while(two.size()<9)two.add(ItemStack.EMPTY);need(!clone.matches(CraftingInput.of(3,3,two),null),"two filled maps accepted");
    copy1=r.copyWithCount(1);copy2=r.copyWithCount(1);copy2.set(DataComponents.CUSTOM_NAME,Component.literal("ARCHIVAL_DIAGNOSTIC_RENAMED_COPY"));
    independent=item(b);archive=item(c);directLocked=item(d);scaled=item(e);
    var matcher=nativeMatcher(original);need(matcher.test(copy1)&&matcher.test(copy2)&&!matcher.test(independent)&&!matcher.test(archive),"native mapMatcher ignores rename but distinguishes data ID");
    need(get(storage,original)==get(storage,copy1)&&get(storage,copy1)==get(storage,copy2)&&get(storage,copy1)!=get(storage,independent),"native storage shared type identity");
    bytes(out,"A_initial",ma);bytes(out,"B_initial_equal_pixels",mb);bytes(out,"C_locked_snapshot_initial",mc);bytes(out,"D_locked_direct_control_initial",md);bytes(out,"E_scaled_fresh_empty",me);
    System.out.printf("MAP_IDENTITIES,%d,%d,%d,%d,%d,%d,%d,%d,%d,%s%n",a.id(),b.id(),c.id(),d.id(),e.id(),r.getCount(),r8.getCount(),ma.centerX,ma.centerZ,ma.dimension.identifier());
    System.out.printf("MAP_INITIAL,%s,%s,%s,%s,%s,%s,%s%n",sha(ma.colors),sha(mb.colors),sha(mc.colors),sha(md.colors),sha(me.colors),mc.locked,me.scale);
    storage.saveAndJoin(); // stock map-only native persistence, no full world save.
    need(get(storage,copy1).updateColor(4,5,(byte)45)&&!get(storage,copy2).updateColor(4,5,(byte)45),"native mutation reflected across shared copies");
    changed=ma.colors.clone();need(!Arrays.equals(initial,changed)&&Arrays.equals(mb.colors,initial)&&Arrays.equals(mc.colors,initial)&&Arrays.equals(md.colors,initial),"independent ID/lock snapshot stayed fixed");
    // Direct API only diagnostic control: low-level map colors setter does not enforce normal locked map update gate.
    need(md.locked&&md.updateColor(8,9,(byte)57),"native direct locked API mutation");lockedMutated=md.colors.clone();need(!Arrays.equals(initial,lockedMutated)&&Arrays.equals(mc.colors,initial),"separate locked object remains unchanged");
    ma.addClientSideDecorations(List.of(new MapDecoration(MapDecorationTypes.RED_MARKER,(byte)12,(byte)13,(byte)1,Optional.of(Component.literal("DIAGNOSTIC_TRANSIENT_MARKER_NOT_A_PLAYER")))));
    need(decorCount(ma)==1,"native transient decoration");
    bytes(out,"A_updated",ma);bytes(out,"B_independent_after_A_update",mb);bytes(out,"C_snapshot_after_A_update",mc);bytes(out,"D_locked_direct_mutation",md);
    System.out.printf("MAP_UPDATE,%s,%s,%s,%s,%s,%d,%s%n",sha(ma.colors),sha(get(storage,copy1).colors),sha(get(storage,copy2).colors),sha(mb.colors),sha(mc.colors),decorCount(ma),sha(md.colors));
    String[] names={"original","clone_1","clone_2_renamed","independent_equal_initial_pixels","locked_snapshot","locked_direct_control","scaled_empty"};
    ItemStack[] items={original,copy1,copy2,independent,archive,directLocked,scaled};
    for(int i=0;i<names.length;i++){writeItem(itemDir.resolve(names[i]+".dat"),regs,items[i]);System.out.printf("ITEM_RECORD,%s,%d%n",names[i],id(items[i]).id());}
    storage.saveAndJoin();
   }
   try(var restored=new SavedDataStorage(storeDir,DataFixers.getDataFixer(),regs)){
    var oa=readItem(itemDir.resolve("original.dat"),regs);var ca=readItem(itemDir.resolve("clone_1.dat"),regs);var cb=readItem(itemDir.resolve("clone_2_renamed.dat"),regs);var ib=readItem(itemDir.resolve("independent_equal_initial_pixels.dat"),regs);var lc=readItem(itemDir.resolve("locked_snapshot.dat"),regs);var ld=readItem(itemDir.resolve("locked_direct_control.dat"),regs);var sc=readItem(itemDir.resolve("scaled_empty.dat"),regs);
    need(id(oa).equals(a)&&id(ca).equals(a)&&id(cb).equals(a)&&!oa.get(DataComponents.CUSTOM_NAME).equals(cb.get(DataComponents.CUSTOM_NAME))&&id(ib).equals(b)&&id(lc).equals(c)&&id(ld).equals(d)&&id(sc).equals(e),"native item codec readback");
    need(Objects.equals(oa.get(DataComponents.MAP_DECORATIONS),ca.get(DataComponents.MAP_DECORATIONS)),"saved item target decoration");
    var ra=get(restored,oa);need(ra==get(restored,ca)&&ra==get(restored,cb)&&Arrays.equals(ra.colors,changed),"native restored shared ID");
    var rb=get(restored,ib);var rc=get(restored,lc);var rd=get(restored,ld);var re=get(restored,sc);
    need(Arrays.equals(rb.colors,initial)&&Arrays.equals(rc.colors,initial)&&rc.locked&&Arrays.equals(rd.colors,lockedMutated)&&rd.locked&&Arrays.equals(re.colors,new byte[16384])&&decorCount(ra)==0,"native restored independent/locked/scaled data and transient decoration omission");
    int next=restored.computeIfAbsent(MapIndex.TYPE).getNextMapId().id();need(next==5,"native map index persistence");
    bytes(out,"A_restored",ra);bytes(out,"B_restored",rb);bytes(out,"C_restored_locked",rc);bytes(out,"D_restored_direct_locked",rd);bytes(out,"E_restored_scaled",re);
    System.out.printf("MAP_RESTORE,%s,%s,%s,%s,%s,%d,%d,%s,%s%n",sha(ra.colors),sha(rb.colors),sha(rc.colors),sha(rd.colors),sha(re.colors),decorCount(ra),next,rc.locked,rd.locked);
   }
  }
  System.out.println("NATIVE_MAP_ARCHIVE_IDENTITY_PASS");
 }
}
