package macondo.film.mixin;

import macondo.film.Film;
import net.minecraft.client.multiplayer.ClientLevel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The hour of the shot instead of the hour of the place. */
@Mixin(ClientLevel.ClientLevelData.class)
public class LevelDataMixin {
	@Inject(method = "getDayTime", at = @At("HEAD"), cancellable = true)
	private void film$hour(CallbackInfoReturnable<Long> ci) { if (Film.hour >= 0) ci.setReturnValue(24000 + (long) Film.hour); }

	@Inject(method = "getGameTime", at = @At("HEAD"), cancellable = true)
	private void film$age(CallbackInfoReturnable<Long> ci) { if (Film.age >= 0) ci.setReturnValue(Film.age()); }
}
