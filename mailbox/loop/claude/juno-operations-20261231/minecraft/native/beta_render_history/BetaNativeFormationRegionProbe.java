import java.util.*;
import java.nio.file.*;
/** Contiguous native renderer block-input field, not a visual render or game session. */
public class BetaNativeFormationRegionProbe {
 public static void main(String[] args)throws Exception{
  long seed=Long.parseLong(args[0]);Path out=Paths.get(args[1]);Files.createDirectories(out);
  fd w=BetaNativeRenderCacheProbe.world(seed);int loX=12550768>>4,hiX=12550864>>4,loZ=-2,hiZ=2;
  Set<Integer> keys=new HashSet<>();int halo=0;
  for(int x=loX-1;x<=hiX+1;x++)for(int z=loZ-1;z<=hiZ+1;z++){lm c=w.c(x,z);if(c.j!=x||c.k!=z||!keys.add(yy.a(x,z)))throw new IllegalStateException("unexpected local alias");halo++;}
  System.out.printf("FORMATION_META,%d,%d,%d,%d,%d,%d%n",seed,loX,hiX,loZ,hiZ,halo);
  for(int cx=loX;cx<=hiX;cx++)for(int cz=loZ;cz<=hiZ;cz++){
   int x=cx<<4,z=cz<<4;byte[] b=new byte[32768];int tall=0;
   for(int oy=0;oy<128;oy+=16){ew cache=new ew(w,x-1,oy-1,z-1,x+17,oy+17,z+17);
    for(int lx=0;lx<16;lx++)for(int lz=0;lz<16;lz++)for(int y=oy;y<oy+16;y++){
     int q=cache.a(x+lx,y,z+lz);if(q!=w.a(x+lx,y,z+lz))throw new IllegalStateException("domain cache mismatch");b[(lx*16+lz)*128+y]=(byte)q;
    }
   }
   if(!Arrays.equals(b,w.c(cx,cz).b))throw new IllegalStateException("provider mismatch");
   for(int i=0;i<256;i++){int top=-1;for(int y=0;y<128;y++){int q=b[i*128+y]&255;if(q!=0&&q!=8&&q!=9&&q!=10&&q!=11)top=y;}if(top>=120)tall++;}
   Files.write(out.resolve(seed+"_"+x+"_"+z+".bin"),b);System.out.printf("FORMATION_ROW,%d,%d,%d,%d,%s%n",seed,x,z,tall,BetaNativeRenderCacheProbe.sha(b));
  }
 }
}
