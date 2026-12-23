package film.mx; import net.minecraft.server.MinecraftServer; import org.spongepowered.asm.mixin.Mixin; import org.spongepowered.asm.mixin.gen.*;
@Mixin(value=MinecraftServer.class,remap=false) public interface MxServer { @Accessor("field_47139") long filmNext(); @Accessor("field_53718") boolean filmWait(); }
