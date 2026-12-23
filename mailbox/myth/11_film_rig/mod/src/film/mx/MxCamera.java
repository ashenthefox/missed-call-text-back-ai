package film.mx; import net.minecraft.client.Camera; import org.spongepowered.asm.mixin.Mixin; import org.spongepowered.asm.mixin.gen.*;
@Mixin(value=Camera.class,remap=false) public interface MxCamera { @Accessor("field_18719") void filmDet(boolean b); @Invoker("method_19327") void filmPos(double x,double y,double z); @Invoker("method_19325") void filmRot(float y,float x); }
