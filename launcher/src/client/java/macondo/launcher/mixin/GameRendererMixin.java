package macondo.launcher.mixin;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import macondo.launcher.Zoom;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(GameRenderer.class)
public class GameRendererMixin {
	@ModifyReturnValue(method = "getFov", at = @At("RETURN"))
	private float launcher$near(float angle) { return Zoom.of(angle); }
}
