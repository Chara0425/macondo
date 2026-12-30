package macondo.client.map;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import macondo.client.mesh.Models;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Shapes of the mod drawn anew in every frame. All of them share one render type, so that everything that moves is one draw call. */
final class Quads {
	static final RenderType SHEET = RenderTypes.entityCutout(TextureAtlas.LOCATION_BLOCKS);

	/** Moves a corner of the shape before it is placed. */
	interface Bend { void at(Vector3f p); }

	/** Quads from..to of m, placed by a (relative to the entity), lit by light. */
	static void draw(PoseStack.Pose pose, VertexConsumer out, Models.Model m, int from, int to, Matrix4f a, int light, Bend bend) { draw(pose, out, m, from, to, a, light, bend, false, false); }

	/** airy: lit as if every side looked up, for thin things that let the light through; both: seen from behind as well. */
	static void draw(PoseStack.Pose pose, VertexConsumer out, Models.Model m, int from, int to, Matrix4f a, int light, Bend bend, boolean airy, boolean both) {
		float[] sp = Models.sprites; if (sp.length == 0) return;
		Matrix4f p = new Matrix4f(pose.pose()).mul(a), n = new Matrix4f(pose.normal()).mul(a); Vector3f v = new Vector3f(), u = new Vector3f(); boolean mirror = a.determinant3x3() < 0;
		for (int q = from; q < to; q++) {
			int k = m.sprite[q] * 4, l = m.glow[q] > 0 ? light & 0xFFFF0000 | Math.max(light & 0xFFFF, m.glow[q] << 4) : light; if (airy) pose.transformNormal(0, 1, 0, u); else n.transformDirection(u.set(m.normal[q * 3], m.normal[q * 3 + 1], m.normal[q * 3 + 2])).normalize();
			for (int c = 0; c < (both ? 8 : 4); c++) {
				int i = mirror == c < 4 ? 3 - (c & 3) : c & 3; v.set(m.pos[q * 12 + i * 3], m.pos[q * 12 + i * 3 + 1], m.pos[q * 12 + i * 3 + 2]); if (bend != null) bend.at(v); p.transformPosition(v);
				out.addVertex(v.x, v.y, v.z, -1, sp[k] + sp[k + 2] * m.uv[q * 8 + i * 2], sp[k + 1] + sp[k + 3] * m.uv[q * 8 + i * 2 + 1], OverlayTexture.NO_OVERLAY, l, u.x, u.y, u.z);
			}
		}
	}

	private Quads() {}
}
