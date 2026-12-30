package macondo.client.mesh;

import java.io.DataInputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.GZIPInputStream;
import java.io.BufferedInputStream;
import net.minecraft.client.renderer.texture.SpriteContents;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.Identifier;

/** All shapes of the mod, written by the map's generator (modpack.py): plain quads whose pictures lie in the block atlas. */
public final class Models {
	/** FLAT: the front of a flat item, its back is the next quad; RIM: the edge between the two. */
	public static final int SHADELESS = 1, GLASS = 2, BEAM = 4, FLAT = 8, RIM = 16;

	/** pos: 12 numbers a quad; uv: 8 numbers a quad, 0..1 within the picture; normal: 3 a quad. */
	public static final class Model {
		public int n; public float[] pos, uv, normal; public short[] sprite; public byte[] flags, glow; public int[] tint; public float x0, y0, z0, x1, y1, z1; public boolean glass, solid;
		public float size() { return Math.max(x1 - x0, Math.max(y1 - y0, z1 - z0)); }
	}

	/** As they are in the file, and as they are drawn with the pictures in use. */
	private static final Map<String, Model> FILE = new HashMap<>(); private static volatile Map<String, Model> all = FILE;
	private static Identifier[] names;
	/** u0, v0, u1 - u0, v1 - v0 of every picture. */
	public static volatile float[] sprites = new float[0];

	public static Model get(String name) { return all.get(name); }

	public static void load() {
		try (DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(Models.class.getResourceAsStream("/assets/macondo/models.bin"), 1 << 16), 1 << 16))) {
			names = new Identifier[in.readInt()]; for (int i = 0; i < names.length; i++) names[i] = Identifier.parse(in.readUTF());
			int count = in.readInt();
			for (int k = 0; k < count; k++) {
				Model m = new Model(); String name = in.readUTF(); int n = m.n = in.readInt(); m.pos = new float[n * 12]; m.uv = new float[n * 8]; m.normal = new float[n * 3]; m.sprite = new short[n]; m.flags = new byte[n]; m.glow = new byte[n]; m.tint = new int[n];
				m.x0 = m.y0 = m.z0 = 1e9f; m.x1 = m.y1 = m.z1 = -1e9f;
				for (int q = 0; q < n; q++) {
					m.sprite[q] = in.readShort(); m.flags[q] = in.readByte(); m.glow[q] = in.readByte(); m.tint[q] = in.readInt(); if ((m.flags[q] & GLASS) != 0) m.glass = true; else m.solid = true;
					for (int i = 0; i < 3; i++) m.normal[q * 3 + i] = in.readFloat();
					for (int i = 0; i < 12; i++) m.pos[q * 12 + i] = in.readFloat();
					for (int i = 0; i < 8; i++) m.uv[q * 8 + i] = in.readFloat();
					for (int i = 0; i < 12; i += 3) { float x = m.pos[q * 12 + i], y = m.pos[q * 12 + i + 1], z = m.pos[q * 12 + i + 2]; m.x0 = Math.min(m.x0, x); m.x1 = Math.max(m.x1, x); m.y0 = Math.min(m.y0, y); m.y1 = Math.max(m.y1, y); m.z0 = Math.min(m.z0, z); m.z1 = Math.max(m.z1, z); }
				}
				FILE.put(name, m);
			}
		} catch (IOException e) { throw new IllegalStateException(e); }
	}

	/** Called whenever the block atlas has been put together anew. */
	public static void stitched(TextureAtlas atlas) {
		if (names == null) return; float[] s = new float[names.length * 4]; TextureAtlasSprite[] pictures = new TextureAtlasSprite[names.length];
		for (int i = 0; i < names.length; i++) { TextureAtlasSprite t = pictures[i] = atlas.getSprite(names[i]); s[i * 4] = t.getU0(); s[i * 4 + 1] = t.getV0(); s[i * 4 + 2] = t.getU1() - t.getU0(); s[i * 4 + 3] = t.getV1() - t.getV0(); }
		sprites = s; Map<String, Model> l = new HashMap<>(FILE); l.replaceAll((k, m) -> flat(m) ? rimmed(m, pictures) : m); all = l;
	}

	private static boolean flat(Model m) { for (byte f : m.flags) if ((f & FLAT) != 0) return true; return false; }

	/** A flat item is a plate with a rim as thick as itself: the rim is cut along the outline of the picture that is really shown, whatever pack it is from. */
	private static Model rimmed(Model m, TextureAtlasSprite[] pictures) {
		List<float[]> l = new ArrayList<>(); List<int[]> of = new ArrayList<>();                    // position and texture of every new face; {the plate it belongs to}
		for (int q = 0; q < m.n; q++) if ((m.flags[q] & FLAT) != 0) {
			SpriteContents t = pictures[m.sprite[q]].contents(); int w = t.width(), h = t.height();
			for (int side = 0; side < 4; side++) {                                        // up, down, left, right
				boolean level = side < 2; int dx = side == 2 ? -1 : side == 3 ? 1 : 0, dy = side == 0 ? -1 : side == 1 ? 1 : 0;
				for (int a = 0; a < (level ? h : w); a++) for (int b = 0, from = -1; b <= (level ? w : h); b++) {
					int x = level ? b : a, y = level ? a : b; boolean edge = x < w && y < h && !t.isTransparent(0, x, y) && (x + dx < 0 || y + dy < 0 || x + dx >= w || y + dy >= h || t.isTransparent(0, x + dx, y + dy));
					if (edge && from < 0) from = b; if (edge || from < 0) continue;
					float o = a + (side % 2 == 0 ? 0 : 1); float[] f = new float[20]; for (int i = 0; i < 4; i++) { float e = i == 0 || i == 3 ? from : b; boolean back = i > 1; at(m, back ? q + 1 : q, (level ? e : o) / w, (level ? o : e) / h, f, i * 3); float in = a + (back ? .2F : .8F); f[12 + i * 2] = (level ? e : in) / w; f[13 + i * 2] = (level ? in : e) / h; }
					l.add(f); of.add(new int[] {q, dx, dy}); from = -1;
				}
			}
		}
		int n = 0; for (int q = 0; q < m.n; q++) if ((m.flags[q] & RIM) == 0) n++; Model r = new Model(); r.n = n + l.size(); r.pos = new float[r.n * 12]; r.uv = new float[r.n * 8]; r.normal = new float[r.n * 3]; r.sprite = new short[r.n]; r.flags = new byte[r.n]; r.glow = new byte[r.n]; r.tint = new int[r.n];
		r.x0 = m.x0; r.y0 = m.y0; r.z0 = m.z0; r.x1 = m.x1; r.y1 = m.y1; r.z1 = m.z1; r.glass = m.glass; r.solid = m.solid; int k = 0;
		for (int q = 0; q < m.n; q++) if ((m.flags[q] & RIM) == 0) { System.arraycopy(m.pos, q * 12, r.pos, k * 12, 12); System.arraycopy(m.uv, q * 8, r.uv, k * 8, 8); System.arraycopy(m.normal, q * 3, r.normal, k * 3, 3); like(m, q, r, k++); }
		for (int i = 0; i < l.size(); i++, k++) {
			float[] f = l.get(i), a = new float[3], b = new float[3]; int[] p = of.get(i); int q = p[0]; at(m, q, .5F, .5F, a, 0); at(m, q, .5F + p[1], .5F + p[2], b, 0); float x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2], d = (float) Math.sqrt(x * x + y * y + z * z); x /= d; y /= d; z /= d;
			float ax = f[3] - f[0], ay = f[4] - f[1], az = f[5] - f[2], bx = f[9] - f[0], by = f[10] - f[1], bz = f[11] - f[2]; boolean round = (ay * bz - az * by) * x + (az * bx - ax * bz) * y + (ax * by - ay * bx) * z > 0;          // counter-clockwise from outside
			for (int c = 0; c < 4; c++) { int s = round ? c : 3 - c; System.arraycopy(f, s * 3, r.pos, k * 12 + c * 3, 3); System.arraycopy(f, 12 + s * 2, r.uv, k * 8 + c * 2, 2); } r.normal[k * 3] = x; r.normal[k * 3 + 1] = y; r.normal[k * 3 + 2] = z; like(m, q, r, k);
		}
		return r;
	}

	private static void like(Model m, int q, Model r, int k) { r.sprite[k] = m.sprite[q]; r.flags[k] = (byte) (m.flags[q] & ~FLAT); r.glow[k] = m.glow[q]; r.tint[k] = m.tint[q]; }

	/** The place on face q where the picture's point (u, v) lies. */
	private static void at(Model m, int q, float u, float v, float[] out, int o) {
		int p = q * 12, t = q * 8; float s = (u - m.uv[t]) / (m.uv[t + 6] - m.uv[t]), r = (v - m.uv[t + 1]) / (m.uv[t + 3] - m.uv[t + 1]); for (int i = 0; i < 3; i++) out[o + i] = m.pos[p + i] + s * (m.pos[p + 9 + i] - m.pos[p + i]) + r * (m.pos[p + 3 + i] - m.pos[p + i]);
	}

	private Models() {}
}
