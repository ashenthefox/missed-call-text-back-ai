import java.io.File;
import java.util.*;
/** Actual stock Beta1.7.3 passive cow look-angle helper, manually invoked; no AI ticking, player, actual watcher or imagery. */
public final class NativeLookAngleProbe {
 static final double X=8.5,Y=110,Z=8.5;
 static class MemoryWorld implements wt {
  public ei c(){return null;}public void b(){}public bf a(xa d){return null;}
  public void a(ei i,List p){}public void a(ei i){}public File a(String n){return new File("stock-look-memory-only",n);}
 }
 static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static float step(float now,float desired,float cap){
  float delta=desired-now;
  while(delta< -180f)delta+=360f;
  while(delta>=180f)delta-=360f;
  if(delta>cap)delta=cap;if(delta< -cap)delta= -cap;
  return now+delta;
 }
 static boolean close(double a,double b,double tol){return Math.abs(a-b)<=tol;}
 static void run(long seed,String tag,fd w,bx a,bx target,double dx,double dy,double dz,float yaw,float pitch,float yCap,float pCap,int repeat,boolean invoke,boolean covered){
  a.e(X,Y,Z);target.e(X+dx,Y+dy,Z+dz);a.aS=yaw;a.aT=pitch;
  for(int y=110;y<=113;y++)w.b(10,y,8,covered?1:0,0);
  for(int i=0;i<repeat;i++){
   float by=a.aS,bp=a.aT;
   boolean visible=a.e(target);
   need(visible!=covered,"native eye ray visibility "+tag);
   boolean noWatchTargetBefore=!a.Y()&&a.Z()==null&&a.G()==null;
   double vertical=(a.aN+a.w())-(target.aN+target.w());double horiz=(float)Math.sqrt(dx*dx+dz*dz);
   float desiredYaw=(float)(Math.atan2(dz,dx)*180d/3.1415927410125732d)-90f;
   float innerPitch=(float)(-Math.atan2(vertical,horiz)*180d/3.1415927410125732d);
   float expectedYaw=invoke?step(by,desiredYaw,yCap):by;
   float expectedPitch=invoke?-step(bp,innerPitch,pCap):bp;
   System.out.printf(Locale.ROOT,"LOOK_PRED,%d,%s,%d,%.3f,%.3f,%.3f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%s,%s,%s%n",seed,tag,i,dx,dy,dz,by,bp,yCap,pCap,desiredYaw,innerPitch,expectedYaw,expectedPitch,invoke,visible,noWatchTargetBefore);
   if(invoke)a.a(target,yCap,pCap);
   need(close(a.aS,expectedYaw,.001)&&close(a.aT,expectedPitch,.001),"stock angle readback");
   need(!a.Y()&&a.Z()==null&&a.G()==null&&w.b.isEmpty()&&w.d.isEmpty()&&!a.be&&!target.be,"no watch target, world entities, player or harm");
   bt v=a.ac();double len=Math.sqrt(v.a*v.a+v.b*v.b+v.c*v.c);
   need(close(len,1,.002),"native look vector unit");
   System.out.printf(Locale.ROOT,"LOOK_ACTUAL,%d,%s,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%s,%d,%d%n",seed,tag,i,a.aS,a.aT,v.a,v.b,v.c,!a.Y()&&a.Z()==null&&a.G()==null,w.b.size(),w.d.size());
  }
 }
 public static void main(String[] args){
  Locale.setDefault(Locale.ROOT);long seed=Long.parseLong(args[0]);fd w=new fd(new MemoryWorld(),"StockLookAngleProbe",xa.a(0),seed);need(w.s()==seed&&!w.B&&!w.a&&w.w() instanceof ok,"ordinary world");
  for(int cx=-1;cx<=1;cx++)for(int cz=-1;cz<=1;cz++){lm c=w.c(cx,cz);need(c.j==cx&&c.k==cz,"native coords");}
  for(int x=4;x<=13;x++)for(int z=4;z<=13;z++)for(int y=104;y<=116;y++)w.b(x,y,z,0,0);
  bx actor=new bx(w),target=new bx(w);
  need(actor.aD!=target.aD&&jc.b(actor).equals("Cow")&&jc.b(target).equals("Cow")&&actor.w()==target.w(),"native passive objects, matched eye height");
  System.out.printf(Locale.ROOT,"LOOK_METADATA,%d,%s,%d,%d,%.6f,%.6f%n",seed,jc.b(actor),actor.aD,target.aD,actor.w(),target.w());
  run(seed,"east_capped",w,actor,target,4,0,0,0,0,30,30,3,true,false);
  run(seed,"west_full",w,actor,target,-4,0,0,0,0,180,180,1,true,false);
  run(seed,"north_wrap_shortest",w,actor,target,0,0,-4,170,0,30,30,1,true,false);
  run(seed,"south_unchanged",w,actor,target,0,0,4,0,0,30,30,1,true,false);
  run(seed,"above_full",w,actor,target,4,4,0,0,0,180,180,1,true,false);
  run(seed,"below_full",w,actor,target,4,-4,0,0,0,180,180,1,true,false);
  run(seed,"above_capped_pitch_repeated",w,actor,target,4,4,0,0,0,180,10,3,true,false);
  run(seed,"zero_cap_yaw_from_nonzero_pitch",w,actor,target,4,0,0,15,12,0,0,1,true,false);
  run(seed,"no_callback_control",w,actor,target,4,4,0,15,12,0,0,1,false,false);
  run(seed,"blocked_direct_method",w,actor,target,4,0,0,0,0,30,30,1,true,true);
  run(seed,"blocked_no_callback_control",w,actor,target,4,0,0,0,0,30,30,1,false,true);
  run(seed,"opened_direct_method",w,actor,target,4,0,0,0,0,30,30,1,true,false);
  System.out.println("NATIVE_LOOK_ANGLE_PROBE_PASS,"+seed);
 }
}
