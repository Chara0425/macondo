package macondo.client.mesh;

import java.util.Arrays;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.state.BlockState;

/** Light round one 16-block section, looked up once per cell and blended smoothly for every corner. */
final class Lights {
	private static final int N = 48;                                             // the section and one more on each side: what the terrain builder can see
	private final int[] cell = new int[N * N * N];
	private final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
	private BlockAndTintGetter level; private int ox, oy, oz;
	float block, sky, open;

	void start(BlockAndTintGetter level, int ox, int oy, int oz) { this.level = level; this.ox = ox - 16; this.oy = oy - 16; this.oz = oz - 16; Arrays.fill(cell, -1); }

	/** block light, sky light << 8, 1 << 16 if no light gets in. */
	private int at(int x, int y, int z) {
		int i = Math.clamp(x - ox, 0, N - 1), j = Math.clamp(y - oy, 0, N - 1), k = Math.clamp(z - oz, 0, N - 1), q = (j * N + k) * N + i, v = cell[q];
		if (v < 0) {
			pos.set(ox + i, oy + j, oz + k); BlockState s = level.getBlockState(pos);
			v = s.isSolidRender() ? 1 << 16 : Math.max(level.getBrightness(LightLayer.BLOCK, pos), s.getLightEmission()) | level.getBrightness(LightLayer.SKY, pos) << 8; cell[q] = v;
		}
		return v;
	}

	boolean wall(double x, double y, double z) { return at((int) Math.floor(x), (int) Math.floor(y), (int) Math.floor(z)) == 1 << 16; }

	/** Blends the eight cells round a point; open = how much of them is not wall. */
	void sample(double x, double y, double z) {
		x -= .5; y -= .5; z -= .5; int i = (int) Math.floor(x), j = (int) Math.floor(y), k = (int) Math.floor(z); float a = (float) (x - i), b = (float) (y - j), c = (float) (z - k), w = 0, l = 0, s = 0;
		for (int d = 0; d < 8; d++) {
			float f = ((d & 1) == 0 ? 1 - a : a) * ((d & 2) == 0 ? 1 - b : b) * ((d & 4) == 0 ? 1 - c : c); if (f < 1e-4f) continue;
			int v = at(i + (d & 1), j + (d >> 1 & 1), k + (d >> 2)); if (v == 1 << 16) continue;
			w += f; l += f * (v & 255); s += f * (v >> 8);
		}
		open = w; if (w > 0) { block = l / w; sky = s / w; } else block = sky = -1;
	}
}
