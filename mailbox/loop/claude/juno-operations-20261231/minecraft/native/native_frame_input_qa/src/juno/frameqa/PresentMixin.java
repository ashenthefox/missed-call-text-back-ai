package juno.frameqa;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Observe only actual native GpuSurface.present() returning, not early renderFrame exits. */
@Mixin(Minecraft.class)
public abstract class PresentMixin {
 @Inject(method="renderFrame(Z)V",at=@At(value="INVOKE",target="Lcom/mojang/renderpearl/api/device/GpuSurface;present()V",shift=At.Shift.AFTER),require=1)
 private void juno$presentReturn(boolean tick,CallbackInfo ci){FrameInputObserver.present((Minecraft)(Object)this);}
}
