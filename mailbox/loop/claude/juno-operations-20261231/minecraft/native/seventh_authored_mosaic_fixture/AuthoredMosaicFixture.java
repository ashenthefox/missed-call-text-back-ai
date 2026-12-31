import java.io.File;
import java.util.*;
/** Fictional artwork provenance transfer. Native blocks only. No person, player or injury. */
public final class AuthoredMosaicFixture {
 static final int Y=110; static final int[] X={4,5,6,12,13,14,20,21,22},Z={4,4,4,12,12,12,4,4,4};
 static final int[] META={5,11,5,5,11,5,5,11,5}; static final int BASE=1000;
 static class MemoryWorld implements wt {
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}
  public void a(ei i,List p){}public void a(ei i){}public File a(String n){return new File("authored-mosaic-memory-only",n);}
 }
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static class Fixture {
  final long seed;final fd w;final Map<String,Integer> tags=new LinkedHashMap<>();final Set<String> seen=new HashSet<>();
  boolean consent=false;int seq=0,transfers=0;
  Fixture(long seed) {
   this.seed=seed;w=new fd(new MemoryWorld(),"AUTHORED_MosaicFixture",xa.a(0),seed);
   need(w.s()==seed&&!w.B&&!w.a&&w.w() instanceof ok,"ordinary world");
   for(int cx=-1;cx<=2;cx++)for(int cz=-1;cz<=2;cz++){lm c=w.c(cx,cz);need(c.j==cx&&c.k==cz,"coords");}
   w.a((long)BASE);
   for(int i=0;i<9;i++){w.b(X[i],Y-1,Z[i],1,0);w.b(X[i],Y,Z[i],0,0);}
   for(int i:new int[]{0,1,2,5,6,7,8})w.b(X[i],Y,Z[i],35,META[i]);
   // Fictional token assignment is separate from native wool: no stock identity persistence asserted.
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
 public static void main(String[] args){
  long seed=Long.parseLong(args[0]);need(!uu.n[35],"inert stock wool");
  Fixture f=new Fixture(seed);f.observe();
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
  System.out.println("AUTHORED_MOSAIC_FIXTURE_PASS,"+seed);
 }
}
