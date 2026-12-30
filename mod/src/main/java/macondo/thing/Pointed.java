package macondo.thing;

import it.unimi.dsi.fastutil.doubles.DoubleArrayList;
import it.unimi.dsi.fastutil.doubles.DoubleList;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.BitSetDiscreteVoxelShape;
import net.minecraft.world.phys.shapes.DiscreteVoxelShape;
import net.minecraft.world.phys.shapes.VoxelShape;

/** What a player's look meets in a cell: the things in it as they stand, also those turned askew or reaching in from next door. */
final class Pointed extends VoxelShape {
	private final AABB box; private final ThingBlockEntity cell; private final boolean answering;

	private static DiscreteVoxelShape one() { BitSetDiscreteVoxelShape s = new BitSetDiscreteVoxelShape(1, 1, 1); s.fill(0, 0, 0); return s; }

	Pointed(ThingBlockEntity cell, AABB box, boolean answering) { super(one()); this.cell = cell; this.box = box; this.answering = answering; }

	@Override public DoubleList getCoords(Direction.Axis a) { return DoubleArrayList.wrap(new double[] {box.min(a), box.max(a)}); }

	/** Is this part of a thing met in another cell on the way? A cup's cell knows nothing of the table top that reaches into it by a finger's breadth. */
	private boolean elsewhere(Body b, BlockPos p) {
		if (cell.getLevel() == null) return false; if (cell.getLevel().getBlockEntity(p) instanceof ThingBlockEntity e) return e.here().stream().anyMatch(q -> q.thing() == b.thing); return !cell.getLevel().getBlockState(p).getCollisionShape(cell.getLevel(), p).isEmpty();
	}

	@Override public BlockHitResult clip(Vec3 from, Vec3 to, BlockPos pos) {
		Vec3 a = from.subtract(pos.getX(), pos.getY(), pos.getZ()), b = to.subtract(pos.getX(), pos.getY(), pos.getZ()); double best = 2; Direction side = null;
		for (ThingBlockEntity.Here h : cell.here()) {
			if (answering && h.body().thing.click().isEmpty()) continue; Vec3 o = cell.shift(h.host()); Body.Hit q = h.body().hit(a.subtract(o), b.subtract(o)); if (q == null || q.way() >= best) continue;
			Vec3 p = a.lerp(b, q.way()); BlockPos in = BlockPos.containing(p.subtract(q.side().getStepX() * .002, q.side().getStepY() * .002, q.side().getStepZ() * .002));
			if (!in.equals(BlockPos.ZERO) && elsewhere(h.body(), in.offset(pos))) continue;
			best = q.way(); side = q.side();
		}
		return side == null ? null : new BlockHitResult(from.lerp(to, best), side, pos, false);
	}
}
