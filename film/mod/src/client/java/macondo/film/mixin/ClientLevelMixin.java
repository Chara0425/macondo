package macondo.film.mixin;

import macondo.film.Film;
import net.minecraft.client.multiplayer.ClientLevel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The server never goes quite as slowly as the film. When it sets the clock, whatever swims or flies by the clock would jump. */
@Mixin(ClientLevel.class)
public class ClientLevelMixin { @Inject(method = "setTimeFromServer", at = @At("HEAD"), cancellable = true) private void film$clock(CallbackInfo ci) { if (Film.rolling()) ci.cancel(); } }
