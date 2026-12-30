package macondo.film.mixin;

import macondo.client.people.Lively;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(targets = "macondo.client.people.Body", remap = false)
public class BodyMixin {
	@Inject(method = "pose", at = @At(value = "INVOKE", target = "Lmacondo/client/people/Posture;place(Lmacondo/people/Look;F)Lmacondo/client/people/Posture;"))
	private void film$lively(float part, long time, CallbackInfo ci) { Lively.play(this); }
}
