package macondo.film;

import com.google.gson.JsonObject;
import it.unimi.dsi.fastutil.ints.IntArrayList;
import it.unimi.dsi.fastutil.longs.Long2DoubleOpenHashMap;
import it.unimi.dsi.fastutil.longs.Long2IntOpenHashMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;
import macondo.client.map.Debris;
import macondo.map.MapInit;
import macondo.thing.ThingBlockEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.data.AtlasIds;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * The last wind of the map, seen from the other side of the river: a column of dust goes through the town from the church to the water, tears it up in lumps, the roofs first, carries them round and up and goes away to the west with them.
 * "gust": the file of Growth, "tear": [second the first tile goes, second the last wall goes]. Everything is a function of the time in the film.
 */
final class Whirl {
	private static final int LUMP = 3, MOST = 5200, PUFFS = 2300;
	private final Minecraft mc; private final ClientLevel level; private final Growth town; private final double first, last;
	/** Lumps in the order in which they go, the blocks of each, and what stays with the ground. */
	private final IntArrayList[] lump; private final double[] when; private int done;
	private final Long2DoubleOpenHashMap bare = new Long2DoubleOpenHashMap(); private final long[] chunks; private int swept;
	private final Random r = new Random(1967); private final List<Body> flying = new ArrayList<>(); private final List<Puff> dust = new ArrayList<>(); private double now, tick; private boolean clear;

	private static final class Body { Object[] q; float[][] off; double x, y, z, t, r, a; float ax, ay, az, spin, s1, s2; boolean near; }

	Whirl(Minecraft mc, JsonObject say) {
		this.mc = mc; level = mc.level; town = new Growth(mc, Path.of(say.get("gust").getAsString()), true); first = say.getAsJsonArray("tear").get(0).getAsDouble(); last = say.getAsJsonArray("tear").get(1).getAsDouble();
		Long2IntOpenHashMap at = new Long2IntOpenHashMap(); at.defaultReturnValue(-1); List<IntArrayList> l = new ArrayList<>();
		for (int i = 0; i < town.n; i++) {
			long k = BlockPos.asLong(Math.floorDiv(town.x[i], LUMP), town.before(i).isAir() ? Math.floorDiv(town.y[i], LUMP) : -9, Math.floorDiv(town.z[i], LUMP)); int j = at.get(k); if (j < 0) { at.put(k, j = l.size()); l.add(new IntArrayList()); } l.get(j).add(i);
		}
		int n = l.size(); double[] w = new double[n]; Integer[] order = new Integer[n];
		for (int j = 0; j < n; j++) {
			int i = l.get(j).getInt(0); boolean ground = !town.before(i).isAir(); double far = Mth.clamp((252 - town.x[i]) / 300., 0, 1), high = ground ? 0 : Mth.clamp((town.y[i] - 63) / 34., 0, 1); Random h = new Random(Math.floorDiv(town.x[i], 9) * 7919L + Math.floorDiv(town.z[i], 9) * 104729L);
			w[j] = .60 * (1 - Math.pow(far, .5)) + .24 * (1 - high) + .10 * h.nextDouble() + .06 * r.nextDouble() + (ground ? .07 : 0); order[j] = j;
		}
		Arrays.sort(order, (a, b) -> Double.compare(w[a], w[b])); lump = new IntArrayList[n]; when = new double[n]; Long2ObjectOpenHashMap<double[]> count = new Long2ObjectOpenHashMap<>();
		for (int k = 0; k < n; k++) { lump[k] = l.get(order[k]); when[k] = first + (last - first) * Math.pow(k / (double) n, .82); int i = lump[k].getInt(0); double[] c = count.computeIfAbsent(ChunkPos.asLong(town.x[i] >> 4, town.z[i] >> 4), q -> new double[2]); c[0] += when[k]; c[1]++; }
		bare.defaultReturnValue(1e9); count.long2ObjectEntrySet().forEach(e -> bare.put(e.getLongKey(), e.getValue()[0] / e.getValue()[1])); chunks = bare.keySet().toLongArray(); Long[] c = new Long[chunks.length]; for (int i = 0; i < c.length; i++) c[i] = chunks[i]; Arrays.sort(c, (a, b) -> Double.compare(bare.get((long) a), bare.get((long) b))); for (int i = 0; i < c.length; i++) chunks[i] = c[i];
		TextureAtlasSprite[] s = new TextureAtlasSprite[12]; for (int i = 0; i < 12; i++) s[i] = mc.getAtlasManager().getAtlasOrThrow(AtlasIds.PARTICLES).getSprite(Identifier.withDefaultNamespace("big_smoke_" + i));
		for (int i = 0; i < PUFFS; i++) { Puff p = new Puff(level, s[i % 12], r); dust.add(p); mc.particleEngine.add(p); }
	}

	boolean gone(double x, double z) { return now > bare.get(ChunkPos.asLong((int) Math.floor(x) >> 4, (int) Math.floor(z) >> 4)); }
	void crowd() { town.crowd(this::gone); }

	/** Where the column stands. */
	private double cx(double t) { double u = Mth.clamp((t - first + .4) / (last - first + .4), 0, 1), away = Math.max(0, t - last); return Mth.lerp(u * u * (3 - 2 * u), 30, 196) - 26 * away - 34 * away * away; }
	private double cz(double t) { return -30 + 22 * Math.sin(t * 1.5 + .6); }
	private static double soft(double x) { x = Mth.clamp(x, 0, 1); return x * x * (3 - 2 * x); }

	/** Once for every part of a picture; blocks go only at its first. */
	void to(double t, boolean picture) {
		now = t;
		if (picture) {
			LongOpenHashSet dirty = new LongOpenHashSet(); int due = done; while (due < when.length && when[due] <= t) due++;
			for (; done < due; done++) { up(lump[done], when[done]); for (int i : lump[done]) town.away(i, dirty); }
			boolean some = false; for (; swept < chunks.length && bare.get(chunks[swept]) <= t; swept++) { town.bare(chunks[swept], dirty); some = true; }
			if (some) { level.getLightEngine().runLightUpdates(); crowd(); }
			town.redraw(mc, dirty);
		}
		List<Object> all = new ArrayList<>(); flying.removeIf(b -> !fly(b, t, all)); Debris.show(level, BlockPos.containing(Film.at[0], Film.at[1], Film.at[2]), all);
		double k = soft((t - first + .5) / .9) * (1 - soft((t - last - .15) / .9)); for (int i = 0; i < dust.size(); i++) dust.get(i).to(t, k, cx(t), cz(t));
		if (!clear && t > last - .25) { clear = true; mc.particleEngine.clearParticles(); for (Puff p : dust) mc.particleEngine.add(p); }          // the smoke of chimneys that are no more
		if (t >= tick) { tick = t + .05; drift(k); }
	}

	/** One lump lets go. */
	private void up(IntArrayList l, double t) {
		int i0 = l.getInt(0); if (!town.before(i0).isAir()) return;
		double dx = town.x[i0] - Film.at[0], dz = town.z[i0] - Film.at[2], d = Math.sqrt(dx * dx + dz * dz); if (flying.size() > MOST || r.nextDouble() > Math.pow(Math.min(1, 75 / d), 1.7)) return;
		List<Object> q = new ArrayList<>(); List<float[]> off = new ArrayList<>(); double mx = 0, my = 0, mz = 0; int m = 0;
		for (int i : l) { mx += town.x[i]; my += town.y[i]; mz += town.z[i]; m++; } mx = mx / m + .5; my = my / m + .5; mz = mz / m + .5; BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
		for (int i : l) {
			p.set(town.x[i], town.y[i], town.z[i]); BlockState s = level.getBlockState(p); float a = (float) (p.getX() + .5 - mx), b = (float) (p.getY() + .5 - my), c = (float) (p.getZ() + .5 - mz);
			if (level.getBlockEntity(p) instanceof ThingBlockEntity e) { List<float[]> w = new ArrayList<>(); List<Object> h = Debris.things(e, w); for (int k = 0; k < h.size(); k++) { q.add(h.get(k)); off.add(new float[] {a + w.get(k)[0], b + w.get(k)[1], c + w.get(k)[2]}); } }
			else if (s.getRenderShape() == RenderShape.MODEL && (d < 45 || m < 5 || (i & 1) == 0)) { q.add(Debris.block(s)); off.add(new float[] {a, b, c}); }
		}
		if (q.isEmpty()) return;
		Body o = new Body(); o.q = q.toArray(); o.off = off.toArray(new float[0][]); o.x = mx; o.y = my; o.z = mz; o.t = t; double ex = mx - cx(t), ez = mz - cz(t); o.r = Math.sqrt(ex * ex + ez * ez); o.a = Math.atan2(ez, ex);
		Vector3f v = new Vector3f(r.nextFloat() - .5F, r.nextFloat() - .5F, r.nextFloat() - .5F).normalize(); o.ax = v.x; o.ay = v.y; o.az = v.z; o.spin = 1.2F + r.nextFloat() * 4; o.s1 = r.nextFloat(); o.s2 = r.nextFloat(); o.near = d < 90 && r.nextInt(26) == 0; flying.add(o);
	}

	/** Out of its place, then round the column on a narrowing way and up; a few come over the river and past the one who looks on. */
	private boolean fly(Body b, double t, List<Object> all) {
		double a = t - b.t, x, y, z, m = soft(a / .75); if (a < 0) return true;
		if (b.near) { double u = a / (1.5 + .7 * b.s1), tx = Film.at[0] + 14, ty = Film.at[1] + 7 + 13 * b.s2, tz = Film.at[2] + 34 * (b.s1 - .5); if (u > 1) return false; double e = u * u * (1.6 - .6 * u); x = Mth.lerp(e, b.x, tx); y = Mth.lerp(e, b.y, ty) + 13 * Math.sin(Math.PI * u) * u; z = Mth.lerp(e, b.z, tz); }
		else {
			y = b.y + 2.5 * a + (6 + 7 * b.s1) * a * a + 40 * Math.max(0, t - last) * Math.max(0, t - last); if (y > 230 || t > last + 2.2) return false;
			double f = 4 + .24 * Math.max(0, y - 66) + 6 * b.s2, r = f + (b.r - f) * Math.exp(-a / (.38 + .42 * b.s2)), h = b.a + 1.5 * a + 1.9 * a * a / (1 + .35 * a); x = cx(t) + r * Math.cos(h); z = cz(t) + r * Math.sin(h); x = Mth.lerp(m, b.x, x); z = Mth.lerp(m, b.z, z);
		}
		double ex = x - Film.at[0], ey = y - Film.at[1], ez = z - Film.at[2]; if (ex * ex + ey * ey + ez * ez < 20) return true;
		float turn = (float) (b.spin * a * m); Quaternionf q = new Quaternionf().rotateAxis(turn, b.ax, b.ay, b.az); Vector3f v = new Vector3f();
		for (int i = 0; i < b.q.length; i++) { v.set(b.off[i]); q.transform(v); Debris.put(b.q[i], x + v.x, y + v.y, z + v.z, b.ax, b.ay, b.az, turn); all.add(b.q[i]); }
		return true;
	}

	/** Dust, petals and torn pages between him and the river, against him. */
	private void drift(double k) {
		double[] at = Film.at; double yaw = Math.toRadians(at[3]), fx = -Math.sin(yaw), fz = Math.cos(yaw);
		for (int i = 0; i < 46 * k; i++) { double d = 11 + r.nextDouble() * 24, s = (r.nextDouble() - .5) * d * 1.5; level.addParticle(MapInit.DUST, true, true, at[0] + fx * d - fz * s, 70 + r.nextDouble() * 9, at[2] + fz * d + fx * s, .5 + r.nextDouble() * .9, .03 + .06 * r.nextGaussian(), .35 * r.nextGaussian()); }
		int pages = (int) Math.ceil(5 * k) + (now > last - .2 && now < last + 1 ? 3 : 0);          // some are still coming down when all is quiet
		for (int i = 0; i < pages; i++) { double d = 12 + r.nextDouble() * 26, s = (r.nextDouble() - .5) * d * 1.4; level.addParticle(MapInit.PAGE, true, true, at[0] + fx * d - fz * s, 71 + r.nextDouble() * 9, at[2] + fz * d + fx * s, .3 + r.nextDouble() * .5, .06 + r.nextDouble() * .1, .2 * r.nextGaussian()); }
	}

	void over() { Debris.over(); for (Puff p : dust) p.remove(); }

	/** A cloud of dust that keeps to its place in the column. */
	private static final class Puff extends SingleQuadParticle {
		private final double up, a, wide, speed; private final float big, full; private final boolean skirt;

		Puff(ClientLevel l, TextureAtlasSprite s, Random r) {
			super(l, 0, -60, 0, s); skirt = r.nextInt(3) == 0; up = r.nextDouble(); a = r.nextDouble() * 6.283; wide = r.nextDouble(); speed = .8 + r.nextDouble() * .5; big = (skirt ? 5 : 5) + r.nextFloat() * 6; full = (skirt ? .36F : .62F) * (.6F + .4F * r.nextFloat()); lifetime = 1 << 24; hasPhysics = false; alpha = 0;
			float k = .5F + r.nextFloat() * .4F; setColor(.80F * k, .66F * k, .47F * k); roll = oRoll = r.nextFloat() * 6;
		}

		void to(double t, double k, double cx, double cz) {
			double v = skirt ? up * .06 : (up + t * .34 * speed) % 1, y = 65 + 118 * v, f = skirt ? 12 + 56 * wide * wide : (5 + .27 * (y - 65)) * (.55 + .6 * wide), h = a + t * speed * (skirt ? 1.3 : 3.4) / (1 + .012 * f);
			setPos(cx + f * Math.cos(h), y + (skirt ? 6 * wide : 0), cz + f * Math.sin(h)); xo = x; yo = y; zo = z; quadSize = big * (float) (.7 + .9 * v); roll = oRoll = (float) (a + t * .9 * speed); alpha = full * (float) (k * (skirt ? 1 - .6 * wide : Mth.clamp(Math.min(v * 9, (1 - v) * 3.2), 0, 1)));
		}

		@Override public void tick() {}
		@Override protected int getLightColor(float t) { return 15 << 20; }
		@Override protected Layer getLayer() { return Layer.TRANSLUCENT; }
	}
}
