import net.minecraft.client.RotatingSectionStorage;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.LevelHeightAccessor;
import java.util.*;
import java.nio.file.*;
import java.io.*;
import java.security.*;
/** Actual official client generic rotating section storage with inert diagnostic values, no renderer/client/GL/mesh. */
public final class NativeRotatingStorageProbe{
 static final int[] D={2,4,8,12,16,24,32};
 static class V implements RotatingSectionStorage.Value{
  final int index;long node;int changes=0;
  V(int i,long n){index=i;node=n;}
  public long getSectionNode(){return node;}
  public void setSectionNode(long n){node=n;changes++;}
 }
 record Pos(int x,int y,int z){}
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte q:b)s.append(String.format(Locale.ROOT,"%02x",q&255));return s.toString();}
 static String save(Path p,Set<Pos> q)throws Exception{
  List<Pos> rows=new ArrayList<>(q);rows.sort(Comparator.comparingInt(Pos::x).thenComparingInt(Pos::y).thenComparingInt(Pos::z));
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();DataOutputStream data=new DataOutputStream(bytes);
  for(Pos pos:rows){data.writeInt(pos.x);data.writeInt(pos.y);data.writeInt(pos.z);}
  byte[] raw=bytes.toByteArray();Files.write(p,raw);return hex(MessageDigest.getInstance("SHA-256").digest(raw));
 }
 static Set<Pos> positions(RotatingSectionStorage<V> a){Set<Pos> out=new HashSet<>();Set<Integer> ids=new HashSet<>();
  a.forEach(v->{long q=v.getSectionNode();need(ids.add(v.index)&&out.add(new Pos(SectionPos.x(q),SectionPos.y(q),SectionPos.z(q))),"unique native inert slot and node");});
  need(out.size()==a.size(),"native storage size");return out;
 }
 static long changes(RotatingSectionStorage<V>a){long[] n={0};a.forEach(v->n[0]+=v.changes);return n[0];}
 static void iteratorAudit(String tag,int step,RotatingSectionStorage<V>a){Set<Integer> seen=new HashSet<>();for(V v:a)need(seen.add(v.index),"native iterator duplicates");Set<Integer> all=new HashSet<>();a.forEach(v->need(all.add(v.index),"native foreach duplicates"));Set<Integer> missing=new HashSet<>(all);missing.removeAll(seen);need(all.size()==a.size()&&seen.size()==a.size()-1&&missing.equals(Set.of(a.size()-1)),"native iterator omits last slot");System.out.printf("STORAGE_ITERATOR,%s,%d,%d,%d,%d,%d%n",tag,step,a.size(),all.size(),seen.size(),missing.iterator().next());}
 static Set<Pos> intersection(Set<Pos>a,Set<Pos>b){Set<Pos> r=new HashSet<>(a);r.retainAll(b);return r;}
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);Path out=Paths.get(args[0]);Files.createDirectory(out);
  for(int d:D)for(int[] profile:new int[][]{{-64,384},{0,256}}){
   int mn=profile[0],height=profile[1];LevelHeightAccessor acc=LevelHeightAccessor.create(mn,height);
   int lo=acc.getMinSectionY(),hi=acc.getMaxSectionY(),vert=acc.getSectionsCount();
   String tag=(mn==-64?"overworld":"nether_end")+"_"+d;
   RotatingSectionStorage<V>a=new RotatingSectionStorage<>(d,lo,hi,V::new);
   need(a.radius()==d&&a.minY()==lo&&a.maxY()==hi&&a.height()==vert&&a.size()==(2*d+1)*(2*d+1)*vert,"native grid capacity");
   Set<Pos> old=positions(a);iteratorAudit(tag,-1,a);long total=changes(a);need(total==0,"fresh inert values");
   for(int t=0;t<6;t++){
    int[][] centers={{0,0,0},{0,0,0},{1,0,0},{2,0,-1},{-784427,0,784426},{-784426,0,784426}};
    int[] c=centers[t];boolean moved=a.repositionCenter(SectionPos.of(c[0],c[1],c[2]));
    Set<Pos> now=positions(a);iteratorAudit(tag,t,a);long change=changes(a)-total;total=changes(a);
    Set<Pos> overlap=intersection(old,now);need(change==now.size()-overlap.size(),"native inert slot reassignments");
    need(moved==(t!=1),"center movement trigger");
    for(int x=c[0]-d;x<=c[0]+d;x++)for(int y=lo;y<=hi;y++)for(int z=c[2]-d;z<=c[2]+d;z++){
     V v=a.getValue(x,y,z);need(v!=null&&v.getSectionNode()==SectionPos.asLong(x,y,z)&&now.contains(new Pos(x,y,z)),"actual native mapped section");
    }
    need(a.getValue(c[0]-d-1,lo,c[2])==null&&a.getValue(c[0],hi+1,c[2])==null,"outside section storage null");
    String name=tag+"_step"+t+".bin";String hash=save(out.resolve(name),now);
    System.out.printf("STORAGE_ROW,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%s,%d,%d,%d,%s%n",tag,d,mn,height,lo,hi,c[0],c[1],c[2],t,moved,a.size(),overlap.size(),change,hash);
    old=now;
   }
  }
  System.out.println("NATIVE_ROTATING_STORAGE_PASS");
 }
}
