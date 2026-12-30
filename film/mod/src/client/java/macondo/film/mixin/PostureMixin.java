package macondo.film.mixin;

import macondo.film.Bent;
import macondo.people.Look;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Elbows and knees for the people of the town: four more parts, 7 to 10, that hang from the two arms and the two legs. */
@Mixin(targets = "macondo.client.people.Posture", remap = false)
public class PostureMixin implements Bent {
	@Shadow @Final @Mutable float[] m;
	@Unique private float[] macondo$bend;
	@Override public float[] macondo$bend() { return macondo$bend; }

	@Inject(method = "<init>", at = @At("TAIL"))
	private void film$more(CallbackInfo ci) { m = new float[11 * 12]; macondo$bend = new float[4]; }

	@Inject(method = "rest", at = @At("HEAD"))
	private void film$rest(Look l, float pitch, CallbackInfoReturnable<?> ci) { boolean sit = l.stance() == Look.Stance.SITTING, up = l.stance() == Look.Stance.STANDING; macondo$bend[0] = l.hand().isEmpty() ? up || sit ? .2F : 0 : l.hand().equals("aim") ? 0 : .55F; macondo$bend[1] = up || sit ? .2F : 0; macondo$bend[2] = macondo$bend[3] = sit ? .3F : 0; }

	@Inject(method = "place", at = @At("TAIL"))
	private void film$place(Look l, float yaw, CallbackInfoReturnable<?> ci) {
		for (int i = 0; i < 4; i++) {
			boolean leg = i > 1; float a = leg ? macondo$bend[i] : -macondo$bend[i], c = (float) Math.cos(a), s = (float) Math.sin(a), y = leg ? 6 / 16F : 4 / 16F, z = leg ? -2 / 16F : 2 / 16F, ty = y - (c * y - s * z), tz = z - (s * y + c * z);
			for (int k = 0; k < 3; k++) { int o = (2 + i) * 12 + k * 4, t = (7 + i) * 12 + k * 4; m[t] = m[o]; m[t + 1] = c * m[o + 1] + s * m[o + 2]; m[t + 2] = -s * m[o + 1] + c * m[o + 2]; m[t + 3] = m[o + 1] * ty + m[o + 2] * tz + m[o + 3]; }
		}
	}
}
