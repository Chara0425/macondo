package macondo.client.map;

import com.mojang.blaze3d.vertex.PoseStack;
import java.util.ArrayList;
import java.util.List;
import macondo.map.Gale;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.joml.Quaternionf;

/** Blocks, chairs and books in the wind. */
class GaleRenderer extends EntityRenderer<Gale, GaleRenderer.State> {
	static class State extends EntityRenderState { List<EndScene.Loose> pieces = List.of(); float part; }

	GaleRenderer(EntityRendererProvider.Context c) { super(c); }

	@Override public State createRenderState() { return new State(); }
	@Override public boolean shouldRender(Gale e, Frustum f, double x, double y, double z) { return true; }
	@Override public void extractRenderState(Gale e, State s, float t) { super.extractRenderState(e, s, t); s.pieces = new ArrayList<>(EndScene.flying()); s.part = t; }

	@Override public void submit(State s, PoseStack p, SubmitNodeCollector c, CameraRenderState cam) {
		for (EndScene.Loose q : s.pieces) if (q.block != null) {
			p.pushPose(); p.translate(Mth.lerp(s.part, q.ox, q.x) - s.x, Mth.lerp(s.part, q.oy, q.y) - s.y, Mth.lerp(s.part, q.oz, q.z) - s.z); p.mulPose(new Quaternionf().rotateAxis(Mth.lerp(s.part, q.oturn, q.turn), q.ax, q.ay, q.az)); p.translate(-.5F, -.5F, -.5F);
			c.submitBlock(p, q.block, q.light, OverlayTexture.NO_OVERLAY, 0); p.popPose();
		}
		c.submitCustomGeometry(p, Quads.SHEET, (pose, out) -> {
			for (EndScene.Loose q : s.pieces) if (q.model != null)
				Quads.draw(pose, out, q.model, 0, q.model.n, new Matrix4f().translation((float) (Mth.lerp(s.part, q.ox, q.x) - s.x), (float) (Mth.lerp(s.part, q.oy, q.y) - s.y), (float) (Mth.lerp(s.part, q.oz, q.z) - s.z)).rotate(Mth.lerp(s.part, q.oturn, q.turn), q.ax, q.ay, q.az).mul(q.at), q.light, null);
		});
	}
}
