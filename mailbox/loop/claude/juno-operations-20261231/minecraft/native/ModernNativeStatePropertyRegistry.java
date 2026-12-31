import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;
import java.util.TreeMap;
public class ModernNativeStatePropertyRegistry {
 static <T extends Comparable<T>> String val(BlockState s,Property<T> p){return p.getName(s.getValue(p));}
 public static void main(String[] a) {
  SharedConstants.tryDetectVersion();Bootstrap.bootStrap();
  for(BlockState b:Block.BLOCK_STATE_REGISTRY){
   TreeMap<String,String> m=new TreeMap<>();for(Property<?> p:b.getProperties())m.put(p.getName(),val(b,p));
   StringBuilder q=new StringBuilder();for(var e:m.entrySet()){if(q.length()>0)q.append(';');q.append(e.getKey()).append('=').append(e.getValue());}
   System.out.printf("STATE_PROPERTY,%d,%s,%s,%s%n",Block.BLOCK_STATE_REGISTRY.getId(b),BuiltInRegistries.BLOCK.getKey(b.getBlock()),q,b==b.getBlock().defaultBlockState());
  }
 }
}
