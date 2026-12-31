import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.world.phys.AABB;
import org.joml.Matrix4f;
import java.util.*;
/** Actual official native pure Frustum + chosen JOML culling projection and AABBs. No client/renderer/device/window. */
public final class NativeFrustumProbe {
 record Config(String id,int distance,int clouds,float dynamicFov,float configuredFov){}
 static final Config[] CONFIGS={new Config("d4_low_cloud",4,2,70,70),new Config("d2_default_cloud",2,128,55,70),new Config("d32_default_cloud",32,128,70,70)};
 static final double[][] CENTERS={{0,0,0},{12550824.5,95.5,-12550824.5},{.5,95.5,-3200000.5}};
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static String matrix(Matrix4f m){float[] v=m.get(new float[16]);StringJoiner s=new StringJoiner(";");for(float x:v)s.add(Float.toHexString(x));return s.toString();}
 static String bounds(AABB a){StringJoiner s=new StringJoiner(";");for(double x:new double[]{a.minX,a.minY,a.minZ,a.maxX,a.maxY,a.maxZ})s.add(Double.toHexString(x));return s.toString();}
 static AABB world(AABB a,double[] c,int yaw){
  if(yaw==0)return a.move(c[0],c[1],c[2]);
  return new AABB(-a.maxZ,a.minY,a.minX,-a.minZ,a.maxY,a.maxX).move(c[0],c[1],c[2]);
 }
 static void box(String id,String name,Frustum f,AABB a){
  boolean visible=f.isVisible(a),point=f.pointInFrustum((a.minX+a.maxX)*.5,(a.minY+a.maxY)*.5,(a.minZ+a.maxZ)*.5);
  Frustum copy=new Frustum(f);need(copy.isVisible(a)==visible&&copy.pointInFrustum((a.minX+a.maxX)*.5,(a.minY+a.maxY)*.5,(a.minZ+a.maxZ)*.5)==point,"native copied frustum matches");
  System.out.printf("FRUSTUM_BOX,%s,%s,%s,%s,%s%n",id,name,bounds(a),visible,point);
 }
 static void run(Config cfg,boolean z01,double[] c,int centerIndex,int yaw){
  float near=.05f,far=Math.max(cfg.distance*16*4,cfg.clouds*16),fov=Math.max(cfg.dynamicFov,cfg.configuredFov);
  float width=1600,height=900;
  Matrix4f view=yaw==0?new Matrix4f():new Matrix4f().rotationY((float)Math.PI/2);
  Matrix4f proj=new Matrix4f().perspective(fov*.017453292f,width/height,near,far,z01);
  Frustum f=new Frustum(view,proj);f.prepare(c[0],c[1],c[2]);need(f.getCamX()==c[0]&&f.getCamY()==c[1]&&f.getCamZ()==c[2],"native prepared camera doubles");
  String id=cfg.id+"_"+z01+"_"+centerIndex+"_"+yaw;
  AABB nearBounds=f.getNearPlaneBounds();
  System.out.printf(Locale.ROOT,"FRUSTUM_FIXTURE,%s,%s,%d,%d,%.1f,%.1f,%.1f,%s,%d,%d,%.4f,%.1f,%.8f,%.8f,%.8f,%s,%s,%s%n",id,cfg.id,cfg.distance,cfg.clouds,cfg.dynamicFov,cfg.configuredFov,fov,z01,(int)width,(int)height,near,far,c[0],c[1],c[2],matrix(view),matrix(proj),bounds(nearBounds));
  Map<String,AABB> tests=new LinkedHashMap<>();
  tests.put("front",new AABB(-.5,-.5,-10.5,.5,.5,-9.5));
  tests.put("side_out",new AABB(20,-.5,-10.5,21,.5,-9.5));
  tests.put("vertical_out",new AABB(-.5,20,-10.5,.5,21,-9.5));
  tests.put("behind",new AABB(-.5,-.5,1,.5,.5,2));
  tests.put("very_near",new AABB(-.001,-.001,-.015,.001,.001,-.010));
  tests.put("near_convention_probe",new AABB(-.001,-.001,-.040,.001,.001,-.030));
  tests.put("near_straddle",new AABB(-.001,-.001,-.070,.001,.001,-.035));
  tests.put("far_inside",new AABB(-.5,-.5,-far+20,.5,.5,-far+21));
  tests.put("far_outside",new AABB(-.5,-.5,-far-21,.5,.5,-far-20));
  tests.put("far_straddle",new AABB(-.5,-.5,-far-20,.5,.5,-far+10));
  tests.put("side_partial_center_out",new AABB(12,-.5,-10.5,14,.5,-9.5));
  tests.put("beyond_tracking_but_projection_inside",new AABB(-.5,-.5,-Math.min(far-20,cfg.distance*16+100)-.5,.5,.5,-Math.min(far-20,cfg.distance*16+100)+.5));
  for(var e:tests.entrySet())box(id,e.getKey(),f,world(e.getValue(),c,yaw));
  box(id,"fixed_world_minus_Z",f,new AABB(-.5,-.5,-10.5,.5,.5,-9.5).move(c[0],c[1],c[2]));
  box(id,"fixed_world_plus_X",f,new AABB(9.5,-.5,-.5,10.5,.5,.5).move(c[0],c[1],c[2]));
  // Same world box, then a deliberately shifted camera, not player movement.
  AABB target=world(tests.get("front"),c,yaw);
  Frustum shifted=new Frustum(f);shifted.prepare(c[0]+10000,c[1],c[2]+10000);
  boolean before=f.isVisible(target),after=shifted.isVisible(target);need(before&&!after,"native fixed box shifted camera comparison");
  System.out.printf("FRUSTUM_TRANSLATE,%s,%s,%s,%s,%.8f,%.8f,%.8f%n",id,bounds(target),before,after,shifted.getCamX(),shifted.getCamY(),shifted.getCamZ());
 }
 public static void main(String[] args){
  Locale.setDefault(Locale.ROOT);
  for(Config c:CONFIGS)for(boolean z01:new boolean[]{false,true})for(int i=0;i<CENTERS.length;i++)for(int yaw:new int[]{0,90})run(c,z01,CENTERS[i],i,yaw);
  System.out.println("NATIVE_FRUSTUM_PROBE_PASS");
 }
}
