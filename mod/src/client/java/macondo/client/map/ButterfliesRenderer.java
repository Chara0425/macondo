package macondo.client.map;

import com.mojang.blaze3d.vertex.PoseStack;
import macondo.client.mesh.Models;
import macondo.map.Butterflies;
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

/** The body and the open wings of the resting butterfly; the wings are turned about their hinges as they beat. */
class ButterfliesRenderer extends EntityRenderer<Butterflies, ButterfliesRenderer.State> {
	static class State extends EntityRenderState { int n; float[] at = new float[0]; int[] light = new int[0]; }
	/** Quads of the shape: the body comes first, the two wings last, each with its lower and its upper side; only the bright upper one is drawn, seen from both sides. */
	private static final int BODY = 16; private static final float HX = .019F, HY = -.311F, OPEN = .7854F;

	ButterfliesRenderer(EntityRendererProvider.Context c) { super(c); }

	@Override public State createRenderState() { return new State(); }
	@Override protected AABB getBoundingBoxForCulling(Butterflies e) { return e.getBoundingBox().inflate(e.radius() + 11); }

	@Override public void extractRenderState(Butterflies e, State s, float t) {
		super.extractRenderState(e, s, t); s.n = e.flies.length; if (s.at.length != s.n * 7) { s.at = new float[s.n * 7]; s.light = new int[s.n]; }
		for (int i = 0; i < s.n; i++) {
			Butterflies.Fly f = e.flies[i]; double x = Mth.lerp(t, f.ox, f.x), y = Mth.lerp(t, f.oy, f.y), z = Mth.lerp(t, f.oz, f.z); int o = i * 7;
			s.at[o] = (float) (x - s.x); s.at[o + 1] = (float) (y - s.y); s.at[o + 2] = (float) (z - s.z); s.at[o + 3] = Mth.rotLerp(t, f.oyaw, f.yaw); s.at[o + 4] = Mth.lerp(t, f.obeat, f.beat); s.at[o + 5] = f.size; s.at[o + 6] = (float) f.vy; s.light[i] = LevelRenderer.getLightColor(e.level(), BlockPos.containing(x, y, z));
		}
	}

	@Override public void submit(State s, PoseStack p, SubmitNodeCollector c, CameraRenderState cam) {
		Models.Model m = Models.get("butterfly_rest"); if (m == null || s.n == 0) return;
		c.submitCustomGeometry(p, Quads.SHEET, (pose, out) -> {
			Matrix4f a = new Matrix4f(), w = new Matrix4f();
			for (int i = 0; i < s.n; i++) {
				int o = i * 7; float turn = .55F + .72F * (float) Math.sin(s.at[o + 4]) - OPEN;                     // from a little below the body to almost closed above it
				a.translation(s.at[o], s.at[o + 1], s.at[o + 2]).rotateY((180 - s.at[o + 3]) * Mth.DEG_TO_RAD).rotateX(Mth.clamp(s.at[o + 6] * 4 + .15F, -.5F, .7F)).scale(s.at[o + 5]);
				Quads.draw(pose, out, m, 0, BODY, a, s.light[i], null);
				Quads.draw(pose, out, m, m.n - 3, m.n - 2, w.set(a).translate(-HX, HY, 0).rotateZ(-turn).translate(HX, -HY, 0), s.light[i], null, true, true);
				Quads.draw(pose, out, m, m.n - 1, m.n, w.set(a).translate(HX, HY, 0).rotateZ(turn).translate(-HX, -HY, 0), s.light[i], null, true, true);
			}
		});
	}
}
