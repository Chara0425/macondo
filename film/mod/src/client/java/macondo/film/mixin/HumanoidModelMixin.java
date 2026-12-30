package macondo.film.mixin;

import java.util.Map;
import macondo.film.Acted;
import macondo.film.Joints;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.Model;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The limbs of the maker of the map go where the acting has them, elbows and knees too; the whole figure leans about its feet. */
@Mixin(HumanoidModel.class)
public abstract class HumanoidModelMixin {
	@Shadow @Final public ModelPart head, body, rightArm, leftArm, rightLeg, leftLeg;
	@Unique private Joints[] film$joints;
	@Unique private static void film$turn(ModelPart p, double x, double y, double z) { p.xRot = (float) Math.toRadians(x); p.yRot = (float) Math.toRadians(y); p.zRot = (float) Math.toRadians(z); }

	@Inject(method = "setupAnim(Lnet/minecraft/client/renderer/entity/state/HumanoidRenderState;)V", at = @At("TAIL"))
	private void film$act(HumanoidRenderState s, CallbackInfo ci) {
		double[] r = s instanceof Acted a ? a.macondo$row() : null; ModelPart[] whole = {rightArm, leftArm, rightLeg, leftLeg};
		if (r == null) { if (film$joints != null) for (int i = 0; i < 4; i++) film$joints[i].show(whole[i], false); return; }
		film$turn(head, r[5], r[4], r[6]); film$turn(rightArm, r[9], r[10], r[11]); film$turn(leftArm, r[12], r[13], r[14]); film$turn(rightLeg, r[15], 0, r[17]); film$turn(leftLeg, r[16], 0, r[18]); film$turn(body, 0, 0, 0);
		ModelPart root = ((Model<?>) (Object) this).root(); double sy = r[22], c = Math.cos(Math.toRadians(r[7])), d = Math.sin(Math.toRadians(r[7])), e = Math.cos(Math.toRadians(r[8])), f = Math.sin(Math.toRadians(r[8]));
		film$turn(root, r[7], 0, r[8]); root.x = (float) (24 * sy * c * f); root.y = (float) (24 - 24 * sy * c * e); root.z = (float) (-24 * sy * d); root.yScale = (float) sy; root.xScale = root.zScale = (float) (1 / Math.sqrt(sy));
		if (rightArm.isEmpty()) return;                                                      // the model that only holds the cape
		if (film$joints == null) {
			film$joints = new Joints[] {new Joints(40, 16, 40, 32, -3, -2, false), new Joints(32, 48, 48, 48, -1, -2, false), new Joints(0, 16, 0, 32, -2, 0, true), new Joints(16, 48, 0, 48, -2, 0, true)};
			Map<String, ModelPart> m = ((ModelPartAccess) (Object) root).macondo$children(); for (int i = 0; i < 4; i++) m.put("film_" + i, film$joints[i].upper);
		}
		for (int i = 0; i < 4; i++) film$joints[i].like(whole[i], r[23 + i]);
	}
}
