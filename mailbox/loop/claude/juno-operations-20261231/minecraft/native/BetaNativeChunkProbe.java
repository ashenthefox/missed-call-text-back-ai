import java.io.File;
import java.util.*;
import java.nio.file.*;
import java.security.*;
/** Runs exact Beta 1.7.3 generator class via in-memory ordinary world initialization, no client login or game launch. */
public class BetaNativeChunkProbe {
 static class MemoryStorage implements wt {
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}public void a(ei info,List players){}public void a(ei info){}public File a(String name){return new File("memory-probe",name);}
 }
 public static void main(String[] args) throws Exception{
  long seed=Long.parseLong(args[0]);
  xa dimension=xa.a(0);fd world=new fd(new MemoryStorage(),"Probe",dimension,seed);
  if(world.s()!=seed)throw new IllegalStateException("seed mismatch");
  cl provider=dimension.b();if(!provider.getClass().getName().equals("yf"))throw new IllegalStateException("provider mismatch");
  System.out.println("BETA_META,"+seed+","+provider.getClass().getName());
  Path export=Paths.get(args[1]);Files.createDirectories(export);
  for(int i=2;i<args.length;i+=2){
   int x=Integer.parseInt(args[i]),z=Integer.parseInt(args[i+1]);
   int cx=Math.floorDiv(x,16),cz=Math.floorDiv(z,16);
   lm chunk=provider.b(cx,cz);if(chunk.j!=cx||chunk.k!=cz||chunk.b.length!=32768)throw new IllegalStateException("chunk shape");
   TreeMap<Integer,Integer> counts=new TreeMap<>();for(byte block:chunk.b)counts.merge(block&255,1,Integer::sum);
   int min=Integer.MAX_VALUE,max=Integer.MIN_VALUE;int high=0,low=0;for(int lx=0;lx<16;lx++)for(int lz=0;lz<16;lz++){int yLast=-1;for(int y=0;y<128;y++){int id=chunk.a(lx,y,lz);if(id!=0&&id!=8&&id!=9&&id!=10&&id!=11)yLast=y;}min=Math.min(min,yLast);max=Math.max(max,yLast);if(yLast>=120)high++;if(yLast<40)low++;}
   Path raw=export.resolve(seed+"_"+cx+"_"+cz+".bin");Files.write(raw,chunk.b);
   byte[] digest=MessageDigest.getInstance("SHA-256").digest(chunk.b);StringBuilder hash=new StringBuilder();for(byte b:digest)hash.append(String.format("%02x",b&255));
   System.out.println("BETA_ROW,"+seed+","+cx+","+cz+","+min+","+max+","+high+","+low+","+hash+","+counts.toString().replace(", ",";").replace("{","").replace("}",""));
  }
 }
}
