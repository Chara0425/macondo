package macondo.film.mixin;

import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Arms and legs, and what is worn on them, in two halves; see PostureMixin. */
@Mixin(targets = "macondo.client.people.Figure", remap = false)
public abstract class FigureMixin {
	@Shadow private void face(TextureAtlasSprite s, int p, float[] c, int u, int v, int w, int h, int tw, int th, float nx, float ny, float nz, boolean mirror, int colour) {}

	@Inject(method = "box", at = @At("HEAD"), cancellable = true)
	private void film$halves(TextureAtlasSprite s, int p, int u, int v, float x0, float y0, float z0, float x1, float y1, float z1, float grow, int tw, int th, boolean mirror, int c, CallbackInfo ci) {
		if (p < 2 || p > 5 || Math.round(y1 - y0) != 12) return;
		ci.cancel(); int w = Math.round(x1 - x0), d = Math.round(z1 - z0); if (mirror) { float t = -x0; x0 = -x1; x1 = t; }
		float mid = (y0 + y1) / 2;
		for (int half = 0; half < 2; half++) {
			float g = grow - .02F * half, a = x0 - g, b = x1 + g, e = z0 - g, f = z1 + g, t = half == 0 ? y0 - g : mid, q = half == 0 ? mid : y1 + g; int part = p + 5 * half, r = v + d + 6 * half;
			face(s, part, new float[] {a, t, e, a, q, e, b, q, e, b, t, e}, u + d, r, w, 6, tw, th, 0, 0, -1, mirror, c); face(s, part, new float[] {b, t, f, b, q, f, a, q, f, a, t, f}, u + 2 * d + w, r, w, 6, tw, th, 0, 0, 1, mirror, c);
			face(s, part, new float[] {a, t, f, a, q, f, a, q, e, a, t, e}, u, r, d, 6, tw, th, -1, 0, 0, mirror, c); face(s, part, new float[] {b, t, e, b, q, e, b, q, f, b, t, f}, u + d + w, r, d, 6, tw, th, 1, 0, 0, mirror, c);
			if (half == 0) face(s, part, new float[] {a, t, f, a, t, e, b, t, e, b, t, f}, u + d, v, w, d, tw, th, 0, -1, 0, mirror, c); else face(s, part, new float[] {a, q, f, a, q, e, b, q, e, b, q, f}, u + d + w, v, w, d, tw, th, 0, 1, 0, mirror, c);
		}
	}

	/** What somebody holds goes with the lower half of the arm. */
	@ModifyArg(method = "<init>", at = @At(value = "INVOKE", target = "Lmacondo/client/people/Figure;thing(Ljava/lang/String;ILorg/joml/Matrix4f;)V", ordinal = 1), index = 1)
	private int film$hand(int p) { return 7; }
}
