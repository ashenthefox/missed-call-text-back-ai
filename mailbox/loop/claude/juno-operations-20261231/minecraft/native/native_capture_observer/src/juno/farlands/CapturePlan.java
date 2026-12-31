package juno.farlands;

import com.google.gson.Gson;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Only explicit plans for an isolated, already-authenticated singleplayer world can arm the observer. */
public record CapturePlan(String runId, String build, String dimension, long seed, double x, double y, double z,
                          float yaw, float pitch, List<Integer> distances, int warmupFrames, int measureFrames,
                          int trialTimeoutSeconds, double cameraToleranceBlocks, float cameraToleranceDegrees) {
    public static CapturePlan load(Path path) throws IOException {
        CapturePlan c = new Gson().fromJson(Files.readString(path), CapturePlan.class);
        if (c == null) throw new IllegalArgumentException("capture plan missing");
        c.validate(); return c;
    }
    public void validate() {
        if (runId == null || !runId.matches("[A-Za-z0-9_-]{1,64}")) throw new IllegalArgumentException("invalid runId");
        if (!"26.3-pre-2".equals(build)) throw new IllegalArgumentException("exact game build required");
        if (!Set.of("minecraft:overworld", "minecraft:the_nether", "minecraft:the_end").contains(dimension)) throw new IllegalArgumentException("dimension");
        for (double value : new double[]{x,y,z,yaw,pitch,cameraToleranceBlocks,cameraToleranceDegrees})if(!Double.isFinite(value))throw new IllegalArgumentException("non-finite scene coordinate/tolerance");
        if (Math.abs(x)>=29_999_000 || Math.abs(z)>=29_999_000 || y < -64 || y > 319 || Math.abs(pitch)>90)throw new IllegalArgumentException("unsafe/unavailable scene position");
        if (distances==null || distances.isEmpty() || distances.size()>6 || new HashSet<>(distances).size()!=distances.size())throw new IllegalArgumentException("distance candidates");
        for (Integer d:distances)if(d==null || d<4 || d>32)throw new IllegalArgumentException("distance outside native cap");
        if(!distances.contains(32))throw new IllegalArgumentException("native maximum must be tried");
        if(warmupFrames<60 || warmupFrames>1000 || measureFrames<180 || measureFrames>3000 || trialTimeoutSeconds<120 || trialTimeoutSeconds>900)throw new IllegalArgumentException("unacceptable sampling/timeout");
        if(cameraToleranceBlocks<=0 || cameraToleranceBlocks>.25 || cameraToleranceDegrees<=0 || cameraToleranceDegrees>1)throw new IllegalArgumentException("camera tolerance");
    }
    public static float angleDifference(float a,float b){return Math.abs(((a-b+180f)%360f+360f)%360f-180f);}
}
