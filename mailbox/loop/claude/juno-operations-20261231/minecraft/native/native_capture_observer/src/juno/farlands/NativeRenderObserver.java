package juno.farlands;

import com.google.gson.Gson;
import com.mojang.blaze3d.pipeline.RenderTarget;
import net.minecraft.SharedConstants;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.world.phys.Vec3;
import java.io.BufferedWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.ArrayList;
import java.time.Instant;
import java.util.concurrent.CompletableFuture;

/** Actual native application frame observer. Does not launch, authenticate, teleport, alter world or synthesize images. */
public final class NativeRenderObserver {
    private static final Gson GSON = new Gson();
    private static final String MARKER = ".isolated_juno_farlands_capture";
    private static CapturePlan plan;
    private static Path output;
    private static BufferedWriter rows;
    private static boolean terminal;
    private static int initialDistance, trialIndex, warm, sampled;
    private static long trialStart, previousFrame, measureStart, readyStart;
    private static String loadSetBefore;
    private static final String OFFICIAL_CLIENT_SHA256="f5ec060c533e6dd77bd906aac77aee9c0cb515f1b1da8304925765f65923824b";
    private static String phase = "INIT";
    private static CompletableFuture<String> screenshot;

    private NativeRenderObserver() {}

    static boolean cameraMatches(GameRenderer renderer, CapturePlan p) {
        Vec3 pos=renderer.mainCamera().position();
        return Math.abs(pos.x-p.x())<=p.cameraToleranceBlocks() && Math.abs(pos.y-p.y())<=p.cameraToleranceBlocks() && Math.abs(pos.z-p.z())<=p.cameraToleranceBlocks()
            && CapturePlan.angleDifference(renderer.mainCamera().yRot(),p.yaw())<=p.cameraToleranceDegrees()
            && Math.abs(renderer.mainCamera().xRot()-p.pitch())<=p.cameraToleranceDegrees();
    }

    private static boolean exactScene(Minecraft mc, GameRenderer renderer, CapturePlan p) {
        return mc.level!=null && mc.player!=null && mc.hasSingleplayerServer() && mc.getSingleplayerServer()!=null
            && p.build().equals(SharedConstants.getCurrentVersion().name())
            && p.seed()==mc.getSingleplayerServer().getWorldGenSettings().options().seed()
            && p.dimension().equals(mc.level.dimension().identifier().toString()) && cameraMatches(renderer,p) && !mc.isPaused() && mc.gui.screen()==null && mc.gui.overlay()==null;
    }

    /** Hash actual code source only, no account/session or launcher command line inspection. */
    private static String runtimeClientSha256() throws Exception {
        var code=Minecraft.class.getProtectionDomain().getCodeSource();if(code==null||!"file".equals(code.getLocation().getProtocol()))return "UNRESOLVED";
        Path runtime=Path.of(code.getLocation().toURI()).toRealPath();if(!Files.isRegularFile(runtime))return "UNRESOLVED";
        MessageDigest h=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(runtime)){byte[] b=new byte[1024*1024];for(int n;(n=in.read(b))>0;)h.update(b,0,n);}return java.util.HexFormat.of().formatHex(h.digest());
    }
    /** Enumerate every public hasChunk probe within native cache range max(2,effective)+3 around camera chunk; compare exact native cache count before and after. Does not infer pending chunks. */
    private static String snapshotChunkSet(Minecraft mc,int cx,int cz,int effective,String stage)throws Exception{
        int radius=Math.max(2,effective)+3;int before=mc.level.getChunkSource().getLoadedChunksCount();var chunks=new ArrayList<int[]>();
        for(int x=cx-radius;x<=cx+radius;x++)for(int z=cz-radius;z<=cz+radius;z++)if(mc.level.hasChunk(x,z))chunks.add(new int[]{x,z});
        int after=mc.level.getChunkSource().getLoadedChunksCount();boolean matches=before==after&&before==chunks.size();String hash=java.util.HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(GSON.toJson(chunks).getBytes(java.nio.charset.StandardCharsets.UTF_8)));
        var row=new LinkedHashMap<String,Object>();row.put("event","native_loaded_chunk_snapshot");row.put("phase",stage);row.put("distance_effective",effective);row.put("captured_utc",Instant.now().toString());row.put("native_cache_count_before",before);row.put("native_cache_count_after",after);row.put("enumerated_count",chunks.size());row.put("enumerated_cache_count_matches",matches);row.put("loaded_chunks",chunks);row.put("loaded_chunks_sha256",hash);row.put("pending_chunks_verified",false);write(row);
        return matches?hash:null;
    }
    public static void onFrame(GameRenderer renderer) {
        if (terminal || !Boolean.getBoolean("juno.farlands.capture.enabled")) return;
        Minecraft mc=Minecraft.getInstance();
        if (mc==null || mc.gameDirectory==null) return;
        try {
            Path base=mc.gameDirectory.toPath().toRealPath();
            if(!Files.isRegularFile(base.resolve(MARKER)))return; // no action in a normal/main game install
            Path control=base.resolve("juno_farlands_capture");
            if (!Files.isDirectory(control) || !control.toRealPath().startsWith(base)) return;
            if (plan==null) {
                Path p=control.resolve("plan.json");if(!Files.isRegularFile(p)||!p.toRealPath().startsWith(control.toRealPath()))return;
                CapturePlan candidate=CapturePlan.load(p);if(!exactScene(mc,renderer,candidate))return; // wait for actual authorized native scene
                String runtimeSha=runtimeClientSha256();
                if(!OFFICIAL_CLIENT_SHA256.equals(runtimeSha)){
                    Files.writeString(control.resolve(candidate.runId()+"_CLIENT_IDENTITY_HOLD.json"),GSON.toJson(Map.of("status","HOLD_RUNTIME_CLIENT_JAR_SHA256_NOT_EXACT","expected_sha256",OFFICIAL_CLIENT_SHA256,"observed_sha256",runtimeSha)),java.nio.file.StandardOpenOption.CREATE_NEW);terminal=true;return;
                }
                plan=candidate;initialDistance=mc.options.renderDistance().get();
                output=control.resolve(candidate.runId());Files.createDirectory(output); // no overwrite
                rows=Files.newBufferedWriter(output.resolve("native_frame_telemetry.jsonl"));
                write(Map.of("event","armed_on_actual_singleplayer_native_scene","build",plan.build(),"seed",plan.seed(),"dimension",plan.dimension(),"native_cap",SharedConstants.MAX_RENDER_DISTANCE,"native_debug_farlands",SharedConstants.DEBUG_ENABLE_FARLANDS,"runtime_client_sha256",runtimeSha,"captured_utc",Instant.now().toString()));
                phase="START";
            }
            if(!exactScene(mc,renderer,plan)){finish(mc,"ABORT_SCENE_CHANGED");return;}
            long now=System.nanoTime();int requested=plan.distances().get(trialIndex);
            if("START".equals(phase)){
                if(requested>SharedConstants.MAX_RENDER_DISTANCE){finish(mc,"ABORT_NATIVE_CAP");return;}
                mc.options.renderDistance().set(requested);trialStart=now;previousFrame=now;warm=0;sampled=0;screenshot=null;loadSetBefore=null;measureStart=0;readyStart=0;phase="WARM";
                write(Map.of("event","trial_begin","distance_requested",requested,"time_ns",now,"captured_utc",Instant.now().toString()));return;
            }
            if(now-trialStart>plan.trialTimeoutSeconds()*1_000_000_000L){trialDone(mc,"TIMEOUT_NATIVE_LOADING_OR_CAPTURE");return;}
            int configured=mc.options.renderDistance().get(),eff=mc.options.getEffectiveRenderDistance();
            var pos=renderer.mainCamera().position();int cx=Math.floorDiv((int)Math.floor(pos.x),16),cz=Math.floorDiv((int)Math.floor(pos.z),16),edge=Math.max(1,requested-1);
            boolean center=mc.level.hasChunk(cx,cz);boolean edges=mc.level.hasChunk(cx+edge,cz)&&mc.level.hasChunk(cx-edge,cz)&&mc.level.hasChunk(cx,cz+edge)&&mc.level.hasChunk(cx,cz-edge);
            boolean sections=mc.levelRenderer.hasRenderedAllSections();int visible=mc.levelRenderer.visibleSections().size();
            boolean ready=configured==requested&&eff==requested&&center&&edges&&sections&&visible>0;
            long between=now-previousFrame;previousFrame=now;
            if("WARM".equals(phase)) {
                if(ready){if(warm==0)readyStart=now;warm++;}else{warm=0;readyStart=0;}
                if(warm>=plan.warmupFrames() && now-readyStart>=2_000_000_000L){
                    loadSetBefore=snapshotChunkSet(mc,cx,cz,eff,"before_measure");if(loadSetBefore==null){trialDone(mc,"FAILED_FULL_CACHE_ENUMERATION_MISMATCH");return;}
                    phase="MEASURE";measureStart=System.nanoTime();previousFrame=measureStart;write(Map.of("event","native_render_ready","distance_requested",requested,"warmup_frames",warm,"loaded_chunks",mc.level.getChunkSource().getLoadedChunksCount(),"visible_sections",visible,"measurement_begin_utc",Instant.now().toString(),"configured_fov_degrees",mc.options.fov().get()));}
                return;
            }
            if("MEASURE".equals(phase)){
                if(!ready){trialDone(mc,"FAILED_NATIVE_READINESS_LOST_DURING_MEASURE");return;}
                var record=new LinkedHashMap<String,Object>();record.put("event","native_render_frame");record.put("trial_index",trialIndex);record.put("sample_index",sampled);record.put("distance_requested",requested);record.put("distance_configured",configured);record.put("distance_effective",eff);record.put("native_frame_time_ns",mc.getFrameTimeNs());record.put("wall_frame_interval_ns",between);record.put("fps_reported_by_native_client",mc.getFps());record.put("loaded_chunks",mc.level.getChunkSource().getLoadedChunksCount());record.put("visible_sections",visible);record.put("center_chunk_loaded",center);record.put("four_inner_edge_probes_loaded",edges);record.put("renderer_all_sections_ready",sections);record.put("captured_utc",Instant.now().toString());record.put("configured_fov_degrees",mc.options.fov().get());record.put("camera",new double[]{pos.x,pos.y,pos.z,renderer.mainCamera().yRot(),renderer.mainCamera().xRot()});write(record);sampled++;
                if(sampled%60==0)rows.flush();
                if(sampled>=plan.measureFrames()&&now-measureStart>=3_000_000_000L){
                    String loadSetAfter=snapshotChunkSet(mc,cx,cz,eff,"after_measure");if(loadSetAfter==null||!loadSetAfter.equals(loadSetBefore)){trialDone(mc,"FAILED_NATIVE_LOADED_SET_CHANGED");return;}
                    write(Map.of("event","native_measurement_elapsed","distance_requested",requested,"elapsed_wall_ns",now-measureStart,"measurement_end_utc",Instant.now().toString(),"loaded_set_sha256",loadSetAfter));rows.flush();
                    Path png=output.resolve("native_distance_"+requested+".png");
                    screenshot=new CompletableFuture<>();CompletableFuture<String> promise=screenshot;
                    RenderTarget target=renderer.mainRenderTarget();if(target==null||target.width<1||target.height<1){trialDone(mc,"FAILED_NO_NATIVE_RENDER_TARGET");return;}
                    Screenshot.takeScreenshot(target,image->{try(image){image.writeToFile(png);promise.complete(java.util.HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(png))));}catch(Exception e){promise.completeExceptionally(e);}});phase="SCREENSHOT";
                }return;
            }
            if("SCREENSHOT".equals(phase) && screenshot.isDone()){
                try{String sha=screenshot.join();if(!ready){trialDone(mc,"FAILED_NATIVE_READINESS_LOST_AT_SCREENSHOT");return;}write(Map.of("event","native_target_png_written","distance_requested",requested,"sha256",sha,"captured_utc",Instant.now().toString()));trialDone(mc,"NATIVE_SAMPLES_AND_SCREENSHOT_RECORDED");}catch(Exception e){trialDone(mc,"FAILED_NATIVE_SCREENSHOT_READBACK");}
            }
        } catch(Exception e) { try {if(plan!=null&&rows!=null)write(Map.of("event","observer_error","reason",e.getClass().getSimpleName()));}catch(Exception ignored){} finish(mc,"ABORT_OBSERVER_ERROR"); }
    }

    private static void write(Map<String,?> row)throws Exception {rows.write(GSON.toJson(row));rows.newLine();}
    private static void trialDone(Minecraft mc,String status)throws Exception{
        write(Map.of("event","trial_end","distance_requested",plan.distances().get(trialIndex),"measured_frames",sampled,"warmup_ready_frames",warm,"status",status));rows.flush();trialIndex++;
        if(trialIndex>=plan.distances().size())finish(mc,"OBSERVATION_COMPLETE_EXTERNAL_GATE_REQUIRED");else phase="START";
    }
    private static void finish(Minecraft mc,String end){
        terminal=true;
        if(plan!=null){try{mc.options.renderDistance().set(initialDistance);}catch(Exception ignored){}}
        if(rows!=null){try{write(Map.of("event","observer_end","status",end,"restored_initial_render_distance",initialDistance));rows.close();}catch(Exception ignored){}}
    }
}
