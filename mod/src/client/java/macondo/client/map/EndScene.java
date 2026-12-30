package macondo.client.map;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import macondo.client.Tongue;
import macondo.client.mesh.Models;
import macondo.map.Gale;
import macondo.map.MapFile;
import macondo.map.MapInit;
import macondo.thing.Piece;
import macondo.thing.Thing;
import macondo.thing.ThingBlockEntity;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ColorParticleOption;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import org.joml.Matrix4f;

/** The wind of the last page as its reader sees it. The blocks round him are taken away in his own game only: the world on the disk stays whole, and is there again when he comes back. */
final class EndScene {
	/** Ticks since the page was begun: dust, petals, the first tile, clouds of dust, pages, the last wall, white, gone. */
	private static final int DUST = 200, PETALS = 330, TEAR = 300, PAGES = 560, BARE = 778, WHITE = 806, GONE = 862;
	private static final int REACH = 17, HIGH = 24;

	/** Something in the air: a block, or a piece of furniture. */
	static final class Loose { BlockState block; Models.Model model; Matrix4f at; double x, y, z, ox, oy, oz, vx, vy, vz; float ax, ay, az, turn, oturn, spin; int light, age; }

	int t; private double cx, cz; private long[] order = {}; private float[] when = {}; private int gone, landed; private Gale gale; private SoundInstance wind; private float white;
	List<Loose> pieces = List.of();

	private static final EndScene ONE = new EndScene();
	static EndScene get() { return ONE; }
	static List<Loose> flying() { return ONE.pieces; }

	/** The server's count. */
	void set(int now) { if (now == 0) stop(); else if (t == 0 || Math.abs(now - t) > 10) t = now; }

	private void stop() { t = 0; order = new long[0]; gone = landed = 0; pieces = List.of(); white = 0; if (gale != null) { gale.discard(); gale = null; } if (wind != null) { Minecraft.getInstance().getSoundManager().stop(wind); wind = null; } }

	void tick(ClientLevel l, LocalPlayer p) {
		if (t == 0) return;
		t++; if (t < GONE) blow(l, p); else calm(l, p);
	}

	private void blow(ClientLevel l, LocalPlayer p) {
		RandomSource r = l.random;
		if (wind == null) { wind = SimpleSoundInstance.forLocalAmbience(MapInit.SOUNDS.get("event.wind_final"), 1, 1); Minecraft.getInstance().getSoundManager().play(wind); }
		if (gale == null) { gale = new Gale(MapInit.GALE, l); gale.setId(-1967); gale.setPos(p.position()); l.addEntity(gale); pieces = new ArrayList<>(); }
		float f = Mth.clamp((t - DUST) / 600F, 0, 1), k = f * f; double wx = -(.12 + .75 * k), wz = .1 * Math.sin(t * .02);              // it blows towards the west, where the town ends
		if (t > DUST) for (int i = 0; i < 1 + 9 * k + r.nextFloat(); i++) { double a = r.nextDouble() * 6.283, d = 2.2 + r.nextDouble() * 6; l.addParticle(MapInit.DUST, true, true, p.getX() + Math.cos(a) * d + 2 * k, p.getY() + r.nextDouble() * 3.2, p.getZ() + Math.sin(a) * d, wx * (.6 + r.nextDouble()), .02 + .05 * r.nextGaussian(), wz + .05 * r.nextGaussian()); }
		if (t > PETALS && r.nextFloat() < .35F + k) l.addParticle(ColorParticleOption.create(MapInit.PETAL, .97F, .8F, .2F), true, true, p.getX() + 3.5 + r.nextGaussian() * 2, p.getY() + 2 + r.nextDouble() * 2, p.getZ() + r.nextGaussian() * 4, 1, 0, 0);
		if (t > PAGES) for (int i = 0; i < 1 + (t - PAGES) / 80; i++) if (r.nextFloat() < .6F) l.addParticle(MapInit.PAGE, true, true, p.getX() + 3 + r.nextGaussian() * 1.5, p.getY() + .4 + r.nextDouble() * 1.6, p.getZ() + r.nextGaussian() * 2.4, wx * (.25 + .5 * r.nextDouble()), .05 + r.nextDouble() * .1, r.nextGaussian() * .1);
		if (t >= TEAR) { if (order.length == 0) look(l, p); if (t % 5 == 0) tear(l, p); }
		for (Loose q : pieces) fly(q, k);
		pieces.removeIf(q -> q.age > 64);
	}

	/** What will be taken, the highest first; what lies at the reader's feet goes last, the ground stays. */
	private void look(ClientLevel l, LocalPlayer p) {
		cx = p.getX(); cz = p.getZ(); BlockPos o = p.blockPosition(); int top = l.getHeight(Heightmap.Types.MOTION_BLOCKING, o.getX(), o.getZ()) - o.getY() + 1; BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos(); RandomSource r = RandomSource.create(1967); long[] at = new long[1 << 15]; float[] w = new float[1 << 15]; int n = 0;
		for (int y = 0; y <= HIGH; y++) for (int x = -REACH; x <= REACH; x++) for (int z = -REACH; z <= REACH; z++) {
			BlockState s = l.getBlockState(q.set(o.getX() + x, o.getY() + y, o.getZ() + z)); double d = Math.sqrt(x * x + z * z); if (d > REACH || s.isAir() || !s.getFluidState().isEmpty() || n == at.length) continue;
			float a = (float) (.72 * Math.pow(Math.max(0, 1 - y / (double) top), 1.5) + .1 * (1 - d / REACH) + .18 * r.nextFloat()); at[n] = q.asLong(); w[n++] = y < 3 && d < 5 ? .9F + .1F * a : a * .97F;
		}
		Integer[] i = new Integer[n]; for (int k = 0; k < n; k++) i[k] = k; Arrays.sort(i, (a, b) -> Float.compare(w[a], w[b])); order = new long[n]; when = new float[n]; float lo = n == 0 ? 0 : w[i[0]];
		for (int k = 0; k < n; k++) { order[k] = at[i[k]]; when[k] = (w[i[k]] - lo) / (1 - lo); } gone = 0;
	}

	private void tear(ClientLevel l, LocalPlayer p) {
		float s = (float) Math.pow(Mth.clamp((t - TEAR) / (float) (BARE - TEAR), 0, 1), 1.3); boolean late = gone == 0 && s > .1F; BlockPos.MutableBlockPos b = new BlockPos.MutableBlockPos(); int n = gone; while (n < when.length && when[n] <= s) n++;
		int all = Math.max(1, n - gone);
		for (; gone < n; gone++) {
			b.set(order[gone]); BlockState st = l.getBlockState(b);
			if (!late && pieces.size() < 260 && l.random.nextInt(all) < 34) loose(l, b, st);
			l.setBlock(b, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
		}
	}

	private void loose(ClientLevel l, BlockPos b, BlockState st) {
		int light = LevelRenderer.getLightColor(l, b);
		if (l.getBlockEntity(b) instanceof ThingBlockEntity e) {
			for (Thing th : e.things()) if (!th.is(Thing.SHARED)) for (Piece c : th.pieces()) { Models.Model m = Models.get(c.model()); if (m != null && m.n < 600 && pieces.size() < 260 && (m.flags[0] & Models.BEAM) == 0) { Matrix4f a = c.matrix(); float x = a.m30(), y = a.m31(), z = a.m32(); Loose q = piece(l, b.getX() + x, b.getY() + y, b.getZ() + z, light); q.model = m; q.at = a.setTranslation(0, 0, 0); } }
		} else if (st.getRenderShape() == RenderShape.MODEL) piece(l, b.getX() + .5, b.getY() + .5, b.getZ() + .5, light).block = st;
	}

	private Loose piece(ClientLevel l, double x, double y, double z, int light) {
		RandomSource r = l.random; Loose q = new Loose(); q.x = q.ox = x; q.y = q.oy = y; q.z = q.oz = z; q.light = Math.max(light & 0xFFFF, 0x40) | Math.max(light >>> 16, 0xC0) << 16; q.vx = -.05 - r.nextDouble() * .1; q.vy = .05 + r.nextDouble() * .16; q.vz = r.nextGaussian() * .05;
		q.ax = r.nextFloat() - .5F; q.ay = r.nextFloat() - .5F; q.az = r.nextFloat() - .5F; float d = Mth.sqrt(q.ax * q.ax + q.ay * q.ay + q.az * q.az) + 1e-4F; q.ax /= d; q.ay /= d; q.az /= d; q.spin = .04F + r.nextFloat() * .22F; pieces.add(q); return q;
	}

	/** Up and round the reader, then away to the west. */
	private void fly(Loose q, float k) {
		q.age++; q.ox = q.x; q.oy = q.y; q.oz = q.z; q.oturn = q.turn; q.turn += q.spin; double dx = q.x - cx, dz = q.z - cz, d = Math.max(3, Math.sqrt(dx * dx + dz * dz)), s = .012 + .022 * k;
		q.vx += -dz / d * s - .012 - .035 * k; q.vz += dx / d * s; q.vy += .006 + .012 * k; q.vx *= .97; q.vy *= .97; q.vz *= .97; q.x += q.vx; q.y += q.vy; q.z += q.vz;
	}

	/** On the empty land. */
	private void calm(ClientLevel l, LocalPlayer p) {
		if (gale != null) { gale.discard(); gale = null; pieces = List.of(); order = new long[0]; }
		if (wind != null) { Minecraft.getInstance().getSoundManager().stop(wind); wind = null; }
		if (landed == 0 && p.getX() > MapInit.seen.far() - 600 && l.getChunkSource().hasChunk(p.getBlockX() >> 4, p.getBlockZ() >> 4)) landed = t;
	}

	/** Sentences of García Márquez's (quotes.py): from which tick to which, how far down the screen. In his own Spanish, whatever the player's language is. In the wind they run along below the lines of the map; when nothing is left, the last of his book, and then one from its first page. */
	private record His(int from, int to, float high, String text) {}
	private static final List<His> HIS = List.of(new His(205, 440, .74F, "* 这时候起风了，温的，才刚刚起，满是从前的说话声，和旧日天竺葵的低语……"), new His(480, 790, .74F, "* 马孔多已经是一个吓人的漩涡，灰尘和瓦砾，被《圣经》里那种飓风的怒气甩着转……"),
		new His(1335, 1555, .4F, "* ……注定要孤独一百年的家族，在这世上没有第二次机会。"), new His(1575, 1795, .4F, "* 世界还太新，许多东西都没有名字……"));
	/** And where to find out what they are: this in the player's language. */
	private static final His WHERE = new His(1810, 1960, .4F, "* 书店里有一本《出处》。");

	private static void his(GuiGraphics g, His q, String text, float seen) {
		int a = (int) (seen * 255); if (a < 8) return; Font f = Minecraft.getInstance().font; int y = (int) (g.guiHeight() * q.high), w = Math.min(340, g.guiWidth() - 40); List<FormattedCharSequence> l = f.split(FormattedText.of(text), w);
		int wide = 0; for (FormattedCharSequence s : l) wide = Math.max(wide, f.width(s)); if (q.to < GONE) g.fill(g.guiWidth() / 2 - wide / 2 - 8, y - 6, g.guiWidth() / 2 + wide / 2 + 8, y + l.size() * 12 + 2, (int) (seen * 120) << 24 | 0x1C130B);
		for (int i = 0; i < l.size(); i++) g.drawCenteredString(f, l.get(i), g.guiWidth() / 2, y + i * 12, a << 24 | 0xF6ECD6);
	}

	/** Light sand over everything while the town goes, and a dark band behind the line being read. */
	void veil(GuiGraphics g, DeltaTracker d) {
		if (t == 0) return;
		float s = t + d.getGameTimeDeltaPartialTick(false); for (His q : HIS) if (s > q.from && s < q.to) his(g, q, Tongue.spanish(q.text), Mth.clamp(Math.min((s - q.from) / 30, (q.to - s) / 30), 0, 1)); if (s > WHERE.from && s < WHERE.to) his(g, WHERE, Tongue.of(WHERE.text), .7F * Mth.clamp(Math.min((s - WHERE.from) / 30, (WHERE.to - s) / 30), 0, 1)); float a = s < GONE ? Mth.square(Mth.clamp((s - WHITE) / (GONE - 6 - WHITE), 0, 1)) : landed == 0 ? 1 : Mth.clamp(1 - (s - landed - 40) / 80, 0, 1); a = Math.max(a, .16F * Mth.clamp((s - DUST - 120) / 300, 0, 1) * (s < GONE ? 1 : 0));
		if (a > 0) g.fill(0, 0, g.guiWidth(), g.guiHeight(), (int) (a * 255) << 24 | 0xEFE3C6);
		float b = 0; if (s < GONE) for (MapFile.Line l : MapInit.seen.ending()) b = Math.max(b, Mth.clamp(Math.min((s - l.at()) / 6, (l.at() + 88 - s) / 12), 0, 1)); if (b <= 0) return;
		int w = g.guiWidth(), y = g.guiHeight() / 2 + 19, c = (int) (b * 135) << 24 | 0x1C130B; g.fillGradient(0, y - 28, w, y - 12, c & 0xFFFFFF, c); g.fill(0, y - 12, w, y + 12, c); g.fillGradient(0, y + 12, w, y + 28, c, c & 0xFFFFFF);
	}

	private EndScene() {}
}
