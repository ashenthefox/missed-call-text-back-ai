import java.nio.file.*;
import java.util.*;
import java.lang.reflect.*;
/** Fresh independent raw generator + single provider + render-halo load; exact cache origin validation. */
public class BetaNativeRenderCacheIndependentProbe {
 static int diff(byte[] a,byte[] b){int n=0;for(int i=0;i<a.length;i++)if(a[i]!=b[i])n++;return n;}
 static void need(boolean b,String s){if(!b)throw new IllegalStateException(s);}
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);Path prior=Paths.get(args[1]),out=Paths.get(args[2]);Files.createDirectories(out);
  int[][] points={{0,0},{12550784,0},{31999984,0},{32000000,0},{32000016,0},{-32000016,0},{-32000000,0},{0,31999984},{0,32000000},{0,32000016},{0,-32000016},{0,-32000000}};
  Field grid=ew.class.getDeclaredField("c");grid.setAccessible(true);
  for(int[] p:points){
   int x=p[0],z=p[1],cx=x>>4,cz=z>>4;
   fd fresh=BetaNativeRenderCacheProbe.world(seed);lm single=fresh.c(cx,cz);need(single.j==cx&&single.k==cz,"fresh provider origin mismatch");
   byte[] provider=single.b.clone();fd w2=BetaNativeRenderCacheProbe.world(seed);lm g=w2.t.b().b(cx,cz);need(g.j==cx&&g.k==cz,"fresh direct origin mismatch");byte[] gen=g.b.clone();
   fd w3=BetaNativeRenderCacheProbe.world(seed);ew e=new ew(w3,x-1,-1,z-1,x+17,17,z+17);
   lm[][] cells=(lm[][])grid.get(e);need(cells.length==3,"three x neighbors");
   Set<Integer> keys=new HashSet<>();int checked=0;
   for(int i=0;i<3;i++){need(cells[i].length==3,"three z neighbors");for(int j=0;j<3;j++){lm c=cells[i][j];need(c.j==cx-1+i&&c.k==cz-1+j,"render grid requested-vs-actual origin mismatch");need(keys.add(yy.a(c.j,c.k)),"render halo native key alias");checked++;}}
   byte[] actual=w3.c(cx,cz).b.clone();String base=seed+"_"+x+"_"+z;byte[] earlier=Files.readAllBytes(prior.resolve(base+".render_input.bin"));need(Arrays.equals(earlier,actual),"independent fresh halo differs from baseline");
   Files.write(out.resolve(base+".fresh_single_provider.bin"),provider);Files.write(out.resolve(base+".fresh_direct_generator.bin"),gen);Files.write(out.resolve(base+".fresh_halo.bin"),actual);
   System.out.printf("FRESH_ROW,%d,%d,%d,%d,%d,%d,%d,%s,%s,%s%n",seed,x,z,checked,diff(provider,gen),diff(actual,provider),diff(actual,earlier),BetaNativeRenderCacheProbe.sha(provider),BetaNativeRenderCacheProbe.sha(gen),BetaNativeRenderCacheProbe.sha(actual));
  }
  int[][] axis={{1,3,32769,32771},{1,-3,32769,-32771},{-1,-3,-32769,-32771},{-1,3,-32769,32771},{1,3,3,1},{1,3,32769,-32765},{0,0,32768,32768}};
  for(int[] p:axis)BetaNativeRenderCacheProbe.alias(out,seed,p[0],p[1],p[2],p[3]);
 }
}
