package macondo.client.map;

import com.mojang.blaze3d.vertex.PoseStack;
import macondo.client.mesh.Models;
import macondo.map.Goldfish;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.CameraRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;

class GoldfishRenderer extends EntityRenderer<Goldfish, GoldfishRenderer.State> {
	static class State extends EntityRenderState { boolean taken; float yaw; }

	GoldfishRenderer(EntityRendererProvider.Context c) { super(c); }

	@Override public State createRenderState() { return new State(); }
	@Override protected int getBlockLightLevel(Goldfish e, BlockPos p) { return Math.max(12, super.getBlockLightLevel(e, p)); }
	@Override public void extractRenderState(Goldfish e, State s, float t) { super.extractRenderState(e, s, t); s.taken = e.taken(); s.yaw = e.getYRot(); }

	@Override public void submit(State s, PoseStack p, SubmitNodeCollector c, CameraRenderState cam) {
		Models.Model m = Models.get("goldfish"); if (s.taken || m == null) return;
		c.submitCustomGeometry(p, Quads.SHEET, (pose, out) -> Quads.draw(pose, out, m, 0, m.n, new Matrix4f().translation(0, .25F, 0).rotateY((180 - s.yaw) * Mth.DEG_TO_RAD).scale(.4F), s.lightCoords, null));
	}
}
