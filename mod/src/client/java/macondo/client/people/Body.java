package macondo.client.people;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import macondo.client.mesh.Mesher;
import macondo.people.Look;
import macondo.people.Look.Stance;
import macondo.people.Person;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

/** One person as the player's game sees it: drawn into the terrain while far away (a guest of the Mesher), as an entity that breathes and looks about while near. */
final class Body implements Mesher.Guest {
	private static final long NONE = Long.MIN_VALUE;
	private static final ThreadLocal<Posture> MINE = ThreadLocal.withInitial(Posture::new);
	private static final Glow GLOW = new Glow(); private static final Posture REST = new Posture();

	/** Where and how the person was when last looked at; read by the threads that build the terrain. */
	private record Seat(Look look, double x, double y, double z, float yaw, float pitch) {}

	final Person person; Crowd.Spot spot; long cell = NONE;
	/** guest: part of the terrain from the next building on. shown: drawn as an entity. stamp: the version of the guest list the terrain must have before that is true. */
	boolean guest, shown; private int stamp = -1, restless;
	private volatile Seat seat;
	private final RandomSource random; private final Posture posture = new Posture(); private final float phase;
	private float awake, awake0, turn, turn0, nod, nod0; private boolean seen;
	private int gesture; private long since, next, blink, until; private int length; private float side = 1; private Entity speaker;
	private float[] open; private int[] light; private long lit = Long.MIN_VALUE; private Figure figure;

	Body(Person p) { person = p; random = RandomSource.create(p.getUUID().hashCode()); phase = random.nextFloat() * 100; }

	// ---------------------------------------------------------------- terrain or entity
	private static boolean drawn(Level l, BlockPos p) { return l.getBlockState(p).getRenderShape() == RenderShape.MODEL; }

	/** The cell in whose name the person is put into the terrain: the ground, or something visible close by, if possible in the same 16-block section. */
	private long host(Level l) {
		int x = Mth.floor(person.getX()), y = Mth.floor(person.getY() + .5), z = Mth.floor(person.getZ()); BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos(); long best = NONE; int least = 1 << 20;
		for (int b = -4; b < 4; b++) for (int a = -3; a < 4; a++) for (int c = -3; c < 4; c++) {
			int d = a * a + (b + 1) * (b + 1) + c * c + (x + a >> 4 == x >> 4 && y + b >> 4 == y >> 4 && z + c >> 4 == z >> 4 ? 0 : 200); if (d < least && drawn(l, q.set(x + a, y + b, z + c))) { least = d; best = q.asLong(); }
		}
		return best;
	}

	private void settle(Level l) {
		seat = new Seat(person.look(), person.getX(), person.getY(), person.getZ(), person.getYRot(), person.getXRot()); if (guest) leave();
		cell = host(l); Crowd.Spot s = Crowd.spot(cell == NONE ? SectionPos.asLong(person.blockPosition()) : SectionPos.blockToSection(cell)); if (s != spot) { spot = s; stamp = -1; }
		lit = Long.MIN_VALUE;
	}

	void leave() { guest = false; stamp = Crowd.change(spot); }

	void step(Level l, long time) {
		Seat s = seat; boolean moved = s != null && (s.x != person.getX() || s.y != person.getY() || s.z != person.getZ() || s.yaw != person.getYRot() || s.pitch != person.getXRot() || s.look != person.look());
		if (s == null || moved || (time + person.getId()) % 10 == 0 && (cell == NONE || !drawn(l, BlockPos.of(cell)))) settle(l);
		if (moved) restless = 40; else if (restless > 0) restless--;
		boolean entity = spot.near || restless > 0 || cell == NONE; if (guest && entity) leave();
		boolean alone = !guest && spot.built >= stamp; live(l, time, alone && spot.near);
		if (!guest && !entity && awake == 0 && turn == 0 && nod == 0 && gesture == 0) { guest = true; stamp = Crowd.change(spot); }
		double d = person.position().distanceToSqr(Crowd.eye); shown = spot.near || restless > 0 && d < 112 * 112 || d < 64 * 64 && (cell == NONE || shown && (!guest || spot.built < stamp));             // far off and out of sight the terrain may never be built anew
	}

	/** Called on the threads that build the terrain. */
	@Override public void draw(Mesher m) {
		Seat s = seat; int r = m.ring(); if (r > 2 || r == 2 && m.sky(s.x, s.y + 1.4, s.z) < 8) return;
		Figure f = Figure.of(s.look); Posture q = MINE.get().rest(s.look, s.pitch).place(s.look, s.yaw); float ox = (float) (s.x - m.originX()), oy = (float) (s.y - m.originY()), oz = (float) (s.z - m.originZ()); float[] p = new float[12], t = new float[8]; boolean asleep = s.look.stance() == Stance.LYING;
		for (int i = 0; i < f.n; i++) {
			if (f.lid[i] && !asleep) continue; float[] a = q.m; int o = f.part[i] * 12;
			for (int c = 0; c < 4; c++) { int k = i * 12 + c * 3; float x = f.pos[k], y = f.pos[k + 1], z = f.pos[k + 2]; p[c * 3] = a[o] * x + a[o + 1] * y + a[o + 2] * z + a[o + 3] + ox; p[c * 3 + 1] = a[o + 4] * x + a[o + 5] * y + a[o + 6] * z + a[o + 7] + oy; p[c * 3 + 2] = a[o + 8] * x + a[o + 9] * y + a[o + 10] * z + a[o + 11] + oz; }
			System.arraycopy(f.uv, i * 8, t, 0, 8); float x = f.normal[i * 3], y = f.normal[i * 3 + 1], z = f.normal[i * 3 + 2], nx = a[o] * x + a[o + 1] * y + a[o + 2] * z, ny = a[o + 4] * x + a[o + 5] * y + a[o + 6] * z, nz = a[o + 8] * x + a[o + 9] * y + a[o + 10] * z, w = 1 / (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
			m.quad(p, t, nx * w, ny * w, nz * w, f.rgb[i], f.glow[i]);
		}
	}

	// ---------------------------------------------------------------- alive
	private static float near(float a, float b, float k) { a += (b - a) * k; return Math.abs(a - b) < .003F ? b : a; }

	private void live(Level l, long time, boolean alive) {
		awake0 = awake; turn0 = turn; nod0 = nod; awake = alive ? Math.min(1, awake + .06F) : Math.max(0, awake - .08F); Seat s = seat; float yaw = 0, tilt = 0; boolean upright = s.look.stance().ordinal() < 3;
		if (alive && upright) {
			Entity who = time < until ? speaker : l.getNearestPlayer(s.x, s.y + 1, s.z, 5, e -> !e.isSpectator());
			if (who != null) {
				Vec3 eye = new Vec3(s.x, s.y + person.eyes(), s.z), to = who.getEyePosition(); if (who == speaker && time < until) seen = true; else if ((time + person.getId()) % 5 == 0) seen = l.clip(new ClipContext(eye, to, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, person)).getType() == HitResult.Type.MISS;
				double dx = to.x - s.x, dz = to.z - s.z; float rel = Mth.wrapDegrees((float) Math.toDegrees(Math.atan2(-dx, dz)) - s.yaw); if (seen && (time < until || Math.abs(rel) < 115)) { yaw = Mth.clamp(rel, -88, 88) * Mth.DEG_TO_RAD; tilt = Mth.clamp((float) Math.atan2(eye.y - to.y, Math.sqrt(dx * dx + dz * dz)), -.7F, .7F) - s.pitch * Mth.DEG_TO_RAD; }
			} else seen = false;
		}
		turn = near(turn, yaw, .16F); nod = near(nod, tilt, .16F);
		if (gesture != 0 && time >= since + length) { gesture = 0; next = time + 120 + random.nextInt(500); }
		if (!alive) return;
		if (time >= blink + 3) blink = time + 40 + random.nextInt(110);
		if (next == 0) next = time + 40 + random.nextInt(500);
		if (gesture == 0 && time >= next && upright) start(time, 1 + random.nextInt(5), 40 + random.nextInt(40));
	}

	private void start(long time, int kind, int ticks) { gesture = kind; since = time; length = ticks; side = random.nextBoolean() ? 1 : -1; }

	/** Somebody speaks to this person: look at him, move a hand. */
	void answer(Entity who, long time, int ticks) { speaker = who; until = time + ticks; if (seat != null && seat.look.stance().ordinal() < 3 && awake > 0) start(time, 6 + random.nextInt(2), 36 + random.nextInt(16)); }

	/** The posture of this very moment. */
	void pose(float part, long time) {
		Seat s = seat; Posture q = posture.rest(s.look, s.pitch); float a = Mth.lerp(part, awake0, awake), yaw = Mth.lerp(part, turn0, turn), tilt = Mth.lerp(part, nod0, nod), t = time % 100000 + part + phase; q.shoulders = Mth.clamp(yaw * .3F, -.4F, .4F); q.ry[0] += yaw - q.shoulders; q.rx[0] += tilt;
		if (a > 0) {
			float b = a * (.5F + .5F * Mth.sin(t * .067F)), w = Mth.cos(t * .09F) * .05F * a, v = Mth.sin(t * .067F) * .05F * a;
			if (s.look.stance() == Stance.SWIMMING) { q.rx[4] += a * .35F * Mth.sin(t * .16F); q.rx[5] -= a * .35F * Mth.sin(t * .16F); q.rz[2] += a * .3F * Mth.sin(t * .08F); q.rz[3] -= a * .3F * Mth.sin(t * .08F); }
			else {
				q.breath = b * .28F; q.cape = a * .035F * Mth.sin(t * .05F); q.rz[2] += w; q.rz[3] -= w; q.rx[2] += v; q.rx[3] -= v; if (s.look.stance() != Stance.LYING) { q.rx[0] += a * .025F * Mth.sin(t * .043F); q.ry[0] += a * .04F * Mth.sin(t * .029F); }
			}
		}
		if (gesture != 0) gesture(q, s.look, Mth.clamp((time - since + part) / length, 0, 1));
		q.place(s.look, s.yaw);
	}

	private void gesture(Posture q, Look l, float t) {
		float e = Mth.sin(t * Mth.PI), s = e * e * (3 - 2 * e); boolean full = !l.hand().isEmpty();
		switch (gesture) {
			case 1 -> q.rx[0] += .16F * s * Mth.sin(t * 12.566F);                                                     // a nod
			case 2 -> { q.ry[0] += .55F * side * s; q.shoulders += .1F * side * s; }                                     // looks aside
			case 3 -> { q.shoulders += .16F * side * s; q.rz[0] += .06F * side * s; q.breath += .3F * s; }                 // shifts his weight with a deep breath
			case 4 -> { q.rx[0] += .3F * s; q.ry[0] += .2F * side * s; }                                                  // looks down at his feet
			case 5 -> { int i = full || side < 0 ? 3 : 2; float d = i == 2 ? 1 : -1; q.rx[i] -= .55F * s; q.rz[i] += .1F * d * s; q.rx[0] += .12F * s; }       // lifts a hand a little and looks at it
			case 6 -> { int i = full ? 3 : 2; float d = i == 2 ? 1 : -1; q.rx[i] -= (.8F + .12F * Mth.sin(t * 22)) * s; q.ry[i] += .25F * d * s * Mth.sin(t * 14); q.rz[i] += .12F * d * s; q.rx[0] += .08F * s * Mth.sin(t * 18); }       // talks with one hand
			default -> { q.rx[0] += .14F * s * Mth.sin(t * 16); for (int i = 2; i < 4; i++) if (i == 3 || !full) { q.rx[i] -= .45F * s; q.rz[i] += (i == 2 ? .22F : -.22F) * s; } }       // spreads the arms
		}
	}

	// ---------------------------------------------------------------- drawn as an entity
	/** Light on every corner in the resting posture, the same the terrain has. */
	private void light(Level l, Figure f, long time) {
		Seat s = seat; float[] a = REST.rest(s.look, s.pitch).place(s.look, s.yaw).m; if (open == null || open.length != f.n * 4) { open = new float[f.n * 4]; light = new int[f.n * 4]; }
		GLOW.start(l, s.x, s.y, s.z); lit = time; float[] q = new float[12];
		for (int i = 0; i < f.n; i++) {
			int o = f.part[i] * 12; float x = f.normal[i * 3], y = f.normal[i * 3 + 1], z = f.normal[i * 3 + 2], nx = a[o] * x + a[o + 1] * y + a[o + 2] * z, ny = a[o + 4] * x + a[o + 5] * y + a[o + 6] * z, nz = a[o + 8] * x + a[o + 9] * y + a[o + 10] * z, w = 1 / (float) Math.sqrt(nx * nx + ny * ny + nz * nz), mx = 0, my = 0, mz = 0; nx *= w; ny *= w; nz *= w;
			for (int c = 0; c < 4; c++) { int k = i * 12 + c * 3; x = f.pos[k]; y = f.pos[k + 1]; z = f.pos[k + 2]; mx += q[c * 3] = a[o] * x + a[o + 1] * y + a[o + 2] * z + a[o + 3]; my += q[c * 3 + 1] = a[o + 4] * x + a[o + 5] * y + a[o + 6] * z + a[o + 7]; mz += q[c * 3 + 2] = a[o + 8] * x + a[o + 9] * y + a[o + 10] * z + a[o + 11]; }
			for (int c = 0; c < 4; c++) {
				GLOW.sample(s.x + q[c * 3] + nx * .12, s.y + q[c * 3 + 1] + ny * .12, s.z + q[c * 3 + 2] + nz * .12); if (GLOW.open <= 0) GLOW.sample(s.x + mx / 4 + nx * .3, s.y + my / 4 + ny * .3, s.z + mz / 4 + nz * .3);
				open[i * 4 + c] = f.glow[i] > 0 ? 1 : 1 - .38F * (1 - Math.min(1, GLOW.open / Mesher.LEVEL)); light[i * 4 + c] = Math.min(Math.round(Math.max(Math.max(GLOW.block, f.glow[i]), 0) * 16), 240) | Math.min(Math.round(Math.max(GLOW.sky, 0) * 16), 240) << 16;
			}
		}
	}

	void emit(PoseStack.Pose pose, VertexConsumer out, long time) {
		Look l = seat.look; Figure f = Figure.of(l); if (f != figure || time < lit || time > lit + 30 + (person.getId() & 15)) { figure = f; light(person.level(), f, time); }
		Matrix4f w = pose.pose(); float w0 = w.m00(), w1 = w.m10(), w2 = w.m20(), w3 = w.m30(), w4 = w.m01(), w5 = w.m11(), w6 = w.m21(), w7 = w.m31(), w8 = w.m02(), w9 = w.m12(), w10 = w.m22(), w11 = w.m32(); float[] a = posture.m, h = Crowd.shade; boolean shut = l.stance() == Stance.LYING || awake > .9F && time >= blink && time < blink + 3;
		for (int i = 0; i < f.n; i++) {
			if (f.lid[i] && !shut) continue; int o = f.part[i] * 12; float x = f.normal[i * 3], y = f.normal[i * 3 + 1], z = f.normal[i * 3 + 2], nx = a[o] * x + a[o + 1] * y + a[o + 2] * z, ny = a[o + 4] * x + a[o + 5] * y + a[o + 6] * z, nz = a[o + 8] * x + a[o + 9] * y + a[o + 10] * z, q = 1 / (float) Math.sqrt(nx * nx + ny * ny + nz * nz); nx *= q; ny *= q; nz *= q;
			float sh = nx * nx * h[nx > 0 ? 5 : 4] + ny * ny * h[ny > 0 ? 1 : 0] + nz * nz * h[nz > 0 ? 3 : 2], ux = w0 * nx + w1 * ny + w2 * nz, uy = w4 * nx + w5 * ny + w6 * nz, uz = w8 * nx + w9 * ny + w10 * nz; int c = f.rgb[i];
			for (int j = 0; j < 4; j++) {
				int k = i * 12 + j * 3; x = f.pos[k]; y = f.pos[k + 1]; z = f.pos[k + 2]; float px = a[o] * x + a[o + 1] * y + a[o + 2] * z + a[o + 3], py = a[o + 4] * x + a[o + 5] * y + a[o + 6] * z + a[o + 7], pz = a[o + 8] * x + a[o + 9] * y + a[o + 10] * z + a[o + 11], s = sh * open[i * 4 + j];
				out.addVertex(w0 * px + w1 * py + w2 * pz + w3, w4 * px + w5 * py + w6 * pz + w7, w8 * px + w9 * py + w10 * pz + w11, 0xFF000000 | (int) ((c >> 16 & 255) * s) << 16 | (int) ((c >> 8 & 255) * s) << 8 | (int) ((c & 255) * s), f.uv[i * 8 + j * 2], f.uv[i * 8 + j * 2 + 1], OverlayTexture.NO_OVERLAY, light[i * 4 + j], ux, uy, uz);
			}
		}
	}
}
