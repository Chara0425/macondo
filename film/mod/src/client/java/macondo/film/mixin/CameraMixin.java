package macondo.film.mixin;

import macondo.film.Film;
import net.minecraft.client.Camera;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(Camera.class)
public abstract class CameraMixin {
	@Shadow @Final private Quaternionf rotation;
	@Shadow @Final private Vector3f forwards, up, left;
	@Shadow protected abstract void setPosition(double x, double y, double z);
	@Shadow protected abstract void setRotation(float yaw, float pitch);

	@Inject(method = "setup", at = @At("RETURN"))
	private void film$place(Level l, Entity e, boolean third, boolean front, float t, CallbackInfo ci) {
		if (!Film.on()) return;
		double[] c = Film.at; setRotation((float) c[3], (float) c[4]); setPosition(c[0], c[1], c[2]);
		if (c[5] != 0) { rotation.rotateZ((float) Math.toRadians(c[5])); forwards.set(0, 0, -1).rotate(rotation); up.set(0, 1, 0).rotate(rotation); left.set(-1, 0, 0).rotate(rotation); }
		Film.shaderClock();
	}
}
