package juno.frameqa;
import net.minecraft.client.MouseHandler;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Exact active-window, grabbed-mouse branch in native onMove; no absolute position or keyboard capture. */
@Mixin(MouseHandler.class)
public abstract class AcceptedMouseMixin {
 @Inject(method="onMove(JDDDD)V",at=@At(value="FIELD",target="Lnet/minecraft/client/MouseHandler;accumulatedDY:D",opcode=181,ordinal=0,shift=At.Shift.AFTER),require=1)
 private void juno$relativeAccepted(long window,double x,double y,double dx,double dy,CallbackInfo ci){FrameInputObserver.accepted(dx,dy);}
}
