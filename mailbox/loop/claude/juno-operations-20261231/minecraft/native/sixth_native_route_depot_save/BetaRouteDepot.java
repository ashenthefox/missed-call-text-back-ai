import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.lang.reflect.*;
/** AUTHORED physical set; isolated stock native Beta save. No fictional replay rule installed. */
public final class BetaRouteDepot {
 static final String NAME="ASHEN_AUTHORED_ROUTE_DEPOT";static final int FY=75,Y=76;static final String[] NODE={"ENTRY","WEST","EAST","DEPOT"};static final int[] NX={18,6,30,18},NZ={24,14,14,4},COL={11,4,14,0};static final long SEED=42, BASE=6000;
 static class InertCollisionRecord extends gs{InertCollisionRecord(fd w){super(w);}public void v(){}}
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static Object field(Object o,Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 static String sha(byte[] a)throws Exception{StringBuilder b=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(a))b.append(String.format(Locale.ROOT,"%02x",x&255));return b.toString();}
 static Map<String,int[]> design=new TreeMap<>();static void set(fd w,int x,int y,int z,int id,int meta){w.b(x,y,z,id,meta);need(w.a(x,y,z)==id&&w.e(x,y,z)==meta,"native write failed "+x+","+y+","+z+":"+id+":"+meta);design.put(x+","+y+","+z,new int[]{x,y,z,id,meta});}
 static boolean floor(int x,int z){return (x>=15&&x<=21&&z>=1&&z<=29)||(x>=1&&x<=35&&z>=11&&z<=17)||(x>=3&&x<=9&&z>=10&&z<=18)||(x>=27&&x<=33&&z>=10&&z<=18);}
 static void geometry(fd w)throws Exception{
  for(int x=1;x<=35;x++)for(int z=1;z<=29;z++)if(floor(x,z)){
   for(int y=FY+1;y<=82;y++)set(w,x,y,z,0,0);
   int anchor=FY-1;while(anchor>=43){int id=w.a(x,anchor,z);if(id==1||id==2||id==3||id==4)break;anchor--;}
   need(anchor>=43,"no foundation anchor");System.out.printf("FOUNDATION,%d,%d,%d,%d%n",x,z,anchor,w.a(x,anchor,z));for(int y=anchor+1;y<FY;y++)set(w,x,y,z,4,0);
   set(w,x,FY,z, (x>=17&&x<=19)||(z>=13&&z<=15)?5:4,0);
  }
  // Fixed two-wall landmark shelters at each branch; distinct wool color bands separate from logical marker.
  for(int n=0;n<4;n++){
   int x=NX[n],z=NZ[n];for(int d=-1;d<=1;d++)set(w,x+d,FY,z,1,0);
   set(w,x,Y,z,35,n==0?5:7);for(int d:new int[]{-1,1})set(w,x+d,Y,z,69,5);
   // Background landmark to north of each station. Marker state and fixed panel are distinct.
   for(int dx=-2;dx<=2;dx++){set(w,x+dx,Y,z-2,4,0);set(w,x+dx,Y+1,z-2,35,COL[n]);set(w,x+dx,Y+2,z-2,5,0);}
   // Native standing torches on stone support. No redstone wire or power links.
   for(int dx:new int[]{-3,3}){set(w,x+dx,FY,z,1,0);set(w,x+dx,Y,z,50,5);}
  }
  // Depot alcover: two stock chest blocks at opposite sides of a clear approach.
  for(int d:new int[]{-2,2}){int x=NX[3]+d,z=NZ[3]+1;w.b(x,Y,z,54,0);int meta=w.e(x,Y,z);need(w.a(x,Y,z)==54&&w.b(x,Y,z)!=null,"native chest state/tile entity");design.put(x+","+Y+","+z,new int[]{x,Y,z,54,meta});System.out.printf("CHEST,%d,%d,%d,%d,%s%n",x,Y,z,meta,w.b(x,Y,z).getClass().getName());}
  for(int[] a:design.values())need(w.a(a[0],a[1],a[2])==a[3]&&w.e(a[0],a[1],a[2])==a[4],"final geometry differs "+Arrays.toString(a));
 }
 static List<lm> loaded(fd w)throws Exception{List<lm> a=new ArrayList<lm>((List<lm>)field(w.w(),ok.class,"f"));Collections.sort(a,(a1,b)->{int q=Integer.compare(a1.j,b.j);return q!=0?q:Integer.compare(a1.k,b.k);});return a;}
 static String chunk(lm c)throws Exception{return String.format(Locale.ROOT,"CHUNK,%d,%d,%s,%s,%s,%s,%s,%s",c.j,c.k,sha(c.b),sha(c.e.a),sha(c.f.a),sha(c.g.a),sha(c.h),Boolean.toString(c.n));}
 static void loadArea(fd w){for(int x=-3;x<=4;x++)for(int z=-3;z<=4;z++){lm c=w.c(x,z);need(c.j==x&&c.k==z,"alias");}}
 static void body(fd w,int x,int z){InertCollisionRecord p=new InertCollisionRecord(w);p.c(x+.5,Y,z+.5,180,0);need(w.a(x,Y,z)==0&&w.a(x,Y+1,z)==0,"headroom not air");need(w.a(p,p.aW).isEmpty(),"body collision");eq s=eq.b(x+.25,FY+.95,z+.25,x+.75,Y+.001,z+.75);need(!w.a(p,s).isEmpty(),"foot unsupported");need(!w.d.contains(p)&&!w.b.contains(p),"inert object registered");System.out.printf("BODY,%d,%d,%d,%d,%s,%s%n",x,Y,z,w.a(x,FY,z),Double.toHexString(p.aW.b),Double.toHexString(p.aW.e));}
 static void paths(fd w){for(int z=5;z<=21;z++)body(w,18,z);for(int x=8;x<=28;x++)body(w,x,15);for(int x=15;x<=18;x++)body(w,x,21);for(int z=21;z<=23;z++)body(w,15,z);for(int z=23;z<=25;z++)body(w,16,z);for(int x=15;x<=21;x++)body(w,x,25);for(int n=0;n<4;n++)for(int d=-1;d<=1;d++){if(n==3&&d==0){}body(w,NX[n]+d,NZ[n]+1);}}
 static TreeSet<qy> queue(fd w)throws Exception{return (TreeSet<qy>)field(w,fd.class,"E");}
 static void markers(fd w){for(int n=0;n<4;n++){need(w.a(NX[n],Y,NZ[n])==35&&w.e(NX[n],Y,NZ[n])==(n==0?5:7),"static marker changed "+NODE[n]);for(int d:new int[]{-1,1})need(w.a(NX[n]+d,Y,NZ[n])==69,"native lever gone");}}
 static void quiet(fd w){markers(w);for(int n=0;n<4;n++)for(int d:new int[]{-1,1})need(w.e(NX[n]+d,Y,NZ[n])==5,"control not neutral");}
 static void settle(fd w)throws Exception{int n=0;while(!queue(w).isEmpty()&&queue(w).first().e<=w.t()){w.a(false);need(++n<1000,"due backlog");}int i=0;while(w.j())need(++i<10000,"lighting queue bound");need(((List)field(w,fd.class,"C")).isEmpty(),"lighting queue remains");System.out.printf("SETTLED,%d,%d,%d%n",n,i,queue(w).size());}
 static void create(Path root,Path rec)throws Exception{Files.createDirectory(root);Files.createDirectory(rec);hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);fd w=new fd(st,NAME,SEED);need(w.s()==SEED&&!w.B&&!w.a&&w.w() instanceof ok,"native ordinary flags");loadArea(w);w.a(BASE);settle(w);geometry(w);settle(w);quiet(w);paths(w);w.a(new br(18,FY,25));need(w.d.isEmpty(),"actual player list not empty");List<String> rows=new ArrayList<>();for(int[] a:design.values())rows.add(String.format("BLOCK,%d,%d,%d,%d,%d",a[0],a[1],a[2],a[3],a[4]));Set<Integer> keys=new HashSet<>();for(lm c:loaded(w)){need(keys.add(yy.a(c.j,c.k)),"cached alias");rows.add(chunk(c));}Files.write(rec.resolve("native_rows.txt"),rows);w.a(true,null);rj.a();manager.c();need(Files.isRegularFile(root.resolve(NAME).resolve("level.dat")),"missing metadata");System.out.println("SAVED,"+design.size()+","+keys.size());}
 static void calibration(fd w)throws Exception{for(int t=0;t<=20;t++){w.a(BASE+t);w.a(false);quiet(w);System.out.println("WAIT_STATIC,"+t);}int tick=20;for(int n=0;n<4;n++)for(int d:new int[]{-1,1}){int x=NX[n]+d,z=NZ[n];for(int state=1;state>=0;state--){w.a(BASE+(++tick));need(uu.m[69].a(w,x,Y,z,(gs)null),"stock lever callback");w.a(false);markers(w);for(int k=0;k<4;k++)for(int dd:new int[]{-1,1})need(w.e(NX[k]+dd,Y,NZ[k])==((k==n&&dd==d&&state==1)?13:5),"other input changed");System.out.printf("LEVER,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d%n",NODE[n],d<0?"LEFT":"RIGHT",tick,state,w.a(x,Y,z),w.e(x,Y,z),w.e(NX[0],Y,NZ[0]),w.e(NX[1],Y,NZ[1]),w.e(NX[2],Y,NZ[2]),w.e(NX[3],Y,NZ[3]));}}quiet(w);}
 static void read(Path root,Path rec)throws Exception{hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);ei info=st.c();need(info.b()==SEED&&info.k()==19132&&info.f()==BASE&&info.c()==18&&info.d()==FY&&info.e()==25&&info.h()==null,"native metadata");fd w=new fd(st,NAME,SEED);bf loader=st.a(w.t);List<String> rows=Files.readAllLines(rec.resolve("native_rows.txt"));Map<String,String> refs=new HashMap<>();for(String r:rows){if(!r.startsWith("CHUNK,"))continue;String[] f=r.split(",");int x=Integer.parseInt(f[1]),z=Integer.parseInt(f[2]);lm c=loader.a(w,x,z);need(c!=null&&c.j==x&&c.k==z&&r.equals(chunk(c)),"native disk chunk mismatch "+x+","+z);refs.put(x+","+z,r);System.out.println("READ_"+r);}
  for(int x=-3;x<=4;x++)for(int z=-3;z<=4;z++){lm c=w.c(x,z);need(refs.containsKey(x+","+z)&&refs.get(x+","+z).equals(chunk(c)),"loaded provider differs "+x+","+z);}
  int count=0;for(String r:rows){if(!r.startsWith("BLOCK,"))continue;String[] f=r.split(",");int x=Integer.parseInt(f[1]),y=Integer.parseInt(f[2]),z=Integer.parseInt(f[3]);need(w.a(x,y,z)==Integer.parseInt(f[4])&&w.e(x,y,z)==Integer.parseInt(f[5]),"native block fixture mismatch");count++;}System.out.println("READ_BLOCKS,"+count);paths(w);settle(w);quiet(w);calibration(w);need(w.d.isEmpty(),"players");rj.a();manager.c();System.out.println("PASS_STOCK_ROUTE_DEPOT_NO_AUTHORED_CONTROLLER");}
 public static void main(String[] a)throws Exception{Locale.setDefault(Locale.ROOT);need(a.length==3,"build/read root receipt");if(a[0].equals("build"))create(Paths.get(a[1]),Paths.get(a[2]));else if(a[0].equals("read"))read(Paths.get(a[1]),Paths.get(a[2]));else throw new IllegalArgumentException("mode");}
}
