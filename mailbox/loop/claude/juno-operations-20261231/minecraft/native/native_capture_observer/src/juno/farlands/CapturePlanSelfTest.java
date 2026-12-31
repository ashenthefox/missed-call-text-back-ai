package juno.farlands;
import java.nio.file.*;
import java.util.*;
public class CapturePlanSelfTest {
 static int passed=0;
 static CapturePlan make(String run,String build,String dim,double x,int warm,int measure,int timeout,List<Integer> distances,double tol,float angle){return new CapturePlan(run,build,dim,42,x,200,0,0,20,distances,warm,measure,timeout,tol,angle);}
 static void accept(CapturePlan p){p.validate();passed++;}
 static void reject(CapturePlan p){try{p.validate();throw new AssertionError("invalid plan accepted");}catch(IllegalArgumentException expected){passed++;}}
 public static void main(String[] args)throws Exception{
  var ok=List.of(16,24,32);accept(make("seed42_axisX","26.3-pre-2","minecraft:overworld",2800000,120,300,300,ok,.03,0.5f));
  reject(make("../outside","26.3-pre-2","minecraft:overworld",2800000,120,300,300,ok,.03,0.5f));
  reject(make("x","1.21.11","minecraft:overworld",0,120,300,300,ok,.03,0.5f));
  reject(make("x","26.3-pre-2","unknown",0,120,300,300,ok,.03,0.5f));
  reject(make("x","26.3-pre-2","minecraft:overworld",32000000,120,300,300,ok,.03,0.5f));
  reject(make("x","26.3-pre-2","minecraft:overworld",Double.NaN,120,300,300,ok,.03,0.5f));
  reject(make("x","26.3-pre-2","minecraft:overworld",0,1,300,300,ok,.03,0.5f));
  reject(make("x","26.3-pre-2","minecraft:overworld",0,120,1,300,ok,.03,0.5f));
  reject(make("x","26.3-pre-2","minecraft:overworld",0,120,300,1,ok,.03,0.5f));
  reject(make("x","26.3-pre-2","minecraft:overworld",0,120,300,300,List.of(16,24,33),.03,0.5f));
  reject(make("x","26.3-pre-2","minecraft:overworld",0,120,300,300,List.of(16,24),.03,0.5f));
  reject(make("x","26.3-pre-2","minecraft:overworld",0,120,300,300,List.of(32,32),.03,0.5f));
  reject(make("x","26.3-pre-2","minecraft:overworld",0,120,300,300,ok,5,0.5f));
  reject(make("x","26.3-pre-2","minecraft:overworld",0,120,300,300,ok,.03,10f));
  if(CapturePlan.angleDifference(179,-179)!=2)throw new AssertionError("angle wrap failed");passed++;
  Path p=Files.createTempFile("juno-native-plan-test",".json");try{Files.writeString(p,"{\"runId\":\"load\",\"build\":\"26.3-pre-2\",\"dimension\":\"minecraft:the_end\",\"seed\":42,\"x\":12560000,\"y\":220,\"z\":0,\"yaw\":179,\"pitch\":20,\"distances\":[16,24,32],\"warmupFrames\":120,\"measureFrames\":300,\"trialTimeoutSeconds\":300,\"cameraToleranceBlocks\":0.03,\"cameraToleranceDegrees\":0.5}");if(!CapturePlan.load(p).dimension().equals("minecraft:the_end"))throw new AssertionError();passed++;}finally{Files.deleteIfExists(p);}
  System.out.println("CAPTURE_PLAN_PASS "+passed+" validation controls (no game or footage)");
 }
}
