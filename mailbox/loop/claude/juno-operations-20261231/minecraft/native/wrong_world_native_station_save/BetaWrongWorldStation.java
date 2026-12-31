import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.lang.reflect.*;
/** AUTHORED physical set; isolated stock native Beta save. No fictional replay rule installed. */
public final class BetaWrongWorldStation {
 static final String NAME="ASHEN_AUTHORED_WRONG_WORLD_STATION";static final int FY=75,Y=76,L=8,R=20,Z=8;static final long SEED=42, BASE=6000;
 static class InertCollisionRecord extends gs{InertCollisionRecord(fd w){super(w);}public void v(){}}
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static Object field(Object o,Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 static String sha(byte[] a)throws Exception{StringBuilder b=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(a))b.append(String.format(Locale.ROOT,"%02x",x&255));return b.toString();}
 static Map<String,int[]> design=new TreeMap<>();static void set(fd w,int x,int y,int z,int id,int meta){w.b(x,y,z,id,meta);need(w.a(x,y,z)==id&&w.e(x,y,z)==meta,"native write failed "+x+","+y+","+z+":"+id+":"+meta);design.put(x+","+y+","+z,new int[]{x,y,z,id,meta});}
 static void geometry(fd w)throws Exception{
  for(int x=2;x<=26;x++)for(int z=3;z<=19;z++){
   for(int y=FY+1;y<=82;y++)set(w,x,y,z,0,0);
   int anchor=FY-1;while(anchor>=43){int id=w.a(x,anchor,z);if(id==1||id==2||id==3||id==4)break;anchor--;}
   need(anchor>=43,"no foundation anchor");System.out.printf("FOUNDATION,%d,%d,%d,%d%n",x,z,anchor,w.a(x,anchor,z));for(int y=anchor+1;y<FY;y++)set(w,x,y,z,4,0);
   set(w,x,FY,z,(x==2||x==26||z==3||z==19)?4:5,0);
  }
  // Low decorative rear wall and open side corners; front arch is physical entrance, not a working door.
  for(int x=2;x<=26;x++){set(w,x,Y,3,4,0);set(w,x,Y+1,3,5,0);}
  for(int x:new int[]{2,26})for(int z=4;z<=7;z++){set(w,x,Y,z,4,0);set(w,x,Y+1,z,5,0);}
  for(int x=3;x<=25;x++)if(x<13||x>15){set(w,x,Y,17,5,0);set(w,x,Y+1,17,5,0);}
  for(int x=11;x<=17;x++){set(w,x,Y+3,17,5,0);set(w,x,Y+4,17,4,0);}for(int x:new int[]{12,16})for(int y=Y;y<=Y+2;y++)set(w,x,y,17,4,0);
  // Two disconnected, geometrically matched stock circuits. Colored floor marker is not wiring.
  for(int x:new int[]{L,R}){for(int z=7;z<=10;z++)set(w,x,FY,z,1,0);set(w,x-1,FY,7,35,x==L?11:0);set(w,x+1,FY,7,35,x==L?11:0);set(w,x,Y,Z+1,69,5);set(w,x,Y,Z,93,12);}
  for(int[] a:design.values())need(w.a(a[0],a[1],a[2])==a[3]&&w.e(a[0],a[1],a[2])==a[4],"final geometry differs");
 }
 static List<lm> loaded(fd w)throws Exception{List<lm> a=new ArrayList<lm>((List<lm>)field(w.w(),ok.class,"f"));Collections.sort(a,(a1,b)->{int q=Integer.compare(a1.j,b.j);return q!=0?q:Integer.compare(a1.k,b.k);});return a;}
 static String chunk(lm c)throws Exception{return String.format(Locale.ROOT,"CHUNK,%d,%d,%s,%s,%s,%s,%s,%s",c.j,c.k,sha(c.b),sha(c.e.a),sha(c.f.a),sha(c.g.a),sha(c.h),Boolean.toString(c.n));}
 static void loadArea(fd w){for(int x=-3;x<=4;x++)for(int z=-3;z<=4;z++){lm c=w.c(x,z);need(c.j==x&&c.k==z,"alias");}}
 static void body(fd w,int x,int z){InertCollisionRecord p=new InertCollisionRecord(w);p.c(x+.5,Y,z+.5,180,0);need(w.a(x,Y,z)==0&&w.a(x,Y+1,z)==0,"headroom not air");need(w.a(p,p.aW).isEmpty(),"body collision");eq s=eq.b(x+.25,FY+.95,z+.25,x+.75,Y+.001,z+.75);need(!w.a(p,s).isEmpty(),"foot unsupported");need(!w.d.contains(p)&&!w.b.contains(p),"inert object registered");System.out.printf("BODY,%d,%d,%d,%d,%s,%s%n",x,Y,z,w.a(x,FY,z),Double.toHexString(p.aW.b),Double.toHexString(p.aW.e));}
 static void paths(fd w){for(int z=11;z<=19;z++)body(w,14,z);for(int x=8;x<=20;x++)body(w,x,11);for(int x:new int[]{L,R})body(w,x,7);}
 static TreeSet<qy> queue(fd w)throws Exception{return (TreeSet<qy>)field(w,fd.class,"E");}
 static String pending(fd w,int x)throws Exception{List<String> a=new ArrayList<>();for(qy q:queue(w))if(q.a==x&&q.b==Y&&q.c==Z)a.add(q.d+":"+(q.e-BASE));return a.isEmpty()?"-":String.join(";",a);}
 static boolean output(fd w,int x){int id=w.a(x,Y,Z);return (id==93||id==94)&&uu.m[id].c((xp)w,x,Y,Z,3);}
 static boolean input(fd w,int x){return w.k(x,Y,Z+1,3);}
 static void checkQuiet(fd w)throws Exception{for(int x:new int[]{L,R})need(w.a(x,Y,Z)==93&&w.e(x,Y,Z)==12&&w.a(x,Y,Z+1)==69&&w.e(x,Y,Z+1)==5&&!input(w,x)&&!output(w,x)&&pending(w,x).equals("-"),"initial circuit not quiet");}
 static void settle(fd w)throws Exception{int n=0;while(!queue(w).isEmpty()&&queue(w).first().e<=w.t()){w.a(false);need(++n<1000,"due backlog");}int i=0;while(w.j())need(++i<10000,"lighting queue bound");need(((List)field(w,fd.class,"C")).isEmpty(),"lighting queue remains");System.out.printf("SETTLED,%d,%d,%d%n",n,i,queue(w).size());}
 static void create(Path root,Path rec)throws Exception{Files.createDirectory(root);Files.createDirectory(rec);hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);fd w=new fd(st,NAME,SEED);need(w.s()==SEED&&!w.B&&!w.a&&w.w() instanceof ok,"native ordinary flags");loadArea(w);w.a(BASE);settle(w);geometry(w);settle(w);checkQuiet(w);paths(w);w.a(new br(14,FY,15));need(w.d.isEmpty(),"actual player list not empty");List<String> rows=new ArrayList<>();for(int[] a:design.values())rows.add(String.format("BLOCK,%d,%d,%d,%d,%d",a[0],a[1],a[2],a[3],a[4]));Set<Integer> keys=new HashSet<>();for(lm c:loaded(w)){need(keys.add(yy.a(c.j,c.k)),"cached alias");rows.add(chunk(c));}Files.write(rec.resolve("native_rows.txt"),rows);w.a(true,null);rj.a();manager.c();need(Files.isRegularFile(root.resolve(NAME).resolve("level.dat")),"missing metadata");System.out.println("SAVED,"+design.size()+","+keys.size());}
 static void pulse(fd w,int x,int other,int start)throws Exception{w.a(BASE+start);checkQuiet(w);need(uu.m[69].a(w,x,Y,Z+1,(gs)null),"stock lever callback");need(input(w,x)&&pending(w,x).equals("93:"+(start+8)),"stock scheduled transition");for(int t=start;t<=start+17;t++){w.a(BASE+t);if(t==start+1)need(uu.m[69].a(w,x,Y,Z+1,(gs)null),"stock lever off");w.a(false);boolean exp=t>=start+8&&t<start+16;need(output(w,x)==exp&&w.a(x,Y,Z)==(exp?94:93)&&!output(w,other)&&!input(w,other)&&pending(w,other).equals("-"),"unexpected circuit at "+t);need(input(w,x)==(t==start),"lever timing");System.out.printf("PULSE,%d,%d,%d,%d,%s,%s,%s,%s,%s%n",x,t,w.a(x,Y,Z),w.a(other,Y,Z),input(w,x),output(w,x),output(w,other),pending(w,x),pending(w,other));}checkQuiet(w);}
 static void read(Path root,Path rec)throws Exception{hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);ei info=st.c();need(info.b()==SEED&&info.k()==19132&&info.f()==BASE&&info.c()==14&&info.d()==FY&&info.e()==15&&info.h()==null,"native metadata");fd w=new fd(st,NAME,SEED);bf loader=st.a(w.t);List<String> rows=Files.readAllLines(rec.resolve("native_rows.txt"));Map<String,String> refs=new HashMap<>();for(String r:rows){if(!r.startsWith("CHUNK,"))continue;String[] f=r.split(",");int x=Integer.parseInt(f[1]),z=Integer.parseInt(f[2]);lm c=loader.a(w,x,z);need(c!=null&&c.j==x&&c.k==z&&r.equals(chunk(c)),"native disk chunk mismatch "+x+","+z);refs.put(x+","+z,r);System.out.println("READ_"+r);}
  for(int x=-3;x<=4;x++)for(int z=-3;z<=4;z++){lm c=w.c(x,z);need(refs.containsKey(x+","+z)&&refs.get(x+","+z).equals(chunk(c)),"loaded provider differs "+x+","+z);}
  int count=0;for(String r:rows){if(!r.startsWith("BLOCK,"))continue;String[] f=r.split(",");int x=Integer.parseInt(f[1]),y=Integer.parseInt(f[2]),z=Integer.parseInt(f[3]);need(w.a(x,y,z)==Integer.parseInt(f[4])&&w.e(x,y,z)==Integer.parseInt(f[5]),"native block fixture mismatch");count++;}System.out.println("READ_BLOCKS,"+count);paths(w);settle(w);checkQuiet(w);for(int t=0;t<=17;t++){w.a(BASE+t);w.a(false);checkQuiet(w);System.out.println("NEVER_INPUT,"+t);}
  pulse(w,L,R,20);pulse(w,R,L,40);need(w.d.isEmpty(),"players");rj.a();manager.c();System.out.println("PASS_STOCK_STATION_NO_FICTION_REPLAY");}
 public static void main(String[] a)throws Exception{Locale.setDefault(Locale.ROOT);need(a.length==3,"build/read root receipt");if(a[0].equals("build"))create(Paths.get(a[1]),Paths.get(a[2]));else if(a[0].equals("read"))read(Paths.get(a[1]),Paths.get(a[2]));else throw new IllegalArgumentException("mode");}
}
