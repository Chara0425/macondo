package macondo.thing;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** The space a thing takes up, worked out once from its boxes: relative to its block, as they stand after the turn. */
public final class Body {
	public final Thing thing;
	/** Before the turn. */
	public final AABB[] boxes; private final AABB[] hard;
	public final AABB bounds;
	private final double cx, cz, cos, sin;
	private final boolean straight;
	private List<AABB> solid;

	public Body(Thing t) { this(t, t); }

	/** The boxes are those of another thing standing in the same place. */
	Body(Thing own, Thing t) {
		thing = own; List<Float> b = t.box(); boxes = boxes(t.parts().isEmpty() || t.is(Thing.LOOSE) ? b : t.parts()); hard = t.is(Thing.LOOSE) && !t.parts().isEmpty() ? boxes(t.parts()) : boxes;
		cx = (b.get(0) + b.get(3)) / 2; cz = (b.get(2) + b.get(5)) / 2; double r = Math.toRadians(t.yaw()); straight = Math.abs(t.yaw() / 90 - Math.round(t.yaw() / 90)) < .01; cos = straight ? Math.round(Math.cos(r)) : Math.cos(r); sin = straight ? Math.round(Math.sin(r)) : Math.sin(r);
		AABB s = null; for (AABB a : boxes) { AABB q = turned(a); s = s == null ? q : s.minmax(q); } bounds = s;
	}

	private static AABB[] boxes(List<Float> h) {
		AABB[] l = new AABB[h.size() / 6];
		for (int i = 0; i < l.length; i++) { AABB a = new AABB(h.get(i * 6), h.get(i * 6 + 1), h.get(i * 6 + 2), h.get(i * 6 + 3), h.get(i * 6 + 4), h.get(i * 6 + 5)); double e = .03; l[i] = a.getXsize() < e || a.getYsize() < e || a.getZsize() < e ? a.inflate(e / 2) : a; }  // thin things can still be pointed at
		return l;
	}

	public double middleX() { return cx; }
	public double middleZ() { return cz; }

	private Vec3 out(double x, double y, double z) { x -= cx; z -= cz; return new Vec3(cx + x * cos - z * sin, y, cz + x * sin + z * cos); }
	private Vec3 in(Vec3 p) { double x = p.x - cx, z = p.z - cz; return new Vec3(cx + x * cos + z * sin, p.y, cz - x * sin + z * cos); }
	private AABB turned(AABB a) { Vec3 p = out(a.minX, a.minY, a.minZ), q = out(a.maxX, a.maxY, a.maxZ), r = out(a.minX, 0, a.maxZ), s = out(a.maxX, 0, a.minZ); return new AABB(Math.min(Math.min(p.x, q.x), Math.min(r.x, s.x)), a.minY, Math.min(Math.min(p.z, q.z), Math.min(r.z, s.z)), Math.max(Math.max(p.x, q.x), Math.max(r.x, s.x)), a.maxY, Math.max(Math.max(p.z, q.z), Math.max(r.z, s.z))); }

	/** Straight boxes that fill it; what stands askew is cut into strips. */
	public List<AABB> solid() {
		if (solid != null) return solid; List<AABB> l = new ArrayList<>();
		for (AABB a : hard) {
			AABB o = turned(a); if (straight) { l.add(o); continue; }
			Vec3[] c = {out(a.minX, 0, a.minZ), out(a.maxX, 0, a.minZ), out(a.maxX, 0, a.maxZ), out(a.minX, 0, a.maxZ)}; double step = .125;
			for (double z = Math.floor(o.minZ / step) * step; z < o.maxZ; z += step) {
				double m = Mth.clamp(z + step / 2, o.minZ + 1e-4, o.maxZ - 1e-4), lo = 1e9, hi = -1e9;
				for (int i = 0; i < 4; i++) { Vec3 p = c[i], q = c[(i + 1) % 4]; if (p.z <= m != q.z <= m) { double x = p.x + (q.x - p.x) * (m - p.z) / (q.z - p.z); lo = Math.min(lo, x); hi = Math.max(hi, x); } }
				if (hi > lo) l.add(new AABB(lo, a.minY, z, hi, a.maxY, z + step));
			}
		}
		return solid = List.copyOf(l);
	}

	/** Where a line from a to b (relative to the block) first meets it: {share of the way, side}, or null. */
	public Hit hit(Vec3 a, Vec3 b) {
		Vec3 p = in(a), d = in(b).subtract(p); double best = 2; int side = -1; double[] o = {p.x, p.y, p.z}, v = {d.x, d.y, d.z};
		for (AABB q : boxes) {
			double t0 = 0, t1 = 1; int s = -1; double[] lo = {q.minX, q.minY, q.minZ}, hi = {q.maxX, q.maxY, q.maxZ}; boolean miss = false;
			for (int i = 0; i < 3; i++) {
				if (Math.abs(v[i]) < 1e-9) { if (o[i] < lo[i] || o[i] > hi[i]) { miss = true; break; } continue; }
				double u = ((v[i] > 0 ? lo[i] : hi[i]) - o[i]) / v[i], w = ((v[i] > 0 ? hi[i] : lo[i]) - o[i]) / v[i]; if (u > t0) { t0 = u; s = i * 2 + (v[i] > 0 ? 0 : 1); } t1 = Math.min(t1, w);
			}
			if (!miss && t0 <= t1 && s >= 0 && t0 < best) { best = t0; side = s; }
		}
		if (side < 0) return null; if (side == 2) return new Hit(best, Direction.DOWN); if (side == 3) return new Hit(best, Direction.UP);
		double nx = side == 0 ? -1 : side == 1 ? 1 : 0, nz = side == 4 ? -1 : side == 5 ? 1 : 0; return new Hit(best, Direction.getApproximateNearest(nx * cos - nz * sin, 0, nx * sin + nz * cos));
	}

	public record Hit(double way, Direction side) {}

	/** How far a point is from it. */
	public double distance(Vec3 p) { Vec3 q = in(p); double d = 1e9; for (AABB a : boxes) d = Math.min(d, a.distanceToSqr(q)); return d; }

	/** The cells it reaches into, without its own: only what goes in for more than two pixels counts. */
	public List<BlockPos> cells() {
		double e = .13; if (bounds.minX > -e && bounds.minY > -e && bounds.minZ > -e && bounds.maxX < 1 + e && bounds.maxY < 1 + e && bounds.maxZ < 1 + e) return List.of(); List<BlockPos> l = new ArrayList<>();
		for (AABB a : solid()) for (BlockPos p : BlockPos.betweenClosed(Mth.floor(a.minX + e), Mth.floor(a.minY + e), Mth.floor(a.minZ + e), Mth.floor(Math.max(a.maxX - e, a.minX + e)), Mth.floor(Math.max(a.maxY - e, a.minY + e)), Mth.floor(Math.max(a.maxZ - e, a.minZ + e)))) if (!p.equals(BlockPos.ZERO) && !l.contains(p)) l.add(p.immutable());
		return l;
	}
}
