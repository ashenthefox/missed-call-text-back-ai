import java.io.File;
import java.util.*;
import java.nio.file.*;
import java.security.*;
/** Actual exact Beta1.7.3 direct raw generator, pre-population only. */
public final class ExpandedBetaGeneratorProbe {
 static class MemoryStorage implements wt {
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}
  public void a(ei info,List players){}public void a(ei info){}public File a(String name){return new File("expanded-native-memory-only",name);}
 }
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static String hash(byte[] data)throws Exception{StringBuilder s=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(data))s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
 static class Tops {
  int min=128,max=-1,sum=0,tall=0,ceiling=0;
  void add(int y){min=Math.min(min,y);max=Math.max(max,y);sum+=y;if(y>=120)tall++;if(y==127)ceiling++;}
  String data(){return min+","+max+","+sum+","+tall+","+ceiling;}
 }
 public static void main(String[] args)throws Exception {
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);Path out=Paths.get(args[1]);Files.createDirectory(out);
  xa dim=xa.a(0);fd world=new fd(new MemoryStorage(),"ExpandedNativeGenerator",dim,seed);
  need(world.s()==seed&&!world.B&&!world.a,"ordinary native seed/flags");
  cl provider=dim.b();need(provider.getClass().getName().equals("yf"),"direct provider");
  List<String> coordinates=new ArrayList<>(Files.readAllLines(Paths.get(args[2])));if(args.length>3&&args[3].equals("reverse"))Collections.reverse(coordinates);
  Set<String> seen=new HashSet<>();TreeMap<Integer,String> material=new TreeMap<>();
  System.out.printf("EXPANDED_META,%d,%s,%d%n",seed,provider.getClass().getName(),coordinates.size());
  for(String line:coordinates){
   String[] pair=line.split("\t");int cx=Integer.parseInt(pair[0]),cz=Integer.parseInt(pair[1]);need(seen.add(cx+","+cz),"unique coordinate");
   lm c=provider.b(cx,cz);need(c.j==cx&&c.k==cz&&c.b.length==32768,"native raw dimensions");
   TreeMap<Integer,Integer> counts=new TreeMap<>();int air=0,solid=0,fluid=0,other=0;
   Tops solidTop=new Tops(),fluidTop=new Tops(),nonairTop=new Tops();
   for(int lx=0;lx<16;lx++)for(int lz=0;lz<16;lz++){
    int lastS=-1,lastF=-1,lastN=-1;
    for(int y=0;y<128;y++){
     int id=c.b[(lx*16+lz)*128+y]&255;need(id==c.a(lx,y,lz),"native chunk accessor equality");
     counts.merge(id,1,Integer::sum);
     if(id==0){air++;continue;}
     need(uu.m[id]!=null,"registered native block ID");
     ln m=uu.m[id].bA;boolean s=m.a(),f=m.d();need(!(s&&f),"exclusive material");
     material.put(id,m.getClass().getName()+":"+s+":"+m.b()+":"+m.c()+":"+f);
     lastN=y;if(s){solid++;lastS=y;}else if(f){fluid++;lastF=y;}else other++;
    }
    solidTop.add(lastS);fluidTop.add(lastF);nonairTop.add(lastN);
   }
   need(air+solid+fluid+other==32768,"raw categories");
   StringBuilder ids=new StringBuilder();for(Map.Entry<Integer,Integer> e:counts.entrySet()){if(ids.length()>0)ids.append(';');ids.append(e.getKey()).append(':').append(e.getValue());}
   String file=seed+"_"+cx+"_"+cz+".bin";Files.write(out.resolve(file),c.b);
   System.out.printf("EXPANDED_ROW,%d,%d,%d,%d,%d,%d,%d,%s,%s,%s,%s,%s%n",seed,cx,cz,air,solid,fluid,other,solidTop.data(),fluidTop.data(),nonairTop.data(),hash(c.b),ids);
  }
  for(Map.Entry<Integer,String> e:material.entrySet())System.out.printf("EXPANDED_MATERIAL,%d,%d,%s%n",seed,e.getKey(),e.getValue());
  System.out.printf("EXPANDED_NATIVE_PASS,%d,%d%n",seed,seen.size());
 }
}
