package macondo.film.mixin;

import com.mojang.blaze3d.platform.Window;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(Window.class)
public interface WindowMaker {
	@Accessor("framebufferWidth") void macondo$width(int w);
	@Accessor("framebufferHeight") void macondo$height(int h);
}
