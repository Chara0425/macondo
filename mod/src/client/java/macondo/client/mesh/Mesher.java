package macondo.client.mesh;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.VertexConsumer;
import it.unimi.dsi.fastutil.longs.Long2ObjectMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectMaps;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.List;
import java.util.concurrent.ConcurrentHashMap;
import macondo.thing.Piece;
import macondo.thing.Thing;
import macondo.thing.ThingBlockEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BiomeColors;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.phys.Vec3;

/** Draws things into the terrain while the game builds a 16-block section of it. Runs on the game's builder threads, one Mesher each. */
public final class Mesher {
	/** Gives the buffer of a layer in the section being built. */
	public interface Layers { BufferBuilder get(ChunkSectionLayer l); }

	/** Something that is no block but should be drawn into the terrain (a person standing still). */
	public interface Guest { void draw(Mesher m); }
	/** Cell -> its guests. Replace the whole map, never change it: builder threads read it. The cell must hold a visible block, best the ground under the guest; after a change call LevelRenderer.setSectionDirty for its section. */
	public static volatile Long2ObjectMap<List<Guest>> guests = Long2ObjectMaps.emptyMap();

	private static final ThreadLocal<Mesher> MINE = ThreadLocal.withInitial(Mesher::new);
	public static Mesher get() { return MINE.get(); }

	// ---------------------------------------------------------------- near and far
	private static final int[] RING = {28, 56, 112};                             // blocks from the eye where a section changes its amount of detail
	/** Section -> its ring when it was built, and (bits) the rings at which it has something to lose. */
	private static final ConcurrentHashMap<Long, int[]> BUILT = new ConcurrentHashMap<>();
	private static volatile Vec3 eye = Vec3.ZERO;

	private static double distance(int x, int y, int z) {
		double a = Math.max(0, Math.abs(eye.x - x * 16 - 8) - 8), b = Math.max(0, Math.abs(eye.y - y * 16 - 8) - 8), c = Math.max(0, Math.abs(eye.z - z * 16 - 8) - 8); return Math.sqrt(a * a + b * b + c * c);
	}

	private static int ring(double d, int was) {
		int r = 0; for (int i = 0; i < RING.length; i++) if (d > RING[i] + (was > i ? -4 : 4)) r = i + 1;
		return r;
	}

	/** Up to which ring something of this size is worth drawing. */
	private static int reach(float size, boolean indoors) {
		if (indoors) return size < .35f ? 0 : size < 2.5f ? 1 : 2;
		return size < .2f ? 0 : size < .6f ? 1 : size < 2 ? 2 : 3;
	}

	public static void tick(Minecraft mc) {
		if (mc.level == null) { BUILT.clear(); return; }
		eye = mc.gameRenderer.getMainCamera().position();
		BUILT.forEach((k, v) -> {
			int x = SectionPos.x(k), y = SectionPos.y(k), z = SectionPos.z(k), now = ring(distance(x, y, z), v[0]); if (now == v[0] || v[1] == 0) return;
			int lost = 0; for (int i = Math.min(now, v[0]); i < Math.max(now, v[0]); i++) lost |= 1 << i;
			boolean redraw = (v[1] & lost) != 0; v[0] = now; if (redraw) mc.levelRenderer.setSectionDirty(x, y, z);
		});
	}

	public static void forget() { BUILT.clear(); }

	// ---------------------------------------------------------------- one section
	/** Does OptiFine draw with shaders? They turn painted beams of light into solid bars, and make light of their own. */
	private static final MethodHandle SHADERS = shaders(); private boolean shaders;
	private static MethodHandle shaders() { try { return MethodHandles.publicLookup().findStatic(Class.forName("net.optifine.Config"), "isShaders", MethodType.methodType(boolean.class)); } catch (ReflectiveOperationException e) { return null; } }
	private static boolean shading() { try { return SHADERS != null && (boolean) SHADERS.invokeExact(); } catch (Throwable e) { throw new IllegalStateException(e); } }

	private final Lights lights = new Lights(); private final float[] shade = new float[6]; private final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
	private Object section; private int sx, sy, sz, ring; private int[] built; private BlockAndTintGetter level; private Layers layers;
	private float gx, gy, gz;                                                    // where the section's corner lies in the solid layers' buffers (not 0 when several sections share one)

	/** map: the game's list of layers, a new one for every section. */
	public void begin(Object map, Layers layers) { if (section != map) { section = map; level = null; } this.layers = layers; }

	/** at: a cell of the section; (tx, ty, tz): where the game would draw that cell. */
	public void enter(BlockAndTintGetter level, BlockPos at, float tx, float ty, float tz) {
		if (this.level != null) return;
		this.level = level; shaders = shading(); sx = at.getX() & ~15; sy = at.getY() & ~15; sz = at.getZ() & ~15; gx = tx - (at.getX() & 15); gy = ty - (at.getY() & 15); gz = tz - (at.getZ() & 15); lights.start(level, sx, sy, sz);
		for (Direction d : Direction.values()) shade[d.get3DDataValue()] = level.getShade(d, true);
		long k = SectionPos.asLong(sx >> 4, sy >> 4, sz >> 4); int[] v = BUILT.get(k); ring = ring(distance(sx >> 4, sy >> 4, sz >> 4), v == null ? 0 : v[0]); built = new int[] {ring, 0}; BUILT.put(k, built);
	}

	public void things(ThingBlockEntity e) {
		BlockPos p = e.getBlockPos(); boolean glass = false;
		for (Thing t : e.things()) for (Piece q : t.pieces()) { Models.Model m = Models.get(q.model()); if (m == null) continue; if (visible(m, q.at(), t.is(Thing.INDOORS))) { if (m.solid) draw(m, q.at(), q.light(), p, false, t.is(Thing.SHARED)); glass |= m.glass; } }
		if (glass) for (Thing t : e.things()) for (Piece q : t.pieces()) { Models.Model m = Models.get(q.model()); if (m != null && m.glass && visible(m, q.at(), t.is(Thing.INDOORS))) draw(m, q.at(), q.light(), p, true, t.is(Thing.SHARED)); }
	}

	public void visit(BlockPos p) { List<Guest> l = guests.get(p.asLong()); if (l != null) for (Guest g : l) g.draw(this); }

	/** World coordinates of the section's corner; everything drawn is relative to it. */
	public int originX() { return sx; }
	public int originY() { return sy; }
	public int originZ() { return sz; }
	/** Blocks from the eye, roughly: 0 within 28, 1 within 56, 2 within 112, 3 beyond. Asking makes the section be built again when that changes. */
	public int ring() { built[1] = 7; return ring; }

	/** Light from the sky at a place in the world, less than 0 inside walls. */
	public float sky(double x, double y, double z) { lights.sample(x, y, z); return lights.sky; }

	/** How much of the cells round a point just before a flat wall is open: there the game darkens nothing. */
	public static final float LEVEL = .62f;

	private final float[] qx = new float[4], qy = new float[4], qz = new float[4];

	/** One face of a guest, lit like everything else. p: four corners x y z relative to the section, counter-clockwise seen from outside; uv: four pairs in the block atlas; (ux, uy, uz): unit normal; rgb: colour laid over the picture. */
	public void quad(float[] p, float[] uv, float ux, float uy, float uz, int rgb, int glow) {
		VertexConsumer out = layers.get(ChunkSectionLayer.CUTOUT); float mx = 0, my = 0, mz = 0;
		for (int i = 0; i < 4; i++) { mx += qx[i] = p[i * 3]; my += qy[i] = p[i * 3 + 1]; mz += qz[i] = p[i * 3 + 2]; }
		mx /= 4; my /= 4; mz /= 4; if (hidden(qx, qy, qz, mx, my, mz, ux, uy, uz)) return;
		float sh = ux * ux * shade[ux > 0 ? 5 : 4] + uy * uy * shade[uy > 0 ? 1 : 0] + uz * uz * shade[uz > 0 ? 3 : 2];
		for (int i = 0; i < 4; i++) corner(out, qx[i], qy[i], qz[i], gx, gy, gz, mx, my, mz, ux, uy, uz, uv[i * 2], uv[i * 2 + 1], rgb, sh, glow, false);
	}

	private void corner(VertexConsumer out, float x, float y, float z, float bx, float by, float bz, float mx, float my, float mz, float ux, float uy, float uz, float u, float v, int rgb, float sh, int glow, boolean flat) {
		lights.sample(sx + (double) x + ux * .12, sy + (double) y + uy * .12, sz + (double) z + uz * .12);
		if (lights.open <= 0) lights.sample(sx + (double) mx + ux * .3, sy + (double) my + uy * .3, sz + (double) mz + uz * .3);
		float ao = glow > 0 || flat ? 1 : 1 - .38f * (1 - Math.min(1, lights.open / LEVEL)), s = sh * ao; int bl = Math.round(Math.max(Math.max(lights.block, glow), 0) * 16), sl = Math.round(Math.max(lights.sky, 0) * 16);
		int col = 0xFF000000 | (int) ((rgb >> 16 & 255) * s) << 16 | (int) ((rgb >> 8 & 255) * s) << 8 | (int) ((rgb & 255) * s);
		out.addVertex(x + bx, y + by, z + bz, col, u, v, OverlayTexture.NO_OVERLAY, Math.min(bl, 240) | Math.min(sl, 240) << 16, ux, uy, uz);
	}

	private boolean visible(Models.Model m, float[] a, boolean indoors) {
		float s = 0; for (int i = 0; i < 3; i++) s = Math.max(s, (float) Math.sqrt(a[i] * a[i] + a[4 + i] * a[4 + i] + a[8 + i] * a[8 + i])); int r = reach(m.size() * s, indoors); if (r < RING.length) built[1] |= 1 << r; return ring <= r;
	}

	/** Puts the quads of m, moved by the 3x4 matrix a from the cell p, into the terrain. */
	public void draw(Models.Model m, float[] a, int light, BlockPos p, boolean glass, boolean shared) {
		VertexConsumer out = layers.get(glass ? ChunkSectionLayer.TRANSLUCENT : ChunkSectionLayer.CUTOUT); float[] sp = Models.sprites; if (sp.length == 0) return;
		float a0 = a[0], a1 = a[1], a2 = a[2], a4 = a[4], a5 = a[5], a6 = a[6], a8 = a[8], a9 = a[9], a10 = a[10];
		// normals go by the cofactors, which also tell whether the matrix mirrors
		float c0 = a5 * a10 - a6 * a9, c1 = a6 * a8 - a4 * a10, c2 = a4 * a9 - a5 * a8, c4 = a2 * a9 - a1 * a10, c5 = a0 * a10 - a2 * a8, c6 = a1 * a8 - a0 * a9, c8 = a1 * a6 - a2 * a5, c9 = a2 * a4 - a0 * a6, c10 = a0 * a5 - a1 * a4;
		boolean mirror = a0 * c0 + a1 * c1 + a2 * c2 < 0; double wx = p.getX() + (double) a[3], wy = p.getY() + (double) a[7], wz = p.getZ() + (double) a[11];
		float[] x = new float[4], y = new float[4], z = new float[4]; float bx = glass ? 0 : gx, by = glass ? 0 : gy, bz = glass ? 0 : gz; float ex = (float) (wx - sx), ey = (float) (wy - sy), ez = (float) (wz - sz);
		for (int q = 0; q < m.n; q++) {
			if ((m.flags[q] & Models.GLASS) != 0 != glass || shaders && (m.flags[q] & Models.BEAM) != 0) continue;
			float nx = m.normal[q * 3], ny = m.normal[q * 3 + 1], nz = m.normal[q * 3 + 2], ux = c0 * nx + c1 * ny + c2 * nz, uy = c4 * nx + c5 * ny + c6 * nz, uz = c8 * nx + c9 * ny + c10 * nz, len = (float) Math.sqrt(ux * ux + uy * uy + uz * uz); if (len < 1e-12f) continue;
			if (mirror) len = -len; ux /= len; uy /= len; uz /= len; float mx = 0, my = 0, mz = 0;
			for (int i = 0; i < 4; i++) { int o = q * 12 + i * 3; float X = m.pos[o], Y = m.pos[o + 1], Z = m.pos[o + 2]; mx += x[i] = a0 * X + a1 * Y + a2 * Z + ex; my += y[i] = a4 * X + a5 * Y + a6 * Z + ey; mz += z[i] = a8 * X + a9 * Y + a10 * Z + ez; }
			mx /= 4; my /= 4; mz /= 4;
			if (shared && (mx < 0 || my < 0 || mz < 0 || mx >= 16 || my >= 16 || mz >= 16)) continue;
			if (hidden(x, y, z, mx, my, mz, ux, uy, uz)) continue;
			// shaders make a burnt-out lamp of glass that shines in full
			boolean flat = (m.flags[q] & Models.SHADELESS) != 0; int k = m.sprite[q] * 4, glow = Math.max(light, m.glow[q]); if (shaders && glass) glow = Math.min(glow, 9); float sh = flat ? 1 : ux * ux * shade[ux > 0 ? 5 : 4] + uy * uy * shade[uy > 0 ? 1 : 0] + uz * uz * shade[uz > 0 ? 3 : 2];
			int tint = m.tint[q], rgb = 0xFFFFFF; if (tint != 0) { pos.set(sx + (int) Math.floor(mx), sy + (int) Math.floor(my), sz + (int) Math.floor(mz)); rgb = tint >= 16 ? tint - 16 : tint == 1 ? BiomeColors.getAverageGrassColor(level, pos) : tint == 3 ? BiomeColors.getAverageWaterColor(level, pos) : BiomeColors.getAverageFoliageColor(level, pos); }
			int down = 1, across = 1; if (glow < 15) { down = cells(x, y, z, 0, 1); across = cells(x, y, z, 0, 3); if (down * across > 1) { built[1] |= 2; if (ring > 1) down = across = 1; } }
			if (down * across == 1) { for (int j = 0; j < 4; j++) { int i = mirror ? 3 - j : j; corner(out, x[i], y[i], z[i], bx, by, bz, mx, my, mz, ux, uy, uz, sp[k] + sp[k + 2] * m.uv[q * 8 + i * 2], sp[k + 1] + sp[k + 3] * m.uv[q * 8 + i * 2 + 1], rgb, sh, glow, flat); } continue; }
			for (int r = 0; r < down; r++) for (int c = 0; c < across; c++) {           // a wall in one piece: every block of it has its own light
				float cx = 0, cy = 0, cz = 0; for (int i = 0; i < 4; i++) { float t = (r + DOWN[i]) / (float) down, s = (c + ACROSS[i]) / (float) across; cx += px[i] = blend(x, 1, 0, s, t); cy += py[i] = blend(y, 1, 0, s, t); cz += pz[i] = blend(z, 1, 0, s, t); pu[i] = blend(m.uv, 2, q * 8, s, t); pv[i] = blend(m.uv, 2, q * 8 + 1, s, t); }
				for (int j = 0; j < 4; j++) { int i = mirror ? 3 - j : j; corner(out, px[i], py[i], pz[i], bx, by, bz, cx / 4, cy / 4, cz / 4, ux, uy, uz, sp[k] + sp[k + 2] * pu[i], sp[k + 1] + sp[k + 3] * pv[i], rgb, sh, glow, flat); }
			}
		}
	}

	private static final int[] DOWN = {0, 1, 1, 0}, ACROSS = {0, 0, 1, 1};           // corners: top left, bottom left, bottom right, top right
	private final float[] px = new float[4], py = new float[4], pz = new float[4], pu = new float[4], pv = new float[4];

	/** Into how many pieces of about a block an edge of a face is cut. */
	private static int cells(float[] x, float[] y, float[] z, int a, int b) { float dx = x[b] - x[a], dy = y[b] - y[a], dz = z[b] - z[a], l = (float) Math.sqrt(dx * dx + dy * dy + dz * dz); return l < 1.5f ? 1 : Math.min(32, Math.round(l)); }

	/** A value between the four corners: s from left to right, t from top to bottom. */
	private static float blend(float[] v, int step, int at, float s, float t) { return (1 - s) * ((1 - t) * v[at] + t * v[at + step]) + s * ((1 - t) * v[at + 3 * step] + t * v[at + 2 * step]); }

	/** Lies the face wholly against or inside walls? */
	private boolean hidden(float[] x, float[] y, float[] z, float mx, float my, float mz, float ux, float uy, float uz) {
		double e = .004, ox = sx + ux * e, oy = sy + uy * e, oz = sz + uz * e; if (!lights.wall(ox + mx, oy + my, oz + mz)) return false;
		for (int i = 0; i < 4; i++) if (!lights.wall(ox + mx + (x[i] - mx) * .97, oy + my + (y[i] - my) * .97, oz + mz + (z[i] - mz) * .97)) return false;
		return true;
	}
}
