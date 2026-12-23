package film.mx; import net.minecraft.client.KeyMapping; import org.spongepowered.asm.mixin.Mixin; import org.spongepowered.asm.mixin.gen.*;
@Mixin(value=KeyMapping.class,remap=false) public interface MxKey { @Accessor("field_1661") int filmClicks(); @Accessor("field_1661") void filmClicks(int v); }
