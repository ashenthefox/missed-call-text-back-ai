import java.io.*;
import java.util.*;
/** Actual isolated Beta1.7.3 native wolf entities and native NBT save/load. No spawn into world, player, interaction or harm. */
public final class NativeBetaWolfProbe {
 static class MemoryWorld implements wt{
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}
  public void a(ei i,List p){}public void a(ei i){}public File a(String n){return new File("stock-wolf-memory-only",n);}
 }
 static void need(boolean b,String reason){if(!b)throw new IllegalStateException(reason);}
 static String owner(gi g){return g.A().isEmpty()?"-":g.A();}
 static void row(long seed,String scenario,String phase,gi g){
  need(!g.be&&!g.C(),"animal fixture alive and not angry");
  System.out.printf(Locale.ROOT,"BETA_WOLF_ROW,%d,%s,%s,%d,%s,%s,%s,%s%n",seed,scenario,phase,g.aD,owner(g),g.D(),g.B(),g.q_());
 }
 static gi nativeRoundTrip(long seed,String scenario,gi g,fd w,File root)throws Exception{
  row(seed,scenario,"before_save",g);nu n=new nu();need(g.c(n)&&n.i("id").equals("Wolf")&&n.i("Owner").equals(g.A())&&!n.m("Angry")&&n.m("Sitting")==g.B(),"stock serialized fields");
  File path=new File(root,scenario+".dat");try(OutputStream out=new FileOutputStream(path)){as.a(n,out);}
  nu parsed;try(InputStream in=new FileInputStream(path)){parsed=as.a(in);}
  need(parsed.i("Owner").equals(g.A())&&parsed.i("id").equals("Wolf")&&parsed.m("Sitting")==g.B(),"native NBT file");
  sn e=jc.a(parsed,w);need(e instanceof gi,"native registry restore");gi restored=(gi)e;
  need(restored!=g&&restored.aD!=g.aD&&restored.A().equals(g.A())&&restored.D()==!g.A().isEmpty()&&restored.B()==g.B(),"stock restore owner/tame policy");
  row(seed,scenario,"after_native_restore",restored);
  return restored;
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);File out=new File(args[1]);need(out.mkdir(),"new disposable output");
  fd w=new fd(new MemoryWorld(),"StockWolfProbe",xa.a(0),seed);need(w.s()==seed&&!w.B&&!w.a,"ordinary disposable memory world");
  gi a=new gi(w),b=new gi(w),c=new gi(w),d=new gi(w),e=new gi(w),f=new gi(w);
  a.a("FixtureOwnerAlpha");a.d(true);a.b(true);
  b.a("FixtureOwnerBeta");b.d(true);b.b(true);
  c.a("FixtureOwnerAlpha");c.d(true);c.b(true);
  e.a("FixtureOwnerAlpha");e.d(false);
  f.d(true);
  need(a.aD!=b.aD&&a.aD!=c.aD&&b.aD!=c.aD&&a.q_().equals(b.q_())&&a.q_().equals(c.q_())&&!a.A().equals(b.A())&&a.A().equals(c.A()),"appearance not ownership or individual identity");
  gi ra=nativeRoundTrip(seed,"same_texture_owner_alpha",a,w,out),rb=nativeRoundTrip(seed,"same_texture_owner_beta",b,w,out),rc=nativeRoundTrip(seed,"same_owner_distinct_wolf",c,w,out);
  nativeRoundTrip(seed,"wild_empty_owner",d,w,out);
  nativeRoundTrip(seed,"owner_without_tame_flag_diagnostic",e,w,out);
  nativeRoundTrip(seed,"tame_flag_without_owner_diagnostic",f,w,out);
  need(ra.aD!=rb.aD&&ra.aD!=rc.aD&&ra.q_().equals(rb.q_())&&ra.q_().equals(rc.q_())&&ra.A().equals(rc.A())&&!ra.A().equals(rb.A()),"restored native separate wolves");
  System.out.println("NATIVE_BETA_WOLF_PROBE_PASS,"+seed);
 }
}
