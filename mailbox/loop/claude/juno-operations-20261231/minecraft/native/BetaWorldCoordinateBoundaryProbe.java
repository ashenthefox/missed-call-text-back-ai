/** Official Beta block-access call versus raw chunk generator at edge coordinates. No player or client launch. */
public class BetaWorldCoordinateBoundaryProbe {
 public static void main(String[] args){
  int max=32000000;long seed=42L;xa dimension=xa.a(0);
  fd world=new fd(new BetaNativeChunkProbe.MemoryStorage(),"EdgeProbe",dimension,seed);cl provider=dimension.b();
  int[][] points={{0,0},{max-1,0},{max,0},{max+1,0},{-max+1,0},{-max,0},{-max-1,0},{0,max-1},{0,max},{0,max+1},{0,-max+1},{0,-max},{0,-max-1}};
  int[] yy={0,1,20,40,64,100,127};
  for(int[] q:points){int x=q[0],z=q[1];lm c=provider.b(Math.floorDiv(x,16),Math.floorDiv(z,16));
   for(int y:yy){int raw=c.a(Math.floorMod(x,16),y,Math.floorMod(z,16));int accessor=world.a(x,y,z);System.out.printf("EDGE_ROW,%d,%d,%d,%d,%d%n",x,y,z,raw,accessor);}
  }
 }
}
