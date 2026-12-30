package macondo.client.people;

import java.util.Arrays;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import macondo.Macondo;
import macondo.client.mesh.Models;
import macondo.people.Look;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.data.AtlasIds;
import net.minecraft.resources.Identifier;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** The quads of one look, sorted by the part of the body they move with. All pictures lie in the block atlas. Built once and shared by everybody who looks like this. */
final class Figure {
	static final int HEAD = 0, BODY = 1, RIGHT_ARM = 2, LEFT_ARM = 3, RIGHT_LEG = 4, LEFT_LEG = 5, CAPE = 6, PARTS = 7;
	private static final int ROOM = 512;
	int n;
	/** 12 numbers a quad in blocks, in the space of its part (y down, the face looks to -z); 8 in the atlas; 3. */
	float[] pos = new float[ROOM * 12], uv = new float[ROOM * 8], normal = new float[ROOM * 3];
	byte[] part = new byte[ROOM], glow = new byte[ROOM]; int[] rgb = new int[ROOM]; boolean[] lid = new boolean[ROOM];

	private record Key(String skin, boolean slim, String hat, String hand, String cape, String coat) {}
	private static final Map<Key, Figure> ALL = new ConcurrentHashMap<>();
	private static volatile float[] atlas;

	/** May be asked from the threads that build the terrain. */
	static Figure of(Look l) {
		if (atlas != Models.sprites) { ALL.clear(); atlas = Models.sprites; }
		return ALL.computeIfAbsent(new Key(l.skin(), l.slim(), l.hat(), l.hand(), l.cape(), l.coat()), k -> new Figure(l));
	}

	private static TextureAtlasSprite sprite(String name) { return Minecraft.getInstance().getAtlasManager().getAtlasOrThrow(AtlasIds.BLOCKS).getSprite(Macondo.id(name)); }

	private Figure(Look l) {
		TextureAtlasSprite s = sprite("entity/people/" + l.skin()); int aw = l.slim() ? 3 : 4;
		limb(s, HEAD, 0, 0, 32, 0, -4, -8, -4, 4, 0, 4, .5F); limb(s, BODY, 16, 16, 16, 32, -4, 0, -2, 4, 12, 2, .25F);
		limb(s, RIGHT_ARM, 40, 16, 40, 32, 1 - aw, -2, -2, 1, 10, 2, .25F); limb(s, LEFT_ARM, 32, 48, 48, 48, -1, -2, -2, aw - 1, 10, 2, .25F);
		limb(s, RIGHT_LEG, 0, 16, 0, 32, -2, 0, -2, 2, 12, 2, .25F); limb(s, LEFT_LEG, 16, 48, 0, 48, -2, 0, -2, 2, 12, 2, .25F);
		int from = n; float e = .03F; face(s, HEAD, new float[] {-4, -8, -4 - e, -4, 0, -4 - e, 4, 0, -4 - e, 4, -8, -4 - e}, 0, 0, 8, 8, 64, 64, 0, 0, -1, false, 0xFFFFFF); for (int i = from; i < n; i++) lid[i] = true;
		if (!l.cape().isEmpty()) box(sprite("entity/people/" + l.cape()), CAPE, 0, 0, -5, 0, -1, 5, 16, 0, 0, 64, 32, false, 0xFFFFFF);
		if (!l.coat().isEmpty()) coat(Integer.parseInt(l.coat(), 16));
		if (l.hat().startsWith("#")) { int c = Integer.parseInt(l.hat().substring(1), 16); worn("humanoid", c, HEAD, 0, 0, -4, -8, -4, 4, 0, 4, 1, false); worn("humanoid", c, HEAD, 32, 0, -4, -8, -4, 4, 0, 4, 1.5F, false); }
		else if (!l.hat().isEmpty()) thing(l.hat() + "@head", HEAD, new Matrix4f().translate(0, -.25F, 0).rotateY((float) Math.PI).scale(.625F, -.625F, -.625F));
		if (!l.hand().isEmpty() && !l.hand().equals("aim")) thing(l.hand() + "@thirdperson_righthand", RIGHT_ARM, new Matrix4f().translate(l.slim() ? .5F / 16 : 0, 0, 0).rotateX((float) -Math.PI / 2).rotateY((float) Math.PI).translate(1 / 16F, .125F, -.625F));
		pos = Arrays.copyOf(pos, n * 12); uv = Arrays.copyOf(uv, n * 8); normal = Arrays.copyOf(normal, n * 3); part = Arrays.copyOf(part, n); glow = Arrays.copyOf(glow, n); rgb = Arrays.copyOf(rgb, n); lid = Arrays.copyOf(lid, n);
	}

	/** An oilskin suit: the game's leather clothes in one colour, black boots. */
	private void coat(int c) {
		worn("humanoid", c, BODY, 16, 16, -4, 0, -2, 4, 12, 2, 1, false); worn("humanoid", c, RIGHT_ARM, 40, 16, -3, -2, -2, 1, 10, 2, 1, false); worn("humanoid", c, LEFT_ARM, 40, 16, -1, -2, -2, 3, 10, 2, 1, true);
		worn("humanoid_leggings", c, BODY, 16, 16, -4, 0, -2, 4, 12, 2, .5F, false); worn("humanoid_leggings", c, RIGHT_LEG, 0, 16, -2, 0, -2, 2, 12, 2, .4F, false); worn("humanoid_leggings", c, LEFT_LEG, 0, 16, -2, 0, -2, 2, 12, 2, .4F, true);
		worn("humanoid", 0x20261C, RIGHT_LEG, 0, 16, -2, 0, -2, 2, 12, 2, .9F, false); worn("humanoid", 0x20261C, LEFT_LEG, 0, 16, -2, 0, -2, 2, 12, 2, .9F, true);
	}

	private void worn(String layer, int c, int p, int u, int v, float x0, float y0, float z0, float x1, float y1, float z1, float grow, boolean mirror) {
		box(sprite("coat/" + layer + "_leather"), p, u, v, x0, y0, z0, x1, y1, z1, grow, 64, 32, mirror, c); box(sprite("coat/" + layer + "_leather_overlay"), p, u, v, x0, y0, z0, x1, y1, z1, grow + .01F, 64, 32, mirror, 0xFFFFFF);
	}

	private void limb(TextureAtlasSprite s, int p, int u, int v, int u2, int v2, float x0, float y0, float z0, float x1, float y1, float z1, float grow) { box(s, p, u, v, x0, y0, z0, x1, y1, z1, 0, 64, 64, false, 0xFFFFFF); box(s, p, u2, v2, x0, y0, z0, x1, y1, z1, grow, 64, 64, false, 0xFFFFFF); }

	/** One box of the game's figures; (u, v): its corner on a picture of tw x th pixels. */
	private void box(TextureAtlasSprite s, int p, int u, int v, float x0, float y0, float z0, float x1, float y1, float z1, float grow, int tw, int th, boolean mirror, int c) {
		int w = Math.round(x1 - x0), h = Math.round(y1 - y0), d = Math.round(z1 - z0); if (mirror) { float t = -x0; x0 = -x1; x1 = t; }
		x0 -= grow; y0 -= grow; z0 -= grow; x1 += grow; y1 += grow; z1 += grow;
		face(s, p, new float[] {x0, y0, z0, x0, y1, z0, x1, y1, z0, x1, y0, z0}, u + d, v + d, w, h, tw, th, 0, 0, -1, mirror, c); face(s, p, new float[] {x1, y0, z1, x1, y1, z1, x0, y1, z1, x0, y0, z1}, u + 2 * d + w, v + d, w, h, tw, th, 0, 0, 1, mirror, c);
		face(s, p, new float[] {x0, y0, z1, x0, y1, z1, x0, y1, z0, x0, y0, z0}, u, v + d, d, h, tw, th, -1, 0, 0, mirror, c); face(s, p, new float[] {x1, y0, z0, x1, y1, z0, x1, y1, z1, x1, y0, z1}, u + d + w, v + d, d, h, tw, th, 1, 0, 0, mirror, c);
		face(s, p, new float[] {x0, y0, z1, x0, y0, z0, x1, y0, z0, x1, y0, z1}, u + d, v, w, d, tw, th, 0, -1, 0, mirror, c); face(s, p, new float[] {x0, y1, z1, x0, y1, z0, x1, y1, z0, x1, y1, z1}, u + d + w, v, w, d, tw, th, 0, 1, 0, mirror, c);          // these corners run the other way round
	}

	/** Corners top left, bottom left, bottom right, top right, in pixels; nothing if that part of the picture is empty. */
	private void face(TextureAtlasSprite s, int p, float[] c, int u, int v, int w, int h, int tw, int th, float nx, float ny, float nz, boolean mirror, int colour) {
		int k = s.contents().width() / tw; boolean seen = false; for (int y = v * k; y < (v + h) * k && !seen; y++) for (int x = u * k; x < (u + w) * k && !seen; x++) seen = !s.contents().isTransparent(0, x, y);
		if (!seen) return;
		float a = u + .02F, b = v + .02F, e = u + w - .02F, f = v + h - .02F, ku = (s.getU1() - s.getU0()) / tw, kv = (s.getV1() - s.getV0()) / th; float[] t = {a, b, a, f, e, f, e, b};
		for (int i = 0; i < 4; i++) { int j = mirror != ny > 0 ? 3 - i : i, o = n * 12 + i * 3; pos[o] = c[j * 3] / (mirror ? -16 : 16); pos[o + 1] = c[j * 3 + 1] / 16; pos[o + 2] = c[j * 3 + 2] / 16; uv[n * 8 + i * 2] = s.getU0() + t[j * 2] * ku; uv[n * 8 + i * 2 + 1] = s.getV0() + t[j * 2 + 1] * kv; }
		normal[n * 3] = mirror ? -nx : nx; normal[n * 3 + 1] = ny; normal[n * 3 + 2] = nz; part[n] = (byte) p; rgb[n++] = colour;
	}

	/** A hat or a tool out of models.bin. */
	private void thing(String name, int p, Matrix4f m) {
		Models.Model q = Models.get(name); if (q == null) return; float[] sp = Models.sprites; Vector3f v = new Vector3f();
		for (int i = 0; i < q.n; i++, n++) {
			int k = q.sprite[i] * 4; for (int c = 0; c < 4; c++) { m.transformPosition(v.set(q.pos[i * 12 + c * 3], q.pos[i * 12 + c * 3 + 1], q.pos[i * 12 + c * 3 + 2])); pos[n * 12 + c * 3] = v.x; pos[n * 12 + c * 3 + 1] = v.y; pos[n * 12 + c * 3 + 2] = v.z; uv[n * 8 + c * 2] = sp[k] + sp[k + 2] * q.uv[i * 8 + c * 2]; uv[n * 8 + c * 2 + 1] = sp[k + 1] + sp[k + 3] * q.uv[i * 8 + c * 2 + 1]; }
			m.transformDirection(v.set(q.normal[i * 3], q.normal[i * 3 + 1], q.normal[i * 3 + 2])).normalize(); normal[n * 3] = v.x; normal[n * 3 + 1] = v.y; normal[n * 3 + 2] = v.z; part[n] = (byte) p; glow[n] = q.glow[i]; rgb[n] = q.tint[i] >= 16 ? q.tint[i] - 16 : 0xFFFFFF;
		}
	}
}
