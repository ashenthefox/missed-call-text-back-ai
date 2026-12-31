import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.Locale;
/** Direct tiny native class probe; does not start Minecraft, world, server, or accounts. */
public class FarlandsFlagProbe {
  public static void main(String[] args) throws Exception {
    Class<?> c=Class.forName("net.minecraft.SharedConstants");
    Field debug=c.getField("DEBUG_ENABLED"), far=c.getField("DEBUG_ENABLE_FARLANDS");
    boolean d=debug.getBoolean(null),f=far.getBoolean(null);
    Class<?> noise=Class.forName("net.minecraft.world.level.levelgen.synth.GradientNoise");
    Method wrap=noise.getDeclaredMethod("wrap",double.class);wrap.setAccessible(true);
    double sample=67_108_865.0, got=(double)wrap.invoke(null,sample);
    System.out.printf(Locale.ROOT,"PROBE_RESULT {\"debug\":%b,\"farlands\":%b,\"input\":%.1f,\"wrapped\":%.1f,\"game_started\":false,\"terrain_measured\":false}%n",d,f,sample,got);
  }
}
