package film.mx; import film.Cam; import net.minecraft.client.*; import org.spongepowered.asm.mixin.Mixin; import org.spongepowered.asm.mixin.gen.*;
@Mixin(value=Minecraft.class,remap=false) public interface MxMc { @Accessor("field_1743") boolean filmNoRender(); @Accessor("field_1743") void filmNoRender(boolean v); }
