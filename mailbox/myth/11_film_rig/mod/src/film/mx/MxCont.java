package film.mx; import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen; import org.spongepowered.asm.mixin.Mixin; import org.spongepowered.asm.mixin.gen.Accessor;
@Mixin(value=AbstractContainerScreen.class,remap=false) public interface MxCont { @Accessor("field_2776") int filmLeft(); @Accessor("field_2800") int filmTop(); }
