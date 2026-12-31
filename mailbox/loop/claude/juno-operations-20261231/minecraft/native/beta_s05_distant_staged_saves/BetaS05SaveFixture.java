import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
/** Actual Beta native stock save paths on isolated disposable files. Synthetic inert gs record only, never ticked or added to entity/chunk list. */
public class BetaS05SaveFixture{
 static final long SEED=1;static final String[] NAMES={"ASHEN_BETA1_S05_TALL_STAGED","ASHEN_BETA1_S05_NO_TALL_STAGED"};static final int[] X={12560008,13000008},Z={8,8};
 static class StagedPlayerRecord extends gs {StagedPlayerRecord(fd w){super(w);}public void v(){}}
 static void need(boolean b,String s){if(!b)throw new IllegalStateException(s);}
 static String sha(byte[] a)throws Exception{StringBuilder s=new StringBuilder();for(byte b:MessageDigest.getInstance("SHA-256").digest(a))s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();}
 static List<lm> loaded(fd w)throws Exception{need(w.w().getClass().getName().equals("ok"),"native ok provider");java.lang.reflect.Field f=ok.class.getDeclaredField("f");f.setAccessible(true);List<lm> a=new ArrayList<lm>((List<lm>)f.get(w.w()));Collections.sort(a,new Comparator<lm>(){public int compare(lm a,lm b){int q=Integer.compare(a.j,b.j);return q!=0?q:Integer.compare(a.k,b.k);}});return a;}
 static String row(String name,lm c)throws Exception{need(c.b.length==32768&&c.e.a.length==16384&&c.f.a.length==16384&&c.g.a.length==16384&&c.h.length==256,"native arrays");return String.format(Locale.ROOT,"CHUNK,%s,%d,%d,%s,%s,%s,%s,%s,%s",name,c.j,c.k,sha(c.b),sha(c.e.a),sha(c.f.a),sha(c.g.a),sha(c.h),Boolean.toString(c.o));}
 static int ground(fd w,int x,int z){for(int y=127;y>=0;y--){int id=w.a(x,y,z);if(id!=0){if(id==12){int below=y-1;while(below>=0&&(w.a(x,below,z)==12||w.a(x,below,z)==13))below--;need(below>=0,"unsupported falling material column");int base=w.a(x,below,z);need(base>0&&uu.m[base]!=null&&uu.m[base].bA.a()&&!uu.m[base].bA.d(),"sand unsupported by native solid substrate");System.out.println("SAND_SUPPORT,"+x+","+z+","+y+","+below+","+base);}else need(id==1||id==2||id==3,"stage top unsafe native id "+id);need(y<=124&&w.a(x,y+1,z)==0&&w.a(x,y+2,z)==0,"headroom");return y;}}throw new IllegalStateException("empty column");}
 static void body(fd w,StagedPlayerRecord p,int x,int y,int z){need(Math.abs(p.aW.b-(y+1))<1e-5,"actual foot AABB");need(w.a(p,p.aW).isEmpty(),"actual native collision at body");eq support=eq.b(x+.25,y+.95,z+.25,x+.75,y+1.001,z+.75);need(!w.a(p,support).isEmpty(),"native support below foot");}
 static String pose(String name,fd w,StagedPlayerRecord p,int x,int y,int z){
  need(w.s()==SEED&&w.u().a==x&&w.u().b==y&&w.u().c==z,"spawn and seed");need(p.aM==x+.5&&p.aO==z+.5&&p.aS==-90&&p.aT==0,"native pose");
  return String.format(Locale.ROOT,"POSE,%s,%d,%d,%d,%d,%d,%s,%s,%s,%s,%s,%s,%s",name,w.s(),x,y,z,w.a(x,y,z),Double.toHexString(p.aM),Double.toHexString(p.aN),Double.toHexString(p.aO),Float.toHexString(p.aS),Float.toHexString(p.aT),Double.toHexString(p.aW.b),Double.toHexString(p.aW.e));
 }
 static void create(Path root,Path rec)throws Exception{
  Files.createDirectory(root);Files.createDirectory(rec);hi manager=new hi(root.toFile());need(manager.a().contains("McRegion"),"native save manager");
  for(int i=1;i<NAMES.length;i++){
   String name=NAMES[i];int x=X[i],z=Z[i];need(x>=-32000000&&x<32000000&&z>=-32000000&&z<=32000000,"valid native domain");need(!Files.exists(root.resolve(name)),"existing save forbidden");
   wt storage=manager.a(name,false);need(storage.getClass().getName().equals("mx"),"stock save handler");fd w=new fd(storage,name,SEED);need(w.s()==SEED&&w.t.getClass().getName().equals(xa.a(0).getClass().getName()),"seed/dimension");
   int cx=x>>4,cz=z>>4;for(int j=cx-3;j<=cx+3;j++)for(int k=cz-3;k<=cz+3;k++){lm c=w.c(j,k);need(c.j==j&&c.k==k,"native coordinate alias");}
   int y=-1;StagedPlayerRecord p=null;List<int[]> candidates=new ArrayList<int[]>();final int targetX=x,targetZ=z;for(int xx=(x>>4)<<4;xx<((x>>4)<<4)+16;xx++)for(int zz=(z>>4)<<4;zz<((z>>4)<<4)+16;zz++)candidates.add(new int[]{xx,zz});Collections.sort(candidates,new Comparator<int[]>(){public int compare(int[] a,int[] b){int q=Integer.compare(Math.abs(a[0]-targetX)+Math.abs(a[1]-targetZ),Math.abs(b[0]-targetX)+Math.abs(b[1]-targetZ));if(q!=0)return q;q=Integer.compare(a[0],b[0]);return q!=0?q:Integer.compare(a[1],b[1]);}});
   for(int[] cand:candidates){try{int cy=ground(w,cand[0],cand[1]);w.a(new br(cand[0],cy,cand[1]));StagedPlayerRecord test=new StagedPlayerRecord(w);test.c(cand[0]+.5,cy+1,cand[1]+.5,-90,0);body(w,test,cand[0],cy,cand[1]);x=cand[0];z=cand[1];y=cy;p=test;break;}catch(IllegalStateException err){System.out.println("REJECT,"+name+","+cand[0]+","+cand[1]+","+err.getMessage());}}
   need(p!=null,"no safe staged pose for "+name);w.a(6000L);String pp=pose(name,w,p,x,y,z);
   need(w.d.isEmpty(),"native player list not empty");need(w.b.isEmpty()||!w.b.contains(p),"inert record must not be a world entity");
   // Only native world metadata serializer receives authored record; never added to entity/chunk list.
   w.d.add(p);List<lm> chunks=loaded(w);Set<Integer> keys=new HashSet<Integer>();List<String> snapshot=new ArrayList<String>();snapshot.add(pp);
   for(lm c:chunks){need(keys.add(yy.a(c.j,c.k)),"co-cache alias");snapshot.add(row(name,c));}
   w.a(true,null);rj.a();need(Files.isRegularFile(root.resolve(name).resolve("level.dat")),"level.dat missing");need(w.x().k()==19132,"native version");need(w.t()==6000,"time");Files.write(rec.resolve(name+".native_rows.txt"),snapshot);
   System.out.println("SAVED,"+name+","+chunks.size()+","+pp);
  }
  manager.c();System.out.println("PASS");
 }
 static void read(Path root,Path rec)throws Exception{
  hi manager=new hi(root.toFile());
  for(int i=0;i<NAMES.length;i++){
   String name=NAMES[i];need(Files.isDirectory(root.resolve(name)),"missing disposable copy");wt storage=manager.a(name,false);ei info=storage.c();need(info!=null&&info.b()==SEED&&info.k()==19132&&info.h()!=null&&info.i()==0,"native metadata read");need(info.f()==6000L,"world time read");
   fd w=new fd(storage,name,SEED);need(w.s()==SEED&&!w.s&&w.x().k()==19132,"read existing native world");bf loader=storage.a(w.t);need(loader.getClass().getName().equals("ld"),"native region loader");
   List<String> rows=Files.readAllLines(rec.resolve(name+".native_rows.txt"));int count=0;
   for(String r:rows){if(!r.startsWith("CHUNK,"))continue;String[] f=r.split(",");int cx=Integer.parseInt(f[2]),cz=Integer.parseInt(f[3]);lm c=loader.a(w,cx,cz);need(c!=null&&c.j==cx&&c.k==cz,"direct native region read missing/wrong coordinate");String actual=row(name,c);String[] e0=r.split(","),a0=actual.split(",");need(Arrays.equals(Arrays.copyOf(e0,9),Arrays.copyOf(a0,9)),"direct native NBT arrays differ expected="+r+" actual="+actual);System.out.printf("NATIVE_READ_CHUNK,%s,%d,%d,%s,%s,%s%n",name,cx,cz,e0[9],a0[9],c.n);count++;}
   StagedPlayerRecord p=new StagedPlayerRecord(w);p.e(info.h());String[] pos=rows.get(0).split(",");int x=Integer.parseInt(pos[3]),z=Integer.parseInt(pos[5]),y=info.d();need(info.c()==x&&info.e()==z,"native spawn metadata");
   int cx=x>>4,cz=z>>4;String centerExpected=null;for(String rr:rows)if(rr.startsWith("CHUNK,"+name+","+cx+","+cz+","))centerExpected=rr;need(centerExpected!=null,"disk-verified central chunk expected");lm center=w.c(cx,cz);need(Arrays.equals(Arrays.copyOf(centerExpected.split(","),9),Arrays.copyOf(row(name,center).split(","),9)),"native provider central disk array mismatch");need(loaded(w).size()==1,"native provider load was not isolated to central chunk");body(w,p,x,y,z);String pp=pose(name,w,p,x,y,z);need(pp.equals(rows.get(0)),"native staged player record read mismatch "+pp+" != "+rows.get(0));
   System.out.println("READBACK,"+name+","+count+","+pp);
  }rj.a();manager.c();System.out.println("PASS");
 }
 public static void main(String[] args)throws Exception{Locale.setDefault(Locale.ROOT);if(args.length!=3)throw new IllegalArgumentException("build/read path receipts");if(args[0].equals("build"))create(Paths.get(args[1]),Paths.get(args[2]));else if(args[0].equals("read"))read(Paths.get(args[1]),Paths.get(args[2]));else throw new IllegalArgumentException("mode");}
}
