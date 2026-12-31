package juno.farlands;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Render-tail hook only, no changes to login, GPU backend, world or gameplay. */
@Mixin(GameRenderer.class)
public abstract class GameRendererCaptureMixin {
    @Inject(method="render()V",at=@At("TAIL"))
    private void juno$nativeCaptureObserver(CallbackInfo ci) {NativeRenderObserver.onFrame((GameRenderer)(Object)this);}
}
