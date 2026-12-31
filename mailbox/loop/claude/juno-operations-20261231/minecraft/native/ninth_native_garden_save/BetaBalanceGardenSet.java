import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.lang.reflect.*;
/** AUTHORED physical set; isolated stock native Beta save. No fictional replay rule installed. */
public final class BetaBalanceGardenSet {
 static final String NAME="ASHEN_AUTHORED_BALANCE_GARDEN";static final int FY=75,Y=76,SX=8,DX=40;static final int[] Z={8,40};static final long SEED=42, BASE=6000;
 static class InertCollisionRecord extends gs{InertCollisionRecord(fd w){super(w);}public void v(){}}
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static Object field(Object o,Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 static String sha(byte[] a)throws Exception{StringBuilder b=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(a))b.append(String.format(Locale.ROOT,"%02x",x&255));return b.toString();}
 static Map<String,int[]> design=new TreeMap<>();static void set(fd w,int x,int y,int z,int id,int meta){w.b(x,y,z,id,meta);need(w.a(x,y,z)==id&&w.e(x,y,z)==meta,"native write failed "+x+","+y+","+z+":"+id+":"+meta);design.put(x+","+y+","+z,new int[]{x,y,z,id,meta});}
 static boolean bed(int x,int z){for(int bx:new int[]{SX,DX})for(int bz:Z)if(Math.abs(x-bx)<=3&&Math.abs(z-bz)<=3)return true;return Math.abs(x-24)<=3&&Math.abs(z-24)<=3;}
 static boolean floor(int x,int z){return bed(x,z)||(x>=4&&x<=44&&((z>=6&&z<=10)||(z>=38&&z<=42)))||(x>=22&&x<=26&&z>=6&&z<=42);}
 static void geometry(fd w)throws Exception{
  for(int x=4;x<=44;x++)for(int z=5;z<=43;z++)if(floor(x,z)){
   for(int y=FY+1;y<=82;y++)set(w,x,y,z,0,0);for(int y=83;y<=127;y++)if(w.a(x,y,z)!=0){System.out.printf("OVERHEAD_NATIVE_CLEAR,%d,%d,%d,%d%n",x,y,z,w.a(x,y,z));set(w,x,y,z,0,0);}
   int anchor=FY-1;while(anchor>=43){int id=w.a(x,anchor,z);if(id==1||id==2||id==3||id==4)break;anchor--;}
   need(anchor>=43,"no foundation anchor");System.out.printf("FOUNDATION,%d,%d,%d,%d%n",x,z,anchor,w.a(x,anchor,z));for(int y=anchor+1;y<FY;y++)set(w,x,y,z,4,0);
   boolean lawn=bed(x,z);set(w,x,FY,z,lawn?2:5,0);
  }
  for(int z:Z){
   // Source and display sample supports mirror exact prior X/Z spacing; Y mapped from 110 to76 in this set.
   for(int x:new int[]{SX,DX})for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++)set(w,x+dx,FY,z+dz,1,0);
   set(w,SX,Y,z,3,0);set(w,DX,Y,z,35,5);set(w,DX,Y,z+1,2,0);set(w,DX+1,Y,z+1,3,0);
   // Colored fixed corner wool is a plot identity marker, not the display. Flower bed corners native ordinary grass.
   for(int x:new int[]{SX,DX})for(int dx:new int[]{-3,3})for(int dz:new int[]{-3,3}){set(w,x+dx,FY,z+dz,2,0);set(w,x+dx,Y,z+dz,z==8?37:38,0);}
   for(int x:new int[]{SX,DX})set(w,x-2,FY,z-2,35,z==8?11:0);
  }
  // Unrelated control area and local grass/dirt pair, without any display marker.
  for(int x=23;x<=26;x++)for(int z=24;z<=26;z++)set(w,x,FY,z,1,0);
  set(w,24,Y,25,2,0);set(w,25,Y,25,3,0);
  for(int dx:new int[]{-3,3})for(int dz:new int[]{-3,3}){set(w,24+dx,FY,24+dz,2,0);set(w,24+dx,Y,24+dz,37,0);}
  for(int[] q:design.values())need(w.a(q[0],q[1],q[2])==q[3]&&w.e(q[0],q[1],q[2])==q[4],"final geometry differs "+Arrays.toString(q));
 }
 static List<lm> loaded(fd w)throws Exception{List<lm> a=new ArrayList<lm>((List<lm>)field(w.w(),ok.class,"f"));Collections.sort(a,(a1,b)->{int q=Integer.compare(a1.j,b.j);return q!=0?q:Integer.compare(a1.k,b.k);});return a;}
 static String chunk(lm c)throws Exception{return String.format(Locale.ROOT,"CHUNK,%d,%d,%s,%s,%s,%s,%s,%s",c.j,c.k,sha(c.b),sha(c.e.a),sha(c.f.a),sha(c.g.a),sha(c.h),Boolean.toString(c.n));}
 static void loadArea(fd w){for(int x=-3;x<=5;x++)for(int z=-3;z<=5;z++){lm c=w.c(x,z);need(c.j==x&&c.k==z,"alias");}}
 static void body(fd w,int x,int z){InertCollisionRecord p=new InertCollisionRecord(w);p.c(x+.5,Y,z+.5,180,0);need(w.a(x,Y,z)==0&&w.a(x,Y+1,z)==0,"headroom not air");need(w.a(p,p.aW).isEmpty(),"body collision");eq s=eq.b(x+.25,FY+.95,z+.25,x+.75,Y+.001,z+.75);need(!w.a(p,s).isEmpty(),"foot unsupported");need(!w.d.contains(p)&&!w.b.contains(p),"inert object registered");System.out.printf("BODY,%d,%d,%d,%d,%s,%s%n",x,Y,z,w.a(x,FY,z),Double.toHexString(p.aW.b),Double.toHexString(p.aW.e));}
 static void paths(fd w){for(int z:new int[]{6,38})for(int x=4;x<=44;x++)body(w,x,z);for(int z=6;z<=23;z++)body(w,24,z);for(int z=27;z<=38;z++)body(w,24,z);for(int x=22;x<=24;x++){body(w,x,23);body(w,x,26);body(w,x,27);}for(int z=23;z<=27;z++)body(w,22,z);for(int z:Z)for(int x:new int[]{SX,DX})body(w,x,z-1);}
 static TreeSet<qy> queue(fd w)throws Exception{return (TreeSet<qy>)field(w,fd.class,"E");}
 static void light(fd w)throws Exception{int n=0;while(w.j())need(++n<10000,"light bound");need(((List)field(w,fd.class,"C")).isEmpty(),"light queue remains");}
 static void sample(fd w,int markedCover,int unmarkedCover,int localId)throws Exception{for(int i=0;i<2;i++){int z=Z[i],c=i==0?markedCover:unmarkedCover;need(w.a(SX,Y,z)==3&&w.a(SX,Y+1,z)==c&&w.n(SX,Y+1,z)==(c==1?0:15),"native source light "+z+" actual "+w.n(SX,Y+1,z));need(w.a(DX,Y,z)==35&&w.e(DX,Y,z)==5&&w.n(DX,Y+1,z)==15&&w.a(DX,Y,z+1)==2&&w.a(DX+1,Y,z+1)==localId,"display or local pair changed "+z+" state="+w.a(DX,Y,z)+":"+w.e(DX,Y,z)+" light="+w.n(DX,Y+1,z)+" local="+w.a(DX,Y,z+1)+":"+w.a(DX+1,Y,z+1));}}
 static void state(fd w,String phase,int controlLocal){System.out.printf("GARDEN,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d%n",phase,w.a(SX,Y+1,Z[0]),w.n(SX,Y+1,Z[0]),w.a(SX,Y+1,Z[1]),w.n(SX,Y+1,Z[1]),w.e(DX,Y,Z[0]),w.e(DX,Y,Z[1]),w.n(DX,Y+1,Z[0]),w.n(DX,Y+1,Z[1]),w.a(DX+1,Y,Z[0]+1),w.a(DX+1,Y,Z[1]+1),w.a(24,Y,25),controlLocal);}
 static void settle(fd w)throws Exception{int n=0;while(!queue(w).isEmpty()&&queue(w).first().e<=w.t()){w.a(false);need(++n<1000,"due backlog");}int i=0;while(w.j())need(++i<10000,"lighting queue bound");need(((List)field(w,fd.class,"C")).isEmpty(),"lighting queue remains");System.out.printf("SETTLED,%d,%d,%d%n",n,i,queue(w).size());}
 static void create(Path root,Path rec)throws Exception{Files.createDirectory(root);Files.createDirectory(rec);hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);fd w=new fd(st,NAME,SEED);need(w.s()==SEED&&!w.B&&!w.a&&w.w() instanceof ok,"native ordinary flags");loadArea(w);w.a(BASE);settle(w);geometry(w);settle(w);sample(w,0,0,3);need(w.a(24,Y,25)==2&&w.a(25,Y,25)==3,"control pair");state(w,"INITIAL",3);paths(w);w.a(new br(24,FY,18));need(w.d.isEmpty(),"actual player list not empty");List<String> rows=new ArrayList<>();for(int[] a:design.values())rows.add(String.format("BLOCK,%d,%d,%d,%d,%d",a[0],a[1],a[2],a[3],a[4]));Set<Integer> keys=new HashSet<>();for(lm c:loaded(w)){need(keys.add(yy.a(c.j,c.k)),"cached alias");rows.add(chunk(c));}Files.write(rec.resolve("native_rows.txt"),rows);w.a(true,null);rj.a();manager.c();need(Files.isRegularFile(root.resolve(NAME).resolve("level.dat")),"missing metadata");System.out.println("SAVED,"+design.size()+","+keys.size());}
 static class LocalRandom extends Random{int n=0;public int nextInt(int b){int[] bounds={3,5,3},v={2,3,1};need(n<3&&b==bounds[n],"native RNG contract");return v[n++];}}
 static void grass(fd w,int x,int z){LocalRandom r=new LocalRandom();uu.m[2].a(w,x,Y,z,r);need(r.n==3&&w.a(x,Y,z)==2&&w.a(x+1,Y,z)==2,"native local callback failure");}
 static void calibration(fd w)throws Exception{sample(w,0,0,3);state(w,"BASELINE",3);w.b(SX,Y+1,Z[1],1,0);light(w);sample(w,0,1,3);state(w,"UNMARKED_SHADE",3);w.b(SX,Y+1,Z[0],1,0);light(w);sample(w,1,1,3);state(w,"BOTH_SHADE",3);for(int z:Z)grass(w,DX,z+1);sample(w,1,1,2);need(w.a(25,Y,25)==3,"unrelated control spontaneously changed");state(w,"LOCAL_STOCK_CALLBACKS",3);grass(w,24,25);sample(w,1,1,2);state(w,"UNRELATED_STOCK_CALLBACK",2);w.b(SX,Y+1,Z[1],0,0);light(w);sample(w,1,0,2);state(w,"UNMARKED_OPEN",2);w.b(SX,Y+1,Z[0],0,0);light(w);sample(w,0,0,2);state(w,"MARKED_OPEN",2);for(int t=0;t<=20;t++){w.a(BASE+t);w.a(false);sample(w,0,0,2);need(w.a(25,Y,25)==2,"control regressed");System.out.println("STATIC_MARKERS,"+t+",5,5");}}
 static void read(Path root,Path rec)throws Exception{hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);ei info=st.c();need(info.b()==SEED&&info.k()==19132&&info.f()==BASE&&info.c()==24&&info.d()==FY&&info.e()==18&&info.h()==null,"native metadata");fd w=new fd(st,NAME,SEED);bf loader=st.a(w.t);List<String> rows=Files.readAllLines(rec.resolve("native_rows.txt"));Map<String,String> refs=new HashMap<>();for(String r:rows){if(!r.startsWith("CHUNK,"))continue;String[] f=r.split(",");int x=Integer.parseInt(f[1]),z=Integer.parseInt(f[2]);lm c=loader.a(w,x,z);need(c!=null&&c.j==x&&c.k==z&&r.equals(chunk(c)),"native disk chunk mismatch "+x+","+z);refs.put(x+","+z,r);System.out.println("READ_"+r);}
  for(int x=-3;x<=5;x++)for(int z=-3;z<=5;z++){lm c=w.c(x,z);need(refs.containsKey(x+","+z)&&refs.get(x+","+z).equals(chunk(c)),"loaded provider differs "+x+","+z);}
  int count=0;for(String r:rows){if(!r.startsWith("BLOCK,"))continue;String[] f=r.split(",");int x=Integer.parseInt(f[1]),y=Integer.parseInt(f[2]),z=Integer.parseInt(f[3]);need(w.a(x,y,z)==Integer.parseInt(f[4])&&w.e(x,y,z)==Integer.parseInt(f[5]),"native block fixture mismatch");count++;}System.out.println("READ_BLOCKS,"+count);paths(w);settle(w);calibration(w);need(w.d.isEmpty(),"players");rj.a();manager.c();System.out.println("PASS_STOCK_GARDEN_NO_AUTHORED_CONTROLLER");}
 public static void main(String[] a)throws Exception{Locale.setDefault(Locale.ROOT);need(a.length==3,"build/read root receipt");if(a[0].equals("build"))create(Paths.get(a[1]),Paths.get(a[2]));else if(a[0].equals("read"))read(Paths.get(a[1]),Paths.get(a[2]));else throw new IllegalArgumentException("mode");}
}
