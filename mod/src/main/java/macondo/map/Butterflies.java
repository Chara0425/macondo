package macondo.map;

import net.minecraft.core.BlockPos;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** A swarm of yellow butterflies round a point. They flutter in the player's game only; some of them take to people and come along for a while. */
public class Butterflies extends Mover {
	private static final EntityDataAccessor<Integer> COUNT = SynchedEntityData.defineId(Butterflies.class, EntityDataSerializers.INT);
	private static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(Butterflies.class, EntityDataSerializers.FLOAT);

	/** One butterfly: where it is and was, where it wants to go, the beat of its wings. */
	public static final class Fly { public double x, y, z, ox, oy, oz, vx, vy, vz, gx, gy, gz; public float yaw, oyaw, beat, obeat, size; int patience; boolean fond; }
	public Fly[] flies = {};

	public Butterflies(EntityType<?> t, Level l) { super(t, l); }

	@Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(COUNT, 12); b.define(RADIUS, 5F); }
	@Override protected void readAdditionalSaveData(ValueInput in) { entityData.set(COUNT, in.getIntOr("n", 12)); entityData.set(RADIUS, in.getFloatOr("r", 5)); }
	@Override protected void addAdditionalSaveData(ValueOutput out) { out.putInt("n", entityData.get(COUNT)); out.putFloat("r", entityData.get(RADIUS)); }
	public float radius() { return entityData.get(RADIUS); }

	@Override public void tick() {
		if (!level().isClientSide()) return;
		Player near = null; for (Player p : level().players()) if (p.distanceToSqr(this) < (near == null ? 80 * 80 : near.distanceToSqr(this))) near = p;
		if (near == null) return;
		if (flies.length != entityData.get(COUNT)) hatch(entityData.get(COUNT));
		boolean company = near.distanceToSqr(this) < Mth.square(radius() + 9) && !near.isSpectator();
		for (Fly f : flies) fly(f, company && f.fond ? near : null);
	}

	private void hatch(int n) {
		RandomSource r = RandomSource.create(blockPosition().asLong()); flies = new Fly[n];
		for (int i = 0; i < n; i++) {
			Fly f = flies[i] = new Fly(); double a = r.nextDouble() * 6.283, d = Math.sqrt(r.nextDouble()) * radius();
			f.x = f.ox = f.gx = getX() + Math.cos(a) * d; f.y = f.oy = f.gy = getY() + r.nextDouble() * radius() * .5; f.z = f.oz = f.gz = getZ() + Math.sin(a) * d; f.beat = r.nextFloat() * 6; f.size = .27F + r.nextFloat() * .13F; f.fond = i % 3 == 0;
		}
	}

	private void fly(Fly f, Player to) {
		RandomSource r = random; f.ox = f.x; f.oy = f.y; f.oz = f.z; f.oyaw = f.yaw; f.obeat = f.beat;
		double dx = f.gx - f.x, dy = f.gy - f.y, dz = f.gz - f.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
		if (--f.patience < 0 || d < .3) {
			double a = r.nextDouble() * 6.283, w = to == null ? Math.sqrt(r.nextDouble()) * radius() : .7 + r.nextDouble() * 1.3; f.patience = to == null ? 24 + r.nextInt(50) : 8 + r.nextInt(16);
			f.gx = (to == null ? getX() : to.getX()) + Math.cos(a) * w; f.gz = (to == null ? getZ() : to.getZ()) + Math.sin(a) * w; f.gy = to == null ? getY() + (r.nextDouble() * .75 - .15) * radius() : to.getY() + 1.1 + r.nextDouble() * 1.4;
		}
		double k = to == null ? .011 : .017; d = Math.max(d, .5);
		f.vx = (f.vx + dx / d * k + r.nextGaussian() * .012) * .9; f.vz = (f.vz + dz / d * k + r.nextGaussian() * .012) * .9; f.vy = (f.vy + dy / d * k * .8 + r.nextGaussian() * .008) * .88;
		if (to != null) { double ex = f.x - to.getX(), ey = f.y - to.getEyeY(), ez = f.z - to.getZ(), e = Math.sqrt(ex * ex + ey * ey + ez * ez); if (e < 1.1) { double u = .03 * (1.1 - e) / Math.max(e, .1); f.vx += ex * u; f.vy += ey * u; f.vz += ez * u; } }                  // not into his face
		double lift = Math.sin(f.beat) * .028, nx = f.x + f.vx, ny = f.y + f.vy + lift, nz = f.z + f.vz; BlockPos p = BlockPos.containing(nx, ny, nz);
		if (!level().getBlockState(p).getCollisionShape(level(), p).isEmpty()) { f.vx *= -.6; f.vy = .05; f.vz *= -.6; f.patience = 0; }
		else { f.x = nx; f.y = ny; f.z = nz; }
		double v = Math.sqrt(f.vx * f.vx + f.vz * f.vz); if (v > .01) f.yaw += Mth.clamp(Mth.wrapDegrees((float) Math.toDegrees(Math.atan2(-f.vx, f.vz)) - f.yaw), -14, 14);
		f.beat += (float) (.75 + Math.min(.5, v * 3 + Math.max(0, f.vy) * 5)) * (f.beat % 41 > 36 ? .25F : 1);                // now and then they only glide
	}
}
