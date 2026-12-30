package macondo.client.people;

import java.util.Arrays;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.state.BlockState;

/** Light on somebody who is drawn as an entity, reckoned exactly as mesh.Lights does for the terrain, so that nobody changes colour on becoming alive. */
final class Glow {
	private static final int N = 8;
	private final int[] cell = new int[N * N * N]; private final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(); private Level level; private int ox, oy, oz;
	float block, sky, open;

	void start(Level l, double x, double y, double z) { level = l; ox = (int) Math.floor(x) - 3; oy = (int) Math.floor(y) - 3; oz = (int) Math.floor(z) - 3; Arrays.fill(cell, -1); }

	private int at(int x, int y, int z) {
		int i = Math.clamp(x - ox, 0, N - 1), j = Math.clamp(y - oy, 0, N - 1), k = Math.clamp(z - oz, 0, N - 1), q = (j * N + k) * N + i, v = cell[q];
		if (v < 0) { pos.set(ox + i, oy + j, oz + k); BlockState s = level.getBlockState(pos); v = s.isSolidRender() ? 1 << 16 : Math.max(level.getBrightness(LightLayer.BLOCK, pos), s.getLightEmission()) | level.getBrightness(LightLayer.SKY, pos) << 8; cell[q] = v; }
		return v;
	}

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
