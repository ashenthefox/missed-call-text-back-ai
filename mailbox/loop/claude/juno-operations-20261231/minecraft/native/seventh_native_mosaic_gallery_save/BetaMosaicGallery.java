import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.lang.reflect.*;
/** AUTHORED physical set; isolated stock native Beta save. No fictional replay rule installed. */
public final class BetaMosaicGallery {
 static final String NAME="ASHEN_AUTHORED_MOSAIC_GALLERY";static final int FY=75,Y=76;static final int[][] SLOT={{8,78,5},{9,78,5},{10,78,5},{23,78,5},{24,78,5},{25,78,5},{32,78,9},{33,78,9},{34,78,9}};static final int[] META={5,11,5,0,0,5,5,11,5};static final long SEED=42, BASE=6000;
 static class InertCollisionRecord extends gs{InertCollisionRecord(fd w){super(w);}public void v(){}}
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static Object field(Object o,Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 static String sha(byte[] a)throws Exception{StringBuilder b=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(a))b.append(String.format(Locale.ROOT,"%02x",x&255));return b.toString();}
 static Map<String,int[]> design=new TreeMap<>();static void set(fd w,int x,int y,int z,int id,int meta){w.b(x,y,z,id,meta);need(w.a(x,y,z)==id&&w.e(x,y,z)==meta,"native write failed "+x+","+y+","+z+":"+id+":"+meta);design.put(x+","+y+","+z,new int[]{x,y,z,id,meta});}
 static int color(char c){switch(c){case 'W':return 0;case 'G':return 5;case 'B':return 11;case 'C':return 9;case 'D':return 15;case 'Y':return 4;case 'L':return 8;default:throw new IllegalArgumentException("color");}}
 static final String[] PORTRAIT={"CCCCCCCCC","CCYYYYYCC","CYYWWWYYC","CYWDWDWYC","CYWWWWWYC","CYWDDDWYC","CYYWWWYYC","CCYYYYYCC","BBBG BGBBB".replace(" ","")};
 static final String[] MURAL={"BBBBWBBBB","BBWWCWWBB","BWWCC CWWB".replace(" ",""),"WWCCGCCWW","WCGGGGGCW","WWCCGCCWW","BWWCCCWWB","BBWWCWWBB","BBBBGBBBB"};
 static void geometry(fd w)throws Exception{
  for(int x=2;x<=37;x++)for(int z=3;z<=19;z++){
   for(int y=FY+1;y<=89;y++)set(w,x,y,z,0,0);
   int anchor=FY-1;while(anchor>=43){int id=w.a(x,anchor,z);if(id==1||id==2||id==3||id==4)break;anchor--;}
   need(anchor>=43,"no foundation anchor");System.out.printf("FOUNDATION,%d,%d,%d,%d%n",x,z,anchor,w.a(x,anchor,z));for(int y=anchor+1;y<FY;y++)set(w,x,y,z,4,0);
   set(w,x,FY,z,(x==2||x==37||z==3||z==19)?4:5,0);
  }
  // Calm open-front gallery; ordinary stone display backing behind both panels.
  for(int x=3;x<=30;x++)for(int y=76;y<=88;y++)set(w,x,y,4,1,0);
  for(int start:new int[]{5,20}){
   for(int x=start-1;x<=start+9;x++){set(w,x,77,5,5,0);set(w,x,87,5,5,0);}
   for(int y=78;y<=86;y++){set(w,start-1,y,5,5,0);set(w,start+9,y,5,5,0);}
   String[] art=start==5?PORTRAIT:MURAL;
   for(int row=0;row<9;row++){need(art[row].length()==9,"art row width");for(int col=0;col<9;col++)set(w,start+col,86-row,5,35,color(art[row].charAt(col)));}
  }
  // Exact source and destination fixture mapping, not tags: source 3, destination 1, comparison 3.
  for(int i=0;i<9;i++){
   int[] p=SLOT[i];if(i>=6){set(w,p[0],77,p[2],5,0);set(w,p[0],78,p[2]-1,1,0);set(w,p[0],79,p[2],5,0);}
   set(w,p[0],p[1],p[2],i==3||i==4?0:35,META[i]);System.out.printf("SLOT,%d,%d,%d,%d,%d,%d%n",i,p[0],p[1],p[2],w.a(p[0],p[1],p[2]),w.e(p[0],p[1],p[2]));
  }
  for(int x:new int[]{3,15,18,30,36}){set(w,x,FY,6,1,0);set(w,x,Y,6,50,5);}
  for(int x:new int[]{3,36})for(int z=7;z<=10;z++){set(w,x,Y,z,4,0);set(w,x,Y+1,z,5,0);}
  for(int[] q:design.values())need(w.a(q[0],q[1],q[2])==q[3]&&w.e(q[0],q[1],q[2])==q[4],"final geometry differs "+Arrays.toString(q));
 }
 static List<lm> loaded(fd w)throws Exception{List<lm> a=new ArrayList<lm>((List<lm>)field(w.w(),ok.class,"f"));Collections.sort(a,(a1,b)->{int q=Integer.compare(a1.j,b.j);return q!=0?q:Integer.compare(a1.k,b.k);});return a;}
 static String chunk(lm c)throws Exception{return String.format(Locale.ROOT,"CHUNK,%d,%d,%s,%s,%s,%s,%s,%s",c.j,c.k,sha(c.b),sha(c.e.a),sha(c.f.a),sha(c.g.a),sha(c.h),Boolean.toString(c.n));}
 static void loadArea(fd w){for(int x=-3;x<=4;x++)for(int z=-3;z<=4;z++){lm c=w.c(x,z);need(c.j==x&&c.k==z,"alias");}}
 static void body(fd w,int x,int z){InertCollisionRecord p=new InertCollisionRecord(w);p.c(x+.5,Y,z+.5,180,0);need(w.a(x,Y,z)==0&&w.a(x,Y+1,z)==0,"headroom not air");need(w.a(p,p.aW).isEmpty(),"body collision");eq s=eq.b(x+.25,FY+.95,z+.25,x+.75,Y+.001,z+.75);need(!w.a(p,s).isEmpty(),"foot unsupported");need(!w.d.contains(p)&&!w.b.contains(p),"inert object registered");System.out.printf("BODY,%d,%d,%d,%d,%s,%s%n",x,Y,z,w.a(x,FY,z),Double.toHexString(p.aW.b),Double.toHexString(p.aW.e));}
 static void paths(fd w){for(int x=5;x<=34;x++)body(w,x,11);for(int z=6;z<=17;z++)body(w,17,z);for(int x=16;x<=19;x++)body(w,x,17);for(int i=0;i<9;i++){int[] p=SLOT[i];body(w,p[0],p[2]+1);}for(int x:new int[]{8,9,10,23,24,25})for(int z=7;z<=10;z++)body(w,x,z);for(int x=32;x<=34;x++)body(w,x,10);}
 static TreeSet<qy> queue(fd w)throws Exception{return (TreeSet<qy>)field(w,fd.class,"E");}
 static void samples(fd w){int src=0,dst=0,ctl=0;for(int i=0;i<9;i++){int[] p=SLOT[i];int expect=i==3||i==4?0:35;need(w.a(p[0],p[1],p[2])==expect&&w.e(p[0],p[1],p[2])==META[i],"stock sample changed "+i);if(expect==35){if(i<3)src++;else if(i<6)dst++;else ctl++;}}need(src==3&&dst==1&&ctl==3,"baseline counts");}
 static void settle(fd w)throws Exception{int n=0;while(!queue(w).isEmpty()&&queue(w).first().e<=w.t()){w.a(false);need(++n<1000,"due backlog");}int i=0;while(w.j())need(++i<10000,"lighting queue bound");need(((List)field(w,fd.class,"C")).isEmpty(),"lighting queue remains");System.out.printf("SETTLED,%d,%d,%d%n",n,i,queue(w).size());}
 static void create(Path root,Path rec)throws Exception{Files.createDirectory(root);Files.createDirectory(rec);hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);fd w=new fd(st,NAME,SEED);need(w.s()==SEED&&!w.B&&!w.a&&w.w() instanceof ok,"native ordinary flags");loadArea(w);w.a(BASE);settle(w);geometry(w);settle(w);samples(w);paths(w);w.a(new br(17,FY,17));need(w.d.isEmpty(),"actual player list not empty");List<String> rows=new ArrayList<>();for(int[] a:design.values())rows.add(String.format("BLOCK,%d,%d,%d,%d,%d",a[0],a[1],a[2],a[3],a[4]));Set<Integer> keys=new HashSet<>();for(lm c:loaded(w)){need(keys.add(yy.a(c.j,c.k)),"cached alias");rows.add(chunk(c));}Files.write(rec.resolve("native_rows.txt"),rows);w.a(true,null);rj.a();manager.c();need(Files.isRegularFile(root.resolve(NAME).resolve("level.dat")),"missing metadata");System.out.println("SAVED,"+design.size()+","+keys.size());}
 static void calibration(fd w)throws Exception{for(int t=0;t<=20;t++){w.a(BASE+t);w.a(false);samples(w);System.out.printf("STOCK_STATIC,%d,3,1,3,35:5;35:11;35:5;0:0;0:0;35:5;35:5;35:11;35:5%n",t);}}
 static void read(Path root,Path rec)throws Exception{hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);ei info=st.c();need(info.b()==SEED&&info.k()==19132&&info.f()==BASE&&info.c()==17&&info.d()==FY&&info.e()==17&&info.h()==null,"native metadata");fd w=new fd(st,NAME,SEED);bf loader=st.a(w.t);List<String> rows=Files.readAllLines(rec.resolve("native_rows.txt"));Map<String,String> refs=new HashMap<>();for(String r:rows){if(!r.startsWith("CHUNK,"))continue;String[] f=r.split(",");int x=Integer.parseInt(f[1]),z=Integer.parseInt(f[2]);lm c=loader.a(w,x,z);need(c!=null&&c.j==x&&c.k==z&&r.equals(chunk(c)),"native disk chunk mismatch "+x+","+z);refs.put(x+","+z,r);System.out.println("READ_"+r);}
  for(int x=-3;x<=4;x++)for(int z=-3;z<=4;z++){lm c=w.c(x,z);need(refs.containsKey(x+","+z)&&refs.get(x+","+z).equals(chunk(c)),"loaded provider differs "+x+","+z);}
  int count=0;for(String r:rows){if(!r.startsWith("BLOCK,"))continue;String[] f=r.split(",");int x=Integer.parseInt(f[1]),y=Integer.parseInt(f[2]),z=Integer.parseInt(f[3]);need(w.a(x,y,z)==Integer.parseInt(f[4])&&w.e(x,y,z)==Integer.parseInt(f[5]),"native block fixture mismatch");count++;}System.out.println("READ_BLOCKS,"+count);paths(w);settle(w);samples(w);calibration(w);need(w.d.isEmpty(),"players");rj.a();manager.c();System.out.println("PASS_STOCK_MOSAIC_GALLERY_NO_AUTHORED_CONTROLLER");}
 public static void main(String[] a)throws Exception{Locale.setDefault(Locale.ROOT);need(a.length==3,"build/read root receipt");if(a[0].equals("build"))create(Paths.get(a[1]),Paths.get(a[2]));else if(a[0].equals("read"))read(Paths.get(a[1]),Paths.get(a[2]));else throw new IllegalArgumentException("mode");}
}
