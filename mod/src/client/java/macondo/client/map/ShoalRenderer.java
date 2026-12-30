package macondo.client.map;

import com.mojang.blaze3d.vertex.PoseStack;
import macondo.client.mesh.Models;
import macondo.map.Shoal;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.CameraRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import org.joml.Matrix4f;

/** Every fish swims in a ring of its own and bends as it goes. */
class ShoalRenderer extends EntityRenderer<Shoal, ShoalRenderer.State> {
	static class State extends EntityRenderState { Shoal.Fish[] fish = {}; float[] at = new float[0]; int[] light = new int[0]; float time; }
	/** Blocks and degrees a tick. */
	private static final float SPEED = .032F, TURN = 1.6F;

	ShoalRenderer(EntityRendererProvider.Context c) { super(c); }

	@Override public State createRenderState() { return new State(); }
	@Override protected AABB getBoundingBoxForCulling(Shoal e) { return e.getBoundingBox().inflate(18, 5, 18); }

	@Override public void extractRenderState(Shoal e, State s, float t) {
		super.extractRenderState(e, s, t); s.fish = e.fish(); int n = s.fish.length; if (s.light.length != n) { s.light = new int[n]; s.at = new float[n * 4]; }
		s.time = e.level().getGameTime() % 72000 + t; float r = SPEED / (TURN * Mth.DEG_TO_RAD);
		for (int i = 0; i < n; i++) {
			Shoal.Fish f = s.fish[i]; float way = i % 2 == 0 ? 1 : -1, k = .8F + (i * 7 % 5) * .1F, h0 = f.yaw() * Mth.DEG_TO_RAD, h = h0 + way * TURN * k * s.time * Mth.DEG_TO_RAD; int o = i * 4;
			s.at[o] = f.x() + way * r * (Mth.cos(h) - Mth.cos(h0)); s.at[o + 1] = f.y() + .07F * Mth.sin(s.time * .05F + i * 2); s.at[o + 2] = f.z() + way * r * (Mth.sin(h) - Mth.sin(h0)); s.at[o + 3] = h; s.light[i] = LevelRenderer.getLightColor(e.level(), BlockPos.containing(e.getX() + s.at[o], e.getY() + s.at[o + 1], e.getZ() + s.at[o + 2]));
		}
	}

	@Override public void submit(State s, PoseStack p, SubmitNodeCollector c, CameraRenderState cam) {
		c.submitCustomGeometry(p, Quads.SHEET, (pose, out) -> {
			Matrix4f a = new Matrix4f();
			for (int i = 0; i < s.fish.length; i++) {
				Models.Model m = Models.get(s.fish[i].shape()); if (m == null) continue;
				int o = i * 4; float beat = s.time * .38F + i * 1.7F, z = s.fish[i].size(); a.translation(s.at[o], s.at[o + 1], s.at[o + 2]).rotateY(Mth.PI - s.at[o + 3] + .1F * Mth.sin(beat)).scale(z);
				Quads.draw(pose, out, m, 0, m.n, a, s.light[i], v -> { float q = v.z + .55F; v.x += .11F * q * q * Mth.sin(beat - q * 1.6F); });
			}
		});
	}
}
