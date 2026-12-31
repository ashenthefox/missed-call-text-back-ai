package juno.frameqa;
import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.SharedConstants;
import net.minecraft.client.Minecraft;
import java.nio.file.Path;
import java.nio.file.Files;
import java.io.BufferedWriter;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.*;
/** Separate, bounded, read-only native input/present observer. No injection of user input, no shader or frame modification. */
public final class FrameInputObserver {
 private static final String SHA="f5ec060c533e6dd77bd906aac77aee9c0cb515f1b1da8304925765f65923824b";
 private static final Gson GSON=new Gson();
 private static final String ENABLE="juno.farlands.frameqa.enabled";
 private static Plan plan;private static BufferedWriter out;private static boolean done;
 private static long start, lastPresent;private static int frame,index,input;
 record Plan(String runId,long seed,String dimension,boolean debug,int distance,int seconds,double x,double y,double z,double yaw,double pitch){}
 private static void need(boolean b,String m){if(!b)throw new IllegalArgumentException(m);}
 private static Plan load(Path p)throws Exception{
  JsonObject o=JsonParser.parseString(Files.readString(p)).getAsJsonObject();
  need(o.keySet().equals(Set.of("run_id","seed","dimension","debug_farlands","distance","duration_seconds","camera")),"exact plan keys");
  var c=o.getAsJsonArray("camera");need(c.size()==5,"camera len");
  String id=o.get("run_id").getAsString(), dim=o.get("dimension").getAsString();
  need(id.matches("[a-zA-Z0-9_-]{1,64}"),"run_id");need(Set.of("minecraft:overworld","minecraft:the_nether","minecraft:the_end").contains(dim),"dimension");
  int d=o.get("distance").getAsInt(),s=o.get("duration_seconds").getAsInt();need(d>=2&&d<=32&&s>=5&&s<=45,"duration or distance");
  double[] a=new double[5];for(int i=0;i<5;i++){a[i]=c.get(i).getAsDouble();need(Double.isFinite(a[i]),"finite pose");}
  need(Math.abs(a[0])<30_000_000&&Math.abs(a[2])<30_000_000&&Math.abs(a[1])<1024&&Math.abs(a[4])<=90,"pose bounds");
  return new Plan(id,o.get("seed").getAsLong(),dim,o.get("debug_farlands").getAsBoolean(),d,s,a[0],a[1],a[2],a[3],a[4]);
 }
 private static double angle(double a,double b){return Math.abs(Math.IEEEremainder(a-b,360.0));}
 private static String hashClient()throws Exception{
  var loc=Minecraft.class.getProtectionDomain().getCodeSource();if(loc==null||!"file".equals(loc.getLocation().getProtocol()))return "UNRESOLVED";
  Path p=Path.of(loc.getLocation().toURI()).toRealPath();if(!Files.isRegularFile(p))return "UNRESOLVED";
  var h=MessageDigest.getInstance("SHA-256");try(var i=Files.newInputStream(p)){byte[] b=new byte[1048576];for(int n;(n=i.read(b))>0;)h.update(b,0,n);}return HexFormat.of().formatHex(h.digest());
 }
 private static boolean scene(Minecraft mc,Plan p,boolean initial){
  if(mc.level==null||mc.player==null||mc.getSingleplayerServer()==null||!mc.hasSingleplayerServer()||mc.isPaused()||!mc.isWindowActive()||!mc.mouseHandler.isMouseGrabbed()||mc.gui.screen()!=null||mc.gui.overlay()!=null)return false;
  if(!"26.3-pre-2".equals(SharedConstants.getCurrentVersion().name())||p.debug!=SharedConstants.DEBUG_ENABLE_FARLANDS||p.seed!=mc.getSingleplayerServer().getWorldGenSettings().options().seed()||!p.dimension.equals(mc.level.dimension().identifier().toString()))return false;
  if(mc.options.renderDistance().get()!=p.distance||mc.options.getEffectiveRenderDistance()!=p.distance||!mc.levelRenderer.hasRenderedAllSections()||mc.levelRenderer.visibleSections().isEmpty())return false;
  var c=mc.gameRenderer.gameRenderState().levelRenderState.cameraRenderState;if(c==null||c.pos==null||c.projectionMatrix==null)return false;
  if(Math.abs(c.pos.x-p.x)>0.25||Math.abs(c.pos.y-p.y)>0.25||Math.abs(c.pos.z-p.z)>0.25)return false;
  return !initial||angle(c.yRot,p.yaw)<=1&&Math.abs(c.xRot-p.pitch)<=1;
 }
 private static void write(Map<String,?> row)throws Exception{out.write(GSON.toJson(row));out.newLine();}
 private static void end(String reason){done=true;if(out!=null){try{write(Map.of("event","end","status",reason,"frames",frame,"inputs",input,"mono_ns",System.nanoTime(),"seq",index++));out.close();}catch(Exception ignored){}}}
 public static synchronized void accepted(double dx,double dy){
  if(done||out==null||!Boolean.getBoolean(ENABLE)||!Double.isFinite(dx)||!Double.isFinite(dy)||(dx==0&&dy==0))return;
  try{if(input>=20000){end("HOLD_INPUT_LIMIT");return;}long now=System.nanoTime();write(Map.of("event","accepted_relative_mouse","seq",index++,"input_id",input++,"mono_ns",now,"dx",dx,"dy",dy));}catch(Exception e){end("HOLD_OBSERVER_WRITE");}
 }
 public static synchronized void present(Minecraft mc) {
  if(done||!Boolean.getBoolean(ENABLE)||mc==null||mc.gameDirectory==null)return;
  try{
   var c=mc.gameRenderer.gameRenderState().levelRenderState.cameraRenderState;
   if(plan==null){
    Path base=mc.gameDirectory.toPath().toRealPath();if(!Files.isRegularFile(base.resolve(".isolated_juno_farlands_capture")))return;
    Path dir=base.resolve("juno_frame_input_qa");if(!Files.isDirectory(dir)||!dir.toRealPath().startsWith(base))return;
    Path p=dir.resolve("plan.json");if(!Files.isRegularFile(p)||!p.toRealPath().startsWith(dir.toRealPath())||Files.size(p)>4096)return;
    Plan q=load(p);if(!scene(mc,q,true))return;if(!SHA.equals(hashClient())){done=true;Files.writeString(dir.resolve(q.runId+"_HOLD_CLIENT_IDENTITY.json"),"{\"status\":\"HOLD_EXACT_RUNTIME_JAR_REQUIRED\"}",java.nio.file.StandardOpenOption.CREATE_NEW);return;}
    Path target=dir.resolve(q.runId);Files.createDirectory(target);out=Files.newBufferedWriter(target.resolve("native_present_input.jsonl"));plan=q;start=System.nanoTime();lastPresent=start;
    var a=new LinkedHashMap<String,Object>();a.put("event","armed");a.put("seq",index++);a.put("mono_ns",start);a.put("utc",Instant.now().toString());a.put("official_runtime_client_sha256",SHA);a.put("build","26.3-pre-2");a.put("seed",q.seed);a.put("dimension",q.dimension);a.put("debug_farlands",q.debug);a.put("distance",q.distance);a.put("duration_seconds",q.seconds);a.put("camera",List.of(q.x,q.y,q.z,q.yaw,q.pitch));a.put("synthetic_fixture",false);a.put("max_heap_bytes",Runtime.getRuntime().maxMemory());write(a);
   }
   if(!scene(mc,plan,false)){end("HOLD_SCENE_OR_READINESS_CHANGED");return;}
   long now=System.nanoTime();if(now-start>plan.seconds*1_000_000_000L){end("OBSERVATION_COMPLETE_EXTERNAL_QA_REQUIRED");return;}
   if(frame>=20000){end("HOLD_FRAME_LIMIT");return;}
   float m11=c.projectionMatrix.m11();double vfov=Math.toDegrees(2*Math.atan(1/Math.abs(m11)));if(!(Double.isFinite(vfov)&&vfov>0&&vfov<180)){end("HOLD_INVALID_PROJECTION");return;}
   var r=new LinkedHashMap<String,Object>();r.put("event","native_present_return");r.put("seq",index++);r.put("frame_id",frame++);r.put("mono_ns",now);r.put("interval_ns",now-lastPresent);r.put("native_frame_time_ns",mc.getFrameTimeNs());r.put("configured_distance",mc.options.renderDistance().get());r.put("effective_distance",mc.options.getEffectiveRenderDistance());r.put("configured_simulation_distance",mc.options.simulationDistance().get());r.put("configured_fov_degrees",mc.options.fov().get());r.put("live_camera_fov_degrees",mc.gameRenderer.mainCamera().getFov());r.put("projection_vertical_fov_degrees",vfov);r.put("projection_m11",m11);r.put("camera",List.of(c.pos.x,c.pos.y,c.pos.z,c.yRot,c.xRot));r.put("loaded_chunks",mc.level.getChunkSource().getLoadedChunksCount());r.put("visible_sections",mc.levelRenderer.visibleSections().size());r.put("renderer_all_sections_ready",true);r.put("native_target_size",List.of(mc.gameRenderer.mainRenderTarget().width,mc.gameRenderer.mainRenderTarget().height));write(r);lastPresent=now;
   if(frame%60==0)out.flush();
  }catch(Exception e){end("HOLD_OBSERVER_ERROR");}
 }
}
