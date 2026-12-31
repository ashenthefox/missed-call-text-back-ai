import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.lang.reflect.*;
/** AUTHORED physical set; isolated stock native Beta save. No fictional replay rule installed. */
public final class BetaVerticalStation {
 static final String NAME="ASHEN_AUTHORED_VERTICAL_QUERY_STATION";static final int FY=75,Y=76,Z=8;static final int[] X={8,24,40};static final long SEED=42, BASE=6000;
 static class InertCollisionRecord extends gs{InertCollisionRecord(fd w){super(w);}public void v(){}}
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static Object field(Object o,Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 static String sha(byte[] a)throws Exception{StringBuilder b=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(a))b.append(String.format(Locale.ROOT,"%02x",x&255));return b.toString();}
 static Map<String,int[]> design=new TreeMap<>();static void set(fd w,int x,int y,int z,int id,int meta){w.b(x,y,z,id,meta);need(w.a(x,y,z)==id&&w.e(x,y,z)==meta,"native write failed "+x+","+y+","+z+":"+id+":"+meta);design.put(x+","+y+","+z,new int[]{x,y,z,id,meta});}
 static void geometry(fd w)throws Exception{
  // Lower test chamber is sealed, with stone floor and roof and glass front to each cell.
  for(int x=3;x<=45;x++)for(int z=9;z<=14;z++){
   set(w,x,0,z,1,0);set(w,x,4,z,1,0);for(int y=1;y<=3;y++)set(w,x,y,z,(x==3||x==45||z==9||z==14)?1:0,0);
  }
  for(int x:X){
   for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
    set(w,x+dx,4,Z+dz,1,0);
    if(dx!=0||dz!=0)for(int y=0;y<=3;y++)set(w,x+dx,y,Z+dz,dz==1&&dx==0?20:1,0);
   }
   for(int y=0;y<=3;y++)set(w,x,y,Z,0,0);
  }
  set(w,8,0,Z,89,0);set(w,24,0,Z,1,0);
  // Exact original upper cells and added separate upper stone control; no upper viewing/staging area.
  for(int x:new int[]{8,24,40,56})for(int y=125;y<=127;y++)set(w,x,y,Z,0,0);
  set(w,24,127,Z,89,0);set(w,56,127,Z,1,0);
  // Completely separate supported safe surface staging area; no shaft, no unsafe stair/teleport.
  for(int x=18;x<=30;x++)for(int z=15;z<=22;z++){
   for(int y=FY+1;y<=82;y++)set(w,x,y,z,0,0);for(int y=83;y<=127;y++)if(w.a(x,y,z)!=0){System.out.printf("OVERHEAD_NATIVE_CLEAR,%d,%d,%d,%d%n",x,y,z,w.a(x,y,z));set(w,x,y,z,0,0);}
   int anchor=FY-1;while(anchor>=43){int id=w.a(x,anchor,z);if(id==1||id==2||id==3||id==4)break;anchor--;}
   need(anchor>=43,"surface foundation");System.out.printf("FOUNDATION,%d,%d,%d,%d%n",x,z,anchor,w.a(x,anchor,z));for(int y=anchor+1;y<FY;y++)set(w,x,y,z,4,0);
   set(w,x,FY,z,(x==18||x==30||z==15||z==22)?4:5,0);
  }
  // Station wall/rail on perimeter protects against the drop to surrounding terrain; open inner stage only.
  for(int x=18;x<=30;x++)for(int z=15;z<=22;z++)if(x==18||x==30||z==15||z==22){set(w,x,Y,z,4,0);set(w,x,Y+1,z,20,0);}
  for(int[] q:design.values())need(w.a(q[0],q[1],q[2])==q[3]&&w.e(q[0],q[1],q[2])==q[4],"final geometry differs "+Arrays.toString(q));
 }
 static List<lm> loaded(fd w)throws Exception{List<lm> a=new ArrayList<lm>((List<lm>)field(w.w(),ok.class,"f"));Collections.sort(a,(a1,b)->{int q=Integer.compare(a1.j,b.j);return q!=0?q:Integer.compare(a1.k,b.k);});return a;}
 static String chunk(lm c)throws Exception{return String.format(Locale.ROOT,"CHUNK,%d,%d,%s,%s,%s,%s,%s,%s",c.j,c.k,sha(c.b),sha(c.e.a),sha(c.f.a),sha(c.g.a),sha(c.h),Boolean.toString(c.n));}
 static void loadArea(fd w){for(int x=-3;x<=5;x++)for(int z=-3;z<=4;z++){lm c=w.c(x,z);need(c.j==x&&c.k==z,"alias");}}
 static void body(fd w,int x,int y,int z){InertCollisionRecord p=new InertCollisionRecord(w);p.c(x+.5,y,z+.5,180,0);need(w.a(x,y,z)==0&&w.a(x,y+1,z)==0,"headroom not air");need(w.a(p,p.aW).isEmpty(),"body collision");eq support=eq.b(x+.25,y-.05,z+.25,x+.75,y+.001,z+.75);need(!w.a(p,support).isEmpty(),"foot unsupported");need(!w.d.contains(p)&&!w.b.contains(p),"inert object registered");System.out.printf("BODY,%d,%d,%d,%d,%s,%s%n",x,y,z,w.a(x,y-1,z),Double.toHexString(p.aW.b),Double.toHexString(p.aW.e));}
 static void paths(fd w){for(int x=4;x<=44;x++)for(int z=10;z<=13;z++)body(w,x,1,z);for(int x=19;x<=29;x++)for(int z=16;z<=21;z++)body(w,x,Y,z);}
 static void barriers(fd w){InertCollisionRecord p=new InertCollisionRecord(w);for(int x:X)for(int y=0;y<=3;y++){need(w.a(x,y,9)==20,"missing glass closure");eq box=eq.b(x+.25,y+.25,9.25,x+.75,y+.75,9.75);need(!w.a(p,box).isEmpty(),"glass native collision absent");System.out.printf("BARRIER,%d,%d,9,20%n",x,y);}for(int x=3;x<=45;x++)for(int z=9;z<=14;z++)need(w.a(x,0,z)!=0&&w.a(x,4,z)!=0,"lower floor/roof missing");}
 static TreeSet<qy> queue(fd w)throws Exception{return (TreeSet<qy>)field(w,fd.class,"E");}
 static void testBase(fd w){need(w.a(8,0,Z)==89&&w.a(24,0,Z)==1&&w.a(40,0,Z)==0&&w.a(24,127,Z)==89&&w.a(56,127,Z)==1,"boundary source IDs");for(int x:X){need(w.a(eb.b,x,-1,Z)==(x==8?15:0)&&w.n(x,-1,Z)==0&&w.a(x,-1,Z)==0,"actual lower query mismatch "+x+" raw="+w.a(eb.b,x,-1,Z));}need(w.a(eb.b,24,128,Z)==15&&w.a(24,128,Z)==0&&w.a(eb.b,56,128,Z)==0,"actual upper query distinction");}
 static void settle(fd w)throws Exception{int n=0;while(!queue(w).isEmpty()&&queue(w).first().e<=w.t()){w.a(false);need(++n<1000,"due backlog");}int i=0;while(w.j())need(++i<10000,"lighting queue bound");need(((List)field(w,fd.class,"C")).isEmpty(),"lighting queue remains");System.out.printf("SETTLED,%d,%d,%d%n",n,i,queue(w).size());}
 static void create(Path root,Path rec)throws Exception{Files.createDirectory(root);Files.createDirectory(rec);hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);fd w=new fd(st,NAME,SEED);need(w.s()==SEED&&!w.B&&!w.a&&w.w() instanceof ok,"native ordinary flags");loadArea(w);w.a(BASE);settle(w);geometry(w);settle(w);testBase(w);paths(w);barriers(w);w.a(new br(24,FY,17));need(w.d.isEmpty(),"actual player list not empty");List<String> rows=new ArrayList<>();for(int[] a:design.values())rows.add(String.format("BLOCK,%d,%d,%d,%d,%d",a[0],a[1],a[2],a[3],a[4]));Set<Integer> keys=new HashSet<>();for(lm c:loaded(w)){need(keys.add(yy.a(c.j,c.k)),"cached alias");rows.add(chunk(c));}Files.write(rec.resolve("native_rows.txt"),rows);w.a(true,null);rj.a();manager.c();need(Files.isRegularFile(root.resolve(NAME).resolve("level.dat")),"missing metadata");System.out.println("SAVED,"+design.size()+","+keys.size());}
 static void row(long seed,String column,fd w,int x,int y){
  int id=w.a(x,y,Z),meta=w.e(x,y,Z),natural=w.n(x,y,Z),rawSky=w.a(eb.a,x,y,Z),rawBlock=w.a(eb.b,x,y,Z);
  boolean air=w.d(x,y,Z),materialAir=w.f(x,y,Z)==ln.a,valid=w.i(x,y,Z),sky=w.o(x,y,Z);
  if(y<0||y>=128)need(id==0&&meta==0&&air&&materialAir&&!valid&&sky==(y>=128),"native outside vertical accessor");
  if(y<0)need(natural==0,"below native combined light");
  System.out.printf(Locale.ROOT,"VOID_ROW,%d,%s,%d,%d,%d,%d,%s,%s,%s,%s,%d,%d,%d,%d%n",seed,column,x,y,id,meta,air,materialAir,valid,sky,natural,rawSky,rawBlock,w.d(x,Z));
 }
 static void ray(long seed,String tag,fd w,int x,double y0,double y1,Integer expectedY){
  vf q=w.a(bt.b(x+.5,y0,Z+.5),bt.b(x+.5,y1,Z+.5));
  if(expectedY==null){need(q==null,"expected null ray "+tag);System.out.printf(Locale.ROOT,"VOID_RAY,%d,%s,%d,%.2f,%.2f,NULL,-,-,-,-,-,-%n",seed,tag,x,y0,y1);}
  else{need(q!=null&&q.b==x&&q.c==expectedY&&q.d==Z,"expected boundary block hit "+tag);System.out.printf(Locale.ROOT,"VOID_RAY,%d,%s,%d,%.2f,%.2f,HIT,%d,%d,%d,%d,%.2f,%d%n",seed,tag,x,y0,y1,q.b,q.c,q.d,q.e,q.f.b,w.a(q.b,q.c,q.d));}
 }
 static void calibration(fd w){testBase(w);for(int x:X){for(int y:new int[]{-64,-2,-1,0,1,2,126,127,128,129,256})row(SEED,x==8?"BOTTOM_GLOW":x==24?"TOP_GLOW_BOTTOM_STONE":"OPEN_SHAFT",w,x,y);int bot=w.a(x,0,Z),top=w.a(x,127,Z);boolean below=w.b(x,-1,Z,89,0),above=w.b(x,128,Z,89,0);need(!below&&!above&&w.a(x,-1,Z)==0&&w.a(x,128,Z)==0&&w.a(x,0,Z)==bot&&w.a(x,127,Z)==top,"outside write guards");System.out.printf("VOID_WRITE_GUARD,%d,%d,%s,%s,%d,%d%n",SEED,x,below,above,bot,top);ray(SEED,"below_only",w,x,-.25,-2.75,null);ray(SEED,"above_only",w,x,128.25,131.75,null);ray(SEED,"down_cross_bottom",w,x,2.75,-2.75,bot==0?null:0);ray(SEED,"up_cross_bottom",w,x,-2.75,2.75,bot==0?null:0);ray(SEED,"down_cross_top",w,x,130.75,125.75,top==0?null:127);}for(int y:new int[]{126,127,128,129,256})row(SEED,"ADDED_TOP_STONE",w,56,y);ray(SEED,"above_only_top_stone",w,56,128.25,131.75,null);ray(SEED,"cross_top_stone",w,56,130.75,125.75,127);}
 static void read(Path root,Path rec)throws Exception{hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);ei info=st.c();need(info.b()==SEED&&info.k()==19132&&info.f()==BASE&&info.c()==24&&info.d()==FY&&info.e()==17&&info.h()==null,"native metadata");fd w=new fd(st,NAME,SEED);bf loader=st.a(w.t);List<String> rows=Files.readAllLines(rec.resolve("native_rows.txt"));Map<String,String> refs=new HashMap<>();for(String r:rows){if(!r.startsWith("CHUNK,"))continue;String[] f=r.split(",");int x=Integer.parseInt(f[1]),z=Integer.parseInt(f[2]);lm c=loader.a(w,x,z);need(c!=null&&c.j==x&&c.k==z&&r.equals(chunk(c)),"native disk chunk mismatch "+x+","+z);refs.put(x+","+z,r);System.out.println("READ_"+r);}
  for(int x=-3;x<=5;x++)for(int z=-3;z<=4;z++){lm c=w.c(x,z);need(refs.containsKey(x+","+z)&&refs.get(x+","+z).equals(chunk(c)),"loaded provider differs "+x+","+z);}
  int count=0;for(String r:rows){if(!r.startsWith("BLOCK,"))continue;String[] f=r.split(",");int x=Integer.parseInt(f[1]),y=Integer.parseInt(f[2]),z=Integer.parseInt(f[3]);need(w.a(x,y,z)==Integer.parseInt(f[4])&&w.e(x,y,z)==Integer.parseInt(f[5]),"native block fixture mismatch");count++;}System.out.println("READ_BLOCKS,"+count);paths(w);barriers(w);settle(w);calibration(w);need(w.d.isEmpty(),"players");rj.a();manager.c();System.out.println("PASS_STOCK_VERTICAL_QUERY_STATION");}
 public static void main(String[] a)throws Exception{Locale.setDefault(Locale.ROOT);need(a.length==3,"build/read root receipt");if(a[0].equals("build"))create(Paths.get(a[1]),Paths.get(a[2]));else if(a[0].equals("read"))read(Paths.get(a[1]),Paths.get(a[2]));else throw new IllegalArgumentException("mode");}
}
