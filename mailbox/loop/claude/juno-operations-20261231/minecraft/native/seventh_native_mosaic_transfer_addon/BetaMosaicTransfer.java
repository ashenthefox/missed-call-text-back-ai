import java.io.*;import java.nio.file.*;import java.util.*;import java.security.*;import java.lang.reflect.*;
/** Explicit AUTHORED finite controller staging on exact stock native world copy. No automatic in-game controller or real delivery. */
public final class BetaMosaicTransfer {
 static final String NAME="ASHEN_AUTHORED_MOSAIC_GALLERY_TRANSFER",OLD="ASHEN_AUTHORED_MOSAIC_GALLERY";static final long SEED=42,BASE=6000;
 static final int[] X={8,9,10,23,24,25,32,33,34},Z={5,5,5,5,5,5,9,9,9};static final int Y=78;static final int[] META=AuthoredMosaicFixture.META;
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static Object field(Object o,Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 static String sha(byte[] a)throws Exception{StringBuilder b=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(a))b.append(String.format(Locale.ROOT,"%02x",x&255));return b.toString();}
 static String chunk(lm c)throws Exception{return String.format(Locale.ROOT,"CHUNK,%d,%d,%s,%s,%s,%s,%s,%s",c.j,c.k,sha(c.b),sha(c.e.a),sha(c.f.a),sha(c.g.a),sha(c.h),Boolean.toString(c.n));}
 static List<lm> loaded(fd w)throws Exception{List<lm> a=new ArrayList<lm>((List<lm>)field(w.w(),ok.class,"f"));Collections.sort(a,(p,q)->{int c=Integer.compare(p.j,q.j);return c==0?Integer.compare(p.k,q.k):c;});return a;}
 static String blocks(fd w){StringBuilder b=new StringBuilder();for(int i=0;i<9;i++){if(i>0)b.append(';');b.append(w.a(X[i],Y,Z[i])).append(':').append(w.e(X[i],Y,Z[i]));}return b.toString();}
 static void exact(fd w,boolean finalState){String expect=finalState?"0:0;0:0;35:5;35:5;35:11;35:5;35:5;35:11;35:5":"35:5;35:11;35:5;0:0;0:0;35:5;35:5;35:11;35:5";need(blocks(w).equals(expect),"exact native mapped sample states");}
 static class Fixture {
  final long seed;final fd w;final Map<String,Integer> tags=new LinkedHashMap<>();final Set<String> seen=new HashSet<>();
  boolean consent=false;int seq=0,transfers=0;
  Fixture(long seed,fd world) {
   this.seed=seed;w=world;need(w.s()==seed&&!w.B&&!w.a&&w.w() instanceof ok,"native world");
   need(Arrays.equals(META,new int[]{5,11,5,5,11,5,5,11,5}),"exact prior native material map");exact(w,false);
   // Authored virtual tags only in this external controller, not any native wool identity.
   tags.put("mosaic_token_001",0);tags.put("mosaic_token_002",1);tags.put("mosaic_token_003",2);
   check();row("STOCK_STAGED_ARTWORK_AND_AUTHORED_RECORD_SETUP","-","-",-1,-1,"setup",0);
  }
  int id(int i){return w.a(X[i],Y,Z[i]);}int meta(int i){return w.e(X[i],Y,Z[i]);}
  int count(int lo,int hi){int c=0;for(int i=lo;i<hi;i++)if(id(i)==35)c++;return c;}
  String blocks(){StringBuilder b=new StringBuilder();for(int i=0;i<9;i++){if(i>0)b.append(';');b.append(id(i)).append(':').append(meta(i));}return b.toString();}
  String ledger(){StringBuilder b=new StringBuilder();for(Map.Entry<String,Integer> e:tags.entrySet()){if(b.length()>0)b.append(';');b.append(e.getKey()).append(':').append(e.getValue());}return b.toString();}
  void check(){need(count(0,3)+count(3,6)==4&&count(6,9)==3,"conservation or witness");for(int i=0;i<9;i++){need(id(i)==0||id(i)==35,"unexpected block");if(id(i)==35)need(meta(i)==META[i],"actual wool metadata");}for(int i:tags.values())need(id(i)==35,"tag points to absent native block");}
  void row(String type,String event,String token,int src,int dst,String reason,int predicted){
   System.out.printf(Locale.ROOT,"MOSAIC_ROW,%d,AUTHORED_FICTION_FIXTURE,%d,%s,%s,%s,%d,%d,%s,%s,%d,%d,%d,%d,%d,%s,%s%n",seed,seq++,type,event,token,src,dst,reason,consent,predicted,transfers,count(0,3),count(3,6),count(6,9),blocks(),ledger());
  }
  void authorize(boolean value){consent=value;check();row("AUTHORED_FICTIONAL_BUILDER_AUTHORIZATION","-","-",-1,-1,value?"consent_granted":"consent_revoked",0);}
  void observe(){check();row("STOCK_VIEW_ONLY_READBACK","-","-",-1,-1,"no_transfer_event",0);}
  void apply(String event,String token,int src,int dst){
   check();String reason;
   if(!consent)reason="consent_required";
   else if(seen.contains(event))reason="duplicate_event";
   else if(src<0||src>=3||dst<3||dst>=6)reason="invalid_source_or_destination";
   else if(!tags.containsKey(token)||tags.get(token)!=src)reason="provenance_mismatch";
   else if(id(src)!=35||meta(src)!=META[src])reason="invalid_native_source";
   else if(id(dst)!=0)reason="occupied_destination";
   else if(META[src]!=META[dst])reason="material_mismatch";
   else reason="authorized_matching_transfer";
   boolean valid=reason.equals("authorized_matching_transfer");
   int oldSource=count(0,3),oldDest=count(3,6),oldWitness=count(6,9);
   row("PREDICTION_BEFORE_AUTHORED_TRANSFER",event,token,src,dst,reason,valid?1:0);
   if(valid){
    need(seen.add(event),"duplicate");int m=meta(src);
    w.b(X[src],Y,Z[src],0,0);w.b(X[dst],Y,Z[dst],35,m);
    tags.put(token,dst);transfers++;
    need(id(src)==0&&id(dst)==35&&meta(dst)==m,"native exact transfer readbacks");
    row("AUTHORED_EXPLICIT_NATIVE_BLOCK_TRANSFER",event,token,src,dst,reason,1);
   }
   check();need(count(0,3)==oldSource-(valid?1:0)&&count(3,6)==oldDest+(valid?1:0)&&count(6,9)==oldWitness,"exact delta and witness");
   row("OBSERVED_NATIVE_BLOCK_AND_RECORD_READBACK",event,token,src,dst,reason,valid?1:0);
  }
  void finish(){check();need(transfers==2&&count(0,3)==1&&count(3,6)==3&&count(6,9)==3,"final");row("FIXTURE_COMPLETE","-","-",-1,-1,"complete",0);}
 }
 static void run(fd w){need(!uu.n[35],"inert stock wool");
  Fixture f=new Fixture(SEED,w);f.observe();
  f.apply("event_denied","mosaic_token_001",0,3);
  f.authorize(true);
  f.apply("event_untagged","mosaic_token_001",6,3);
  f.apply("event_wrong_tag","mosaic_token_002",0,3);
  f.apply("event_unknown","unknown",0,3);
  f.apply("event_occupied","mosaic_token_003",2,5);
  f.apply("event_wrong_color","mosaic_token_001",0,4);
  f.apply("event1","mosaic_token_001",0,3);
  f.apply("event1","mosaic_token_002",1,4);
  f.apply("event_moved","mosaic_token_001",0,3);
  f.authorize(false);
  f.apply("event_revoked","mosaic_token_002",1,4);
  f.observe();f.authorize(true);
  f.apply("event2","mosaic_token_002",1,4);
  f.apply("event2","mosaic_token_003",2,5);
  f.authorize(false);f.observe();f.finish();
 }
 static Map<String,String> source(fd w,wt st,Path rows)throws Exception{bf loader=st.a(w.t);Map<String,String> refs=new TreeMap<>();for(String r:Files.readAllLines(rows))if(r.startsWith("CHUNK,")){String[] f=r.split(",");int x=Integer.parseInt(f[1]),z=Integer.parseInt(f[2]);lm c=loader.a(w,x,z);need(c!=null&&r.equals(chunk(c)),"native original disk mismatch");refs.put(x+","+z,r);System.out.println("SOURCE_"+r);}need(refs.size()==80,"original complete chunk count");for(int x=-3;x<=4;x++)for(int z=-3;z<=4;z++){lm c=w.c(x,z);need(refs.get(x+","+z).equals(chunk(c)),"original provider source mismatch");}return refs;}
 static void build(Path root,Path src,Path rec)throws Exception{Files.createDirectory(rec);hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);ei info=st.c();need(info!=null&&info.b()==SEED&&info.k()==19132&&info.f()==BASE&&info.j().equals(OLD)&&info.h()==null,"original native metadata");fd w=new fd(st,NAME,SEED);Map<String,String> refs=source(w,st,src);exact(w,false);BetaMosaicGallery.paths(w);w.x().a(NAME);need(w.x().j().equals(NAME),"native rename");run(w);exact(w,true);BetaMosaicGallery.paths(w);need(w.d.isEmpty()&&w.t()==BASE,"no real player or clock advance");int light=0;while(w.j())need(++light<10000,"native light bound");need(((List)field(w,fd.class,"C")).isEmpty(),"lighting queue remains");System.out.println("LIGHT_SETTLED,"+light);Set<String> persisted=new TreeSet<>(refs.keySet());for(lm l:loaded(w))persisted.add(l.j+","+l.k);w.a(true,null);rj.a();bf loader=st.a(w.t);List<String> rows=new ArrayList<>();for(String s:persisted){String[] f=s.split(",");lm l=loader.a(w,Integer.parseInt(f[0]),Integer.parseInt(f[1]));need(l!=null,"native final persisted chunk");rows.add(chunk(l));}Files.write(rec.resolve("native_rows.txt"),rows);rj.a();manager.c();System.out.printf("SAVED,%d,%d,%s%n",rows.size(),w.t(),blocks(w));}
 static void calibration(fd w){exact(w,true);for(int t=0;t<=20;t++){w.a(BASE+t);w.a(false);exact(w,true);System.out.printf("STATIC_FINAL,%d,1,3,3,%s%n",t,blocks(w));}}
 static void read(Path root,Path rec)throws Exception{hi manager=new hi(root.toFile());wt st=manager.a(NAME,false);ei info=st.c();need(info.b()==SEED&&info.k()==19132&&info.f()==BASE&&info.j().equals(NAME)&&info.c()==17&&info.d()==75&&info.e()==17&&info.h()==null,"native final metadata");fd w=new fd(st,NAME,SEED);bf loader=st.a(w.t);Map<String,String> refs=new HashMap<>();for(String r:Files.readAllLines(rec.resolve("native_rows.txt"))){String[] f=r.split(",");int x=Integer.parseInt(f[1]),z=Integer.parseInt(f[2]);lm c=loader.a(w,x,z);need(c!=null&&r.equals(chunk(c)),"native disk read mismatch");refs.put(x+","+z,r);System.out.println("READ_"+r);}for(int x=-3;x<=4;x++)for(int z=-3;z<=4;z++){lm c=w.c(x,z);need(refs.get(x+","+z).equals(chunk(c)),"native provider mismatch");}exact(w,true);BetaMosaicGallery.paths(w);calibration(w);need(w.d.isEmpty(),"no actual players");rj.a();manager.c();System.out.println("PASS_AUTHORED_MOSAIC_FINAL_STATIC_STOCK_SAVE");}
 public static void main(String[] args)throws Exception{Locale.setDefault(Locale.ROOT);if(args[0].equals("build"))build(Paths.get(args[1]),Paths.get(args[2]),Paths.get(args[3]));else if(args[0].equals("read"))read(Paths.get(args[1]),Paths.get(args[2]));else throw new IllegalArgumentException("mode");}
}
