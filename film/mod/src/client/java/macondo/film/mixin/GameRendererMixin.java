package macondo.film.mixin;

import macondo.film.Film;
import net.minecraft.client.Camera;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(GameRenderer.class)
public class GameRendererMixin {
	@Inject(method = "getFov", at = @At("HEAD"), cancellable = true)
	private void film$lens(Camera c, float t, boolean setting, CallbackInfoReturnable<Float> ci) { if (Film.on() && setting) ci.setReturnValue(Film.lens); }
}
