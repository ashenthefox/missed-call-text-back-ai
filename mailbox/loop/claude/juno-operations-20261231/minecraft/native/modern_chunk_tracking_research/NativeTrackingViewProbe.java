import net.minecraft.server.level.ChunkTrackingView;
import net.minecraft.world.level.ChunkPos;
import java.util.*;
import java.nio.file.*;
import java.io.*;
import java.security.*;
/** Actual native modern server ChunkTrackingView pure set membership, no server/player/chunk loading. */
public final class NativeTrackingViewProbe{
 static final int[] D={2,4,8,12,16,24,32};
 static final int[][] CENTERS={{0,0},{784426,-784427},{-784427,784426},{0,-200000}};
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte q:b)s.append(String.format(Locale.ROOT,"%02x",q&255));return s.toString();}
 static Set<ChunkPos> members(ChunkTrackingView v){Set<ChunkPos> q=new HashSet<>();v.forEach(p->need(q.add(p),"duplicate native foreach"));return q;}
 static Set<ChunkPos> direct(ChunkTrackingView v,int x,int z,int d,boolean core){
  Set<ChunkPos> q=new HashSet<>();for(int a=x-d-3;a<=x+d+3;a++)for(int b=z-d-3;b<=z+d+3;b++){boolean yes=core?v.isInViewDistance(a,b):v.contains(a,b);if(yes)q.add(new ChunkPos(a,b));}
  return q;
 }
 static String save(Path out,String name,Set<ChunkPos> q)throws Exception{
  List<ChunkPos> rows=new ArrayList<>(q);rows.sort(Comparator.comparingInt(ChunkPos::x).thenComparingInt(ChunkPos::z));
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();DataOutputStream data=new DataOutputStream(bytes);
  for(ChunkPos p:rows){data.writeInt(p.x());data.writeInt(p.z());}
  byte[] raw=bytes.toByteArray();Files.write(out.resolve(name+".bin"),raw);return hex(MessageDigest.getInstance("SHA-256").digest(raw));
 }
 static Set<ChunkPos> minus(Set<ChunkPos> a,Set<ChunkPos> b){Set<ChunkPos> q=new HashSet<>(a);q.removeAll(b);return q;}
 static Set<ChunkPos> intersect(Set<ChunkPos>a,Set<ChunkPos>b){Set<ChunkPos> q=new HashSet<>(a);q.retainAll(b);return q;}
 static void dx(Path out,String tag,ChunkTrackingView a,ChunkTrackingView b,Set<ChunkPos> old,Set<ChunkPos> next)throws Exception{
  Set<ChunkPos> added=new HashSet<>(),removed=new HashSet<>();
  ChunkTrackingView.difference(a,b,p->need(added.add(p),"duplicate native add"),p->need(removed.add(p),"duplicate native remove"));
  need(added.equals(minus(next,old))&&removed.equals(minus(old,next)),"native difference vs exact sets");
  System.out.printf("TRACK_DIFF,%s,%d,%d,%d,%d,%d,%s,%s%n",tag,old.size(),next.size(),intersect(old,next).size(),added.size(),removed.size(),save(out,tag+"_add",added),save(out,tag+"_remove",removed));
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);Path out=Paths.get(args[0]);Files.createDirectory(out);
  need(members(ChunkTrackingView.EMPTY).isEmpty(),"empty view");
  for(int d:D)for(int[] c:CENTERS){
   int x=c[0],z=c[1];String tag=d+"_"+x+"_"+z;
   ChunkTrackingView a=ChunkTrackingView.of(new ChunkPos(x,z),d);
   Set<ChunkPos> old=members(a),core=direct(a,x,z,d,true);
   need(old.equals(direct(a,x,z,d,false))&&old.containsAll(core),"actual native view vs foreach/core");
   System.out.printf("TRACK_VIEW,%s,%d,%d,%d,%d,%d,%s,%s%n",tag,d,x,z,old.size(),core.size(),save(out,tag+"_track",old),save(out,tag+"_core",core));
   dx(out,tag+"_from_empty",ChunkTrackingView.EMPTY,a,Set.of(),old);
   dx(out,tag+"_to_empty",a,ChunkTrackingView.EMPTY,old,Set.of());
   for(int[] s:new int[][]{{0,0},{1,0},{1,-1},{2*d+10,0}}){
    int xx=x+s[0],zz=z+s[1];String key=tag+"_shift_"+s[0]+"_"+s[1];
    ChunkTrackingView b=ChunkTrackingView.of(new ChunkPos(xx,zz),d);Set<ChunkPos> next=members(b),nextCore=direct(b,xx,zz,d,true);
    need(next.equals(direct(b,xx,zz,d,false))&&next.containsAll(nextCore),"native shifted view");
    System.out.printf("TRACK_SHIFT,%s,%d,%d,%d,%d,%d,%s,%s%n",key,d,xx,zz,next.size(),nextCore.size(),save(out,key+"_track",next),save(out,key+"_core",nextCore));
    dx(out,key,a,b,old,next);
   }
  }
  System.out.println("NATIVE_TRACKING_VIEW_PASS");
 }
}
