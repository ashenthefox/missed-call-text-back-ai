import java.util.*;
/** Native base-entity collision query and direct move primitive in isolated world; not a player, game or client. */
public class BetaNativeCollisionProbe {
 static class DiagnosticEntity extends sn {
  DiagnosticEntity(fd world){super(world);}
  protected void b(){} protected void a(nu n){} protected void b(nu n){}
 }
 static void require(boolean b,String m){if(!b)throw new IllegalStateException(m);}
 static fd world(){return new fd(new BetaNativeRenderCacheProbe.MemoryStorage(),"BetaCollisionEvidence",xa.a(0),42L);}
 static void check(int x,int z) {
  fd w=world();ew cache=new ew(w,x-1,-1,z-1,x+2,2,z+2);
  int render=cache.a(x,0,z),access=w.a(x,0,z);
  DiagnosticEntity e=new DiagnosticEntity(w);require(!e.bq,"native noclip must be off");
  eq box=eq.b(x+.2,.2,z+.2,x+.8,.8,z+.8);
  int collisions=w.a(e,box).size();
  e.e(x+.5,2.0,z+.5);double initial=e.aN;e.b(0,-4,0);double after=e.aN;
  System.out.printf(Locale.ROOT,"COLLISION_ROW,%d,%d,%d,%d,%d,%.6f,%.6f,%s%n",x,z,render,access,collisions,initial,after,e.bq);
 }
 static void traverse(double x,double z,double dx,double dz){
  fd w=world();DiagnosticEntity e=new DiagnosticEntity(w);require(!e.bq,"native noclip must be off");
  e.e(x,140.0,z);e.b(dx,0,dz);
  System.out.printf(Locale.ROOT,"MOVE_ROW,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%s%n",x,z,dx,dz,e.aM,e.aN,e.aO,e.bq);
 }
 public static void main(String[] args){
  int[][] points={{0,0},{31999999,0},{32000000,0},{32000001,0},{-32000000,0},{-32000001,0},{0,31999999},{0,32000000},{0,32000001},{0,-32000000},{0,-32000001}};
  for(int[] p:points)check(p[0],p[1]);
  traverse(31999999.0,.5,2.0,0);traverse(-31999999.0,.5,-2.0,0);traverse(.5,31999999.0,0,2.0);traverse(.5,-31999999.0,0,-2.0);
 }
}
