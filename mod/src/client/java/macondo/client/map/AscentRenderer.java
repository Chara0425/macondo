package macondo.client.map;

import com.mojang.blaze3d.vertex.PoseStack;
import macondo.Macondo;
import macondo.client.mesh.Models;
import macondo.map.Ascent;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import org.joml.Matrix4f;
import org.joml.Quaternionf;

/** Remedios among three sheets, rising all the time. */
class AscentRenderer extends EntityRenderer<Ascent, AscentRenderer.State> {
	static class State extends EntityRenderState { float up, time, grown; }
	/** The sheets: x y z beside her feet, direction, size. */
	private static final float[][] SHEETS = {{0, .83F, 0, 180, 1.25F}, {.5F, 3.44F, .7F, 60, .8F}, {-1, -.79F, .9F, -60, .62F}};
	private static final float SPEED = .035F;
	private static final RenderType SKIN = RenderTypes.entityCutoutNoCull(Macondo.id("textures/entity/remedios.png"));
	private final ModelPart her;

	AscentRenderer(EntityRendererProvider.Context c) {
		super(c); her = c.bakeLayer(ModelLayers.PLAYER_SLIM);
		her.getChild("head").xRot = -.42F; pose("right_arm", -.5F, .55F); pose("left_arm", -.15F, -.75F); pose("right_leg", .1F, .03F); pose("left_leg", -.14F, -.03F);
	}

	private void pose(String part, float x, float z) { ModelPart p = her.getChild(part); p.xRot = x; p.zRot = z; }

	@Override public State createRenderState() { return new State(); }
	@Override protected AABB getBoundingBoxForCulling(Ascent e) { return new AABB(e.getX() - 3, e.getY() - 2, e.getZ() - 3, e.getX() + 3, e.getY() + e.top() + 6, e.getZ() + 3); }

	@Override public void extractRenderState(Ascent e, State s, float t) {
		super.extractRenderState(e, s, t); s.time = e.level().getGameTime() % 1728000 + t; s.up = s.time * SPEED % e.top(); s.grown = Math.min(1, Math.min(.25F + s.up * .5F, (e.top() - s.up) * .25F)); s.lightCoords = s.lightCoords & 0xFFFF | 15 << 20;
	}

	@Override public void submit(State s, PoseStack p, SubmitNodeCollector c, CameraRenderState cam) {
		p.pushPose(); p.translate(.12F * Mth.sin(s.time * .021F), s.up, .12F * Mth.cos(s.time * .017F)); p.scale(s.grown, s.grown, s.grown);
		Models.Model m = Models.get("sheets_ascending");
		if (m != null) c.submitCustomGeometry(p, Quads.SHEET, (pose, out) -> {
			for (int i = 0; i < 3; i++) {
				float[] h = SHEETS[i]; float t = s.time * .13F + i * 2;
				Quads.draw(pose, out, m, 0, m.n, new Matrix4f().translation(h[0], h[1], h[2]).rotateY((180 - h[3] + 9 * Mth.sin(s.time * .03F + i)) * Mth.DEG_TO_RAD).rotateX(.08F * Mth.sin(s.time * .05F + i)).scale(h[4]), s.lightCoords, v -> v.z += .07F * Mth.sin(v.y * 3.2F - t) + .04F * Mth.sin(v.x * 2.5F + t * .7F), true, false);
			}
		});
		p.mulPose(new Quaternionf().rotateY((180 - 172) * Mth.DEG_TO_RAD + .1F * Mth.sin(s.time * .023F))); p.scale(-.9375F, -.9375F, .9375F); p.translate(0, -1.501F, 0);
		c.submitModelPart(her, p, SKIN, s.lightCoords, OverlayTexture.NO_OVERLAY, null); p.popPose();
	}
}
