package macondo.film.mixin;

import macondo.film.Film;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(Level.class)
public abstract class LevelMixin {
	@Shadow public abstract boolean isClientSide();

	@Inject(method = "getRainLevel", at = @At("HEAD"), cancellable = true)
	private void film$rain(float t, CallbackInfoReturnable<Float> ci) { if (Film.rain >= 0 && isClientSide()) ci.setReturnValue(Film.rain); }
}
