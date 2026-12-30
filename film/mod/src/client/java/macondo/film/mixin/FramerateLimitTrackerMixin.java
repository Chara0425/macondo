package macondo.film.mixin;

import com.mojang.blaze3d.platform.FramerateLimitTracker;
import macondo.film.Film;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(FramerateLimitTracker.class)
public class FramerateLimitTrackerMixin {
	@Inject(method = "getFramerateLimit", at = @At("HEAD"), cancellable = true)
	private void film$limit(CallbackInfoReturnable<Integer> ci) { ci.setReturnValue(Film.limit()); }
}
