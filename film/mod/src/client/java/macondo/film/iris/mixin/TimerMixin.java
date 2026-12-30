package macondo.film.iris.mixin;

import macondo.film.Film;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Leaves, water and clouds of the shaders go by the clock of the film. */
@Pseudo
@Mixin(targets = "net.irisshaders.iris.uniforms.SystemTimeUniforms$Timer", remap = false)
public class TimerMixin {
	@Shadow private float frameTimeCounter; @Shadow private float lastFrameTime;
	@Inject(method = "beginFrame", at = @At("TAIL"))
	private void film$clock(long now, CallbackInfo ci) { if (Film.on()) { frameTimeCounter = Film.seconds(); lastFrameTime = Film.stepSeconds(); } }
}
