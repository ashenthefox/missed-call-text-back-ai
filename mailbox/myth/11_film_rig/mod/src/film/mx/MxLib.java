package film.mx; import com.mojang.blaze3d.audio.Library; import film.Cam; import java.nio.IntBuffer; import java.util.OptionalLong; import org.lwjgl.system.MemoryStack; import org.spongepowered.asm.mixin.Mixin; import org.spongepowered.asm.mixin.injection.*; import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(value=Library.class,remap=false) public class MxLib {
 @Inject(method="method_20050",at=@At("HEAD"),cancellable=true,remap=false) private static void o(String s,CallbackInfoReturnable<OptionalLong> c){ c.setReturnValue(OptionalLong.of(Cam.open())); }
 @Inject(method="method_66510",at=@At("HEAD"),cancellable=true,remap=false) private void a(MemoryStack m,boolean h,CallbackInfoReturnable<IntBuffer> c){ IntBuffer b=m.callocInt(13); b.put(0x1007).put(44100).put(0x1990).put(0x1501).put(0x1991).put(0x1402).put(0x1992).put(0).put(6554).put(1).put(0); b.flip(); c.setReturnValue(b); }
 @Inject(method="method_19661",at=@At("TAIL"),remap=false) private void i(String s,boolean h,CallbackInfo c){ Cam.ready=true; }
 @Inject(method="method_19664",at=@At("HEAD"),remap=false) private void z(CallbackInfo c){ Cam.ready=false; } }
