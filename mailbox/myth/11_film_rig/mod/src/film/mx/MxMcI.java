package film.mx; import film.Cam; import net.minecraft.client.*; import org.spongepowered.asm.mixin.Mixin; import org.spongepowered.asm.mixin.injection.*; import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(value=Minecraft.class,remap=false) public class MxMcI {
 @Inject(method="method_1523(Z)V",at=@At("HEAD"),remap=false) private void f0(boolean b,CallbackInfo c){ Cam.frameStart((Minecraft)(Object)this); }
 @Inject(method="method_1574()V",at=@At("HEAD"),remap=false) private void f1(CallbackInfo c){ Cam.tick((Minecraft)(Object)this); } }
