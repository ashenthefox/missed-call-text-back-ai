import java.io.File;
import java.nio.file.*;
import java.security.*;
import java.util.*;
/** Native Beta1.7.3 renderer's block-input cache, not renderer GL calls, client or player. */
public class BetaNativeRenderCacheProbe {
 static class MemoryStorage implements wt {
  public ei c(){return null;} public void b(){} public bf a(xa d){return null;}
  public void a(ei i,List p){} public void a(ei i){} public File a(String n){return new File("memory-only",n);}
 }
 static fd world(long seed){return new fd(new MemoryStorage(),"BetaRenderEvidence",xa.a(0),seed);}
 static String sha(byte[] b)throws Exception{
  StringBuilder out=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(b))out.append(String.format("%02x",x&255));return out.toString();
 }
 static void need(boolean b,String s){if(!b)throw new IllegalStateException(s);}
 static void sample(Path out,long seed,int x,int z)throws Exception{
  fd w=world(seed);need(w.s()==seed&&w.w().getClass().getName().equals("ok"),"world/cache type");int cx=x>>4,cz=z>>4;need(x%16==0&&z%16==0,"aligned");
  byte[] render=new byte[32768],access=new byte[32768],actual=new byte[32768];int renderNonair=0,accessNonair=0,diff=0,renderSolid=0,worldSolid=0;
  // Exact renderer dk.a storage-cache constructor arguments for each vertical 16^3 cell with 1-block halo.
  for(int oy=0;oy<128;oy+=16){ew cache=new ew(w,x-1,oy-1,z-1,x+17,oy+17,z+17);
   need(cache.a(x,-1,z)==0&&cache.a(x,128,z)==0,"vertical cache boundary");
   for(int lx=0;lx<16;lx++)for(int lz=0;lz<16;lz++)for(int y=oy;y<oy+16;y++){
    int i=(lx*16+lz)*128+y;int b=cache.a(x+lx,y,z+lz);render[i]=(byte)b; }
  }
  lm c=w.c(cx,cz);need(c.j==cx&&c.k==cz,"unexpected local native provider alias");
  for(int lx=0;lx<16;lx++)for(int lz=0;lz<16;lz++)for(int y=0;y<128;y++){
   int i=(lx*16+lz)*128+y;int a=w.a(x+lx,y,z+lz),b=c.a(lx,y,lz),r=render[i]&255;actual[i]=(byte)b;access[i]=(byte)a;
   if(a!=0)accessNonair++;if(r!=0)renderNonair++;if(a!=r)diff++;
   if(a!=0&&a!=8&&a!=9&&a!=10&&a!=11)worldSolid++;
   if(r!=0&&r!=8&&r!=9&&r!=10&&r!=11)renderSolid++;
  }
  need(Arrays.equals(render,actual),"world provider changed under repeated cache reads");
  String base=seed+"_"+x+"_"+z;Files.write(out.resolve(base+".render_input.bin"),render);Files.write(out.resolve(base+".world_accessor.bin"),access);Files.write(out.resolve(base+".provider.bin"),actual);
  System.out.printf("CACHE_ROW,%d,%d,%d,%d,%d,%d,%d,%d,%s,%s,%s%n",seed,x,z,renderNonair,accessNonair,renderSolid,worldSolid,diff,sha(render),sha(access),sha(actual));
 }
 static void alias(Path out,long seed,int x0,int z0,int x1,int z1)throws Exception{
  fd w=world(seed);cl p=w.w();int k0=yy.a(x0,z0),k1=yy.a(x1,z1);lm first=w.c(x0,z0);byte[] original=first.b.clone();
  boolean already=p.a(x1,z1);lm second=w.c(x1,z1);
  fd independent=world(seed);lm control=independent.c(x1,z1);
  need(first.j==x0&&first.k==z0&&control.j==x1&&control.k==z1,"probe isolated coords");
  String name=seed+"_"+x0+"_"+z0+"_"+x1+"_"+z1;
  Files.write(out.resolve(name+".first.bin"),original);Files.write(out.resolve(name+".second.bin"),second.b);Files.write(out.resolve(name+".control.bin"),control.b);
  System.out.printf("ALIAS_ROW,%d,%d,%d,%d,%d,%d,%d,%s,%s,%d,%d,%s,%s,%s%n",seed,x0,z0,x1,z1,k0,k1,already,first==second,second.j,second.k,sha(original),sha(second.b),sha(control.b));
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);Path out=Paths.get(args[0]);Files.createDirectories(out);
  long seed=Long.parseLong(args[1]);int[][] points={{0,0},{12550784,0},{31999984,0},{32000000,0},{32000016,0},{-32000016,0},{-32000000,0},{0,31999984},{0,32000000},{0,32000016},{0,-32000016},{0,-32000000}};
  for(int[] p:points)sample(out,seed,p[0],p[1]);
  int[][] pairs={{1,3,32769,3},{32769,3,1,3},{-1,3,-32769,3},{-32769,3,-1,3},{3,1,3,32769},{3,-1,3,-32769},{1,3,32768,3},{1,3,-32767,3},{784424,0,817192,0}};
  for(int[] p:pairs)alias(out,seed,p[0],p[1],p[2],p[3]);
 }
}
