import java.util.*;
/** In-memory native helpers only. No Minecraft client, GL context, settings save, actual renderer allocation or mesh rebuild.
 * MemoryOptions intercepts file save, Slot intercepts GL-bearing position initialization only. */
public class BetaPureRenderHelpers {
 static class MemoryOptions extends kv {int saves;public void b(){saves++;}}
 static class CameraRecord extends ls {CameraRecord(double x,double y,double z){super(null);aM=x;aN=y;aO=z;}}
 static class Slot extends dk {
  Slot(int id,int cx,int cy,int cz,boolean visible){super(null,new ArrayList(),cx,cy,cz,16,0);w=id;o=visible;}
  @Override public void a(int cx,int cy,int cz){q=cx;r=cy;s=cz;}
 }
 static void need(boolean b,String msg){if(!b)throw new IllegalStateException(msg);}
 static String raw(float v){return String.format(Locale.ROOT,"%08x",Float.floatToRawIntBits(v));}
 static boolean expected(float[][] planes,double[] b){for(float[] p:planes){double max=p[0]*(p[0]>=0?b[3]:b[0])+p[1]*(p[1]>=0?b[4]:b[1])+p[2]*(p[2]>=0?b[5]:b[2])+p[3];if(max<=0)return false;}return true;}
 static void frustum(){
  double[] cameras={0,12550784,-31999984};
  for(int i=0;i<4;i++){int far=512>>i;float[][] planes={{1,0,1,0},{-1,0,1,0},{0,1,1,0},{0,-1,1,0},{0,0,1,-.05f},{0,0,-1,far}};dr helper=new dr();for(int j=0;j<6;j++)System.arraycopy(planes[j],0,helper.a[j],0,4);
   // Explicit synthetic square 90-degree pyramid; not actual Beta projection. Boundary touch cases intentionally included.
   double[][] boxes={{-1,-1,10,1,1,12},{-1,-1,-4,1,1,-2},{-1,-1,0,1,1,.02},{-1,-1,.04,1,1,.06},{-1,-1,far,1,1,far+1},{-1,-1,far-1,1,1,far+1},{-1,-1,far+1,1,1,far+2},{20,-1,10,21,1,11},{9,-1,10,12,1,11},{-12,-1,10,-10,1,11},{-1,20,10,1,21,11},{-1,9,10,1,12,11},{-1,-1,10,1,1,10},{0,0,0,0,0,0}};
   for(double cam:cameras)for(int j=0;j<boxes.length;j++){double[] b=boxes[j].clone(); // source sr subtracts camera before native dr; test exact fixture relative transform without sr's GL-reading constructor
    double[] world={b[0]+cam,b[1]+64,b[2]-cam,b[3]+cam,b[4]+64,b[5]-cam};double[] r={world[0]-cam,world[1]-64,world[2]+cam,world[3]-cam,world[4]-64,world[5]+cam};
    boolean got=helper.a(r[0],r[1],r[2],r[3],r[4],r[5]);need(got==expected(planes,r),"native plane helper mismatch");
    System.out.printf(Locale.ROOT,"FRUSTUM,%d,%.0f,%d,%d,%s,%s%n",i,cam,j,far,got,Arrays.toString(r));
   }
  }
 }
 static void compare(){
  int[][] offsets={{0,0,0},{16,0,0},{17,0,0},{-16,0,0},{32,0,0},{5,6,7},{15,0,0},{16,0,0},{32,0,0}};
  boolean[] visible={false,false,true,true,false,true,true,true,true};
  int[] positions={0,12550784,-31999984};
  for(int p:positions){
   CameraRecord c=new CameraRecord(p,64,-p);List<Slot> slots=new ArrayList<>();md comparator=new md(c);
   for(int j=0;j<offsets.length;j++){int[] v=offsets[j];Slot s=new Slot(j,p+v[0],64+v[1],-p+v[2],visible[j]);slots.add(s);float dist=s.a(c);float ex=(float)v[0]*(float)v[0]+(float)v[1]*(float)v[1]+(float)v[2]*(float)v[2];need(Float.floatToRawIntBits(dist)==Float.floatToRawIntBits(ex),"distance");System.out.printf(Locale.ROOT,"SLOT,%d,%d,%s,%d,%d,%d,%s%n",p,j,visible[j],v[0],v[1],v[2],raw(dist));}
   for(Slot a:slots)for(Slot b:slots){int ex=a.o!=b.o?(a.o?1:-1):a.a(c)<b.a(c)?1:a.a(c)>b.a(c)?-1:a.w<b.w?1:-1;int got=comparator.a(a,b);need(got==ex,"comparator");System.out.printf("CMP,%d,%d,%d,%d%n",p,a.w,b.w,got);}
   // Native comparator sorting only; no actual n scheduler call. Distinct identities and w indices.
   Collections.sort(slots,comparator);StringBuilder order=new StringBuilder();for(int i=slots.size()-1;i>=0;i--){if(order.length()>0)order.append(';');order.append(slots.get(i).w);}
   System.out.printf("PRIORITY,%d,%s%n",p,order);
  }
 }
 public static void main(String[] args){Locale.setDefault(Locale.ROOT);
  MemoryOptions o=new MemoryOptions();need(o.e==0,"native default");int[] delta={1,-1,4,5,-5,0,7,-7};
  for(int i=0;i<4;i++)for(int d:delta){o.e=i;int before=o.saves;o.a(ht.e,d);need(o.e==((i+d)&3)&&o.saves==before+1,"native cycle");System.out.printf("CYCLE,%d,%d,%d,%s,%d%n",i,d,o.e,o.c(ht.e),o.saves-before);}
  frustum();compare();System.out.println("PASS");
 }
}
