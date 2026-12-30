package macondo.launcher.sodium;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.ByteBufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import it.unimi.dsi.fastutil.longs.Long2ObjectMap;
import java.util.List;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Function;
import macondo.client.mesh.Mesher;
import macondo.client.people.Crowd;
import macondo.thing.ThingBlockEntity;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.BlockAndTintGetter;

/** Puts the things and the people of the town into the terrain when Sodium builds it: the mod itself knows only the game's own builder and OptiFine's. */
public final class Through extends BufferBuilder {
	private VertexConsumer to;
	private Through() { super(new ByteBufferBuilder(256), VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK); }

	private static final ThreadLocal<Through[]> MINE = ThreadLocal.withInitial(() -> { Through[] t = new Through[ChunkSectionLayer.values().length]; for (int i = 0; i < t.length; i++) t[i] = new Through(); return t; });

	// ---------------------------------------------------------------- long things
	/** Sodium's corners reach only 8 blocks out of their section, a rail or the vault of the church is up to 39 long. Such a piece is drawn by every section it crosses, cut into strips of a block; each keeps the strips that lie in it. */
	private boolean cut; private int n; private final float[] c = new float[4 * 5], q = new float[4 * 5]; private final int[] rgb = new int[4], light = new int[4];
	public static void cut(boolean cut) { for (Through t : MINE.get()) t.cut = cut; }

	@Override public void addVertex(float x, float y, float z, int colour, float u, float v, int overlay, int lit, float nx, float ny, float nz) {
		if (!cut) { to.addVertex(x, y, z, colour, u, v, overlay, lit, nx, ny, nz); return; }
		int o = n * 5; c[o] = x; c[o + 1] = y; c[o + 2] = z; c[o + 3] = u; c[o + 4] = v; rgb[n] = colour; light[n] = lit; if (++n < 4) return;
		n = 0; int down = cells(1), across = cells(3);
		for (int r = 0; r < down; r++) for (int k = 0; k < across; k++) {
			for (int i = 0; i < 4; i++) { float t = (r + DOWN[i]) / (float) down, s = (k + ACROSS[i]) / (float) across; for (int j = 0; j < 5; j++) q[i * 5 + j] = (1 - s) * ((1 - t) * c[j] + t * c[5 + j]) + s * ((1 - t) * c[15 + j] + t * c[10 + j]); }
			if (!inside(0) || !inside(1) || !inside(2)) continue;
			for (int i = 0; i < 4; i++) { int w = down * across == 1 ? i : 0; to.addVertex(q[i * 5], q[i * 5 + 1], q[i * 5 + 2], rgb[w], q[i * 5 + 3], q[i * 5 + 4], overlay, light[w], nx, ny, nz); }
		}
	}

	private static final int[] DOWN = {0, 1, 1, 0}, ACROSS = {0, 0, 1, 1};
	private boolean inside(int axis) { float m = (q[axis] + q[5 + axis] + q[10 + axis] + q[15 + axis]) / 4; return m >= 0 && m < 16; }
	/** As Mesher cuts walls. It has cut these already, but for faces that shine by themselves: those are lit alike all over. */
	private int cells(int b) { float x = c[b * 5] - c[0], y = c[b * 5 + 1] - c[1], z = c[b * 5 + 2] - c[2], l = (float) Math.sqrt(x * x + y * y + z * z); return l < 1.5f ? 1 : Math.min(32, Math.round(l)); }

	// ---------------------------------------------------------------- one section
	/** A section, and which list of people it is being built from. */
	public record Section(BlockPos at, int asked) {}

	/** Section -> the list of people it was last built from, until it is on the screen. */
	private static final ConcurrentHashMap<Long, Integer> BUILT = new ConcurrentHashMap<>();

	public static void shown(long section) { Integer asked = BUILT.remove(section); if (asked != null) Crowd.built(section, asked); }

	public static void bake(List<?> sections, Function<ChunkSectionLayer, VertexConsumer> layers, BlockAndTintGetter level) {
		for (Object o : sections) if (o instanceof Section s) {
			Through[] mine = MINE.get(); Mesher t = Mesher.get(); BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(); Long2ObjectMap<?> guests = Mesher.guests;
			t.begin(s, l -> { Through b = mine[l.ordinal()]; b.to = layers.apply(l); return b; });
			for (int y = 0; y < 16; y++) for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) {
				p.set(s.at.getX() + x, s.at.getY() + y, s.at.getZ() + z); boolean guest = guests.containsKey(p.asLong()); ThingBlockEntity e = level.getBlockState(p).hasBlockEntity() && level.getBlockEntity(p) instanceof ThingBlockEntity q ? q : null; if (!guest && e == null) continue;
				BlockPos at = p.immutable(); t.enter(level, at, x, y, z); if (guest) t.visit(at); if (e != null) t.things(e);
			}
			BUILT.put(SectionPos.asLong(s.at), s.asked);
		}
	}
}
