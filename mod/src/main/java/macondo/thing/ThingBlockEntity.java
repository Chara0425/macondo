package macondo.thing;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jspecify.annotations.Nullable;

/** The things standing in one block. The list is never changed in place: the threads that build the terrain read it.
 * A thing bigger than its block also takes the free cells it reaches into: those are the same block without things of their own, knowing only where to look (guests). */
public class ThingBlockEntity extends BlockEntity {
	/** A thing to be met in this cell and how far away the block is that holds it. */
	public record Here(ThingBlockEntity host, Body body) {
		public Thing thing() { return body.thing; }
	}

	private volatile List<Thing> things = List.of();
	private volatile Body @Nullable [] bodies = {};
	/** Offsets to the blocks whose things reach in here. */
	private int[] guests = {};
	private volatile @Nullable VoxelShape hard;
	private boolean gone;

	public ThingBlockEntity(BlockPos pos, BlockState state) { super(Things.ENTITY, pos, state); }

	public List<Thing> things() { return things; }

	private static int pack(BlockPos d) { return d.getX() + 512 << 20 | d.getY() + 512 << 10 | d.getZ() + 512; }
	private static BlockPos unpack(int i) { return new BlockPos((i >> 20 & 1023) - 512, (i >> 10 & 1023) - 512, (i & 1023) - 512); }

	// ---------------------------------------------------------------- change
	/** Puts other things in this block, takes and gives back the cells round about; an empty block goes away. */
	public void set(List<Thing> l) {
		Set<BlockPos> before = reach(); int was = shine(things); load(l); Set<BlockPos> now = reach(); setChanged(); if (level == null) return;
		for (BlockPos d : before) if (!now.contains(d) && level.getBlockEntity(worldPosition.offset(d)) instanceof ThingBlockEntity e) e.leave(worldPosition);
		for (BlockPos d : now) if (!before.contains(d)) {
			BlockPos p = worldPosition.offset(d); BlockState s = level.getBlockState(p); boolean water = s.is(Blocks.WATER) && s.getFluidState().isSource();
			if (s.isAir() || water) level.setBlock(p, Things.BLOCK.defaultBlockState().setValue(ThingBlock.WATERLOGGED, water), Block.UPDATE_ALL);
			if (level.getBlockEntity(p) instanceof ThingBlockEntity e) { int k = pack(worldPosition.subtract(p)); if (Arrays.stream(e.guests).noneMatch(i -> i == k)) { e.guests = Arrays.copyOf(e.guests, e.guests.length + 1); e.guests[e.guests.length - 1] = k; e.tell(); } }
		}
		for (BlockPos d : now) if (before.contains(d) && level.getBlockEntity(worldPosition.offset(d)) instanceof ThingBlockEntity e) e.hard = null;
		if (empty()) return; BlockState s = getBlockState(); int light = shine(things), had = s.getValue(ThingBlock.LIGHT); if (light > had || was == had && light < had) level.setBlock(worldPosition, s.setValue(ThingBlock.LIGHT, light), Block.UPDATE_ALL);
		tell();
	}

	public void add(Thing t) { List<Thing> l = new ArrayList<>(things); l.add(t); set(l); }
	public void remove(Thing t) { List<Thing> l = new ArrayList<>(things); for (int i = 0; i < l.size(); i++) if (l.get(i) == t) { l.remove(i); break; } set(l); }
	public void replace(Thing t, Thing by) { List<Thing> l = new ArrayList<>(things); l.replaceAll(q -> q == t ? by : q); set(l); }

	private static int shine(List<Thing> l) { int i = 0; for (Thing t : l) if (Catalog.ALL.get(t.kind()) instanceof Catalog.Entry e) i = Math.max(i, e.light()); return i; }

	private Set<BlockPos> reach() { Set<BlockPos> s = new LinkedHashSet<>(); for (Thing t : things) if (t.wide() && t.box().stream().anyMatch(v -> v < -.13F || v > 1.13F)) for (Body b : bodies()) if (b.thing == t) s.addAll(b.cells()); return s; }

	private void tell() { hard = null; setChanged(); if (level != null) level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_ALL); }

	private void leave(BlockPos host) { int k = pack(host.subtract(worldPosition)); guests = Arrays.stream(guests).filter(i -> i != k).toArray(); if (!gone && !empty()) tell(); }

	/** Something next door has changed. Commands like /fill take blocks away without a word, so a cell that only guests reach into looks whether they are still there. */
	void check() {
		if (level == null || !things.isEmpty() || guests.length == 0) return; int[] g = Arrays.stream(guests).filter(i -> level.getBlockEntity(worldPosition.offset(unpack(i))) instanceof ThingBlockEntity).toArray(); if (g.length == guests.length) return;
		guests = g; if (!empty()) tell();
	}

	/** Takes the block away when nothing is left in it. */
	private boolean empty() {
		if (!things.isEmpty() || guests.length > 0 || level == null) return false;
		level.setBlock(worldPosition, getBlockState().getValue(ThingBlock.WATERLOGGED) ? Fluids.WATER.getSource(false).createLegacyBlock() : Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL); return true;
	}

	/** The block is taken away from outside: its things leave their other cells, things reaching in here fall down. */
	@Override public void preRemoveSideEffects(BlockPos pos, BlockState s) {
		if (gone || level == null) return; gone = true; List<Here> in = here(); int[] g = guests; guests = new int[0];
		for (BlockPos d : reach()) if (level.getBlockEntity(pos.offset(d)) instanceof ThingBlockEntity e) e.leave(pos);
		if (g.length > 0) for (Here h : in) if (h.host != this && h.body.cells().contains(pos.subtract(h.host.worldPosition))) { Block.popResource(level, pos, ThingItem.stackOf(h.thing())); h.host.remove(h.thing()); }
	}

	private void load(List<Thing> l) { things = List.copyOf(l); bodies = null; hard = null; }

	private Body[] bodies() { Body[] b = bodies; if (b == null) { List<Thing> l = things; b = new Body[l.size()]; for (int i = 0; i < b.length; i++) b[i] = new Body(l.get(i), ThingItem.fitted(l.get(i))); bodies = b; } return b; }

	// ---------------------------------------------------------------- what is where
	/** Everything to be met in this cell, its own things first. */
	public List<Here> here() {
		List<Here> l = new ArrayList<>(things.size() + guests.length); for (Body b : bodies()) l.add(new Here(this, b));
		if (level != null) for (int g : guests) if (level.getBlockEntity(worldPosition.offset(unpack(g))) instanceof ThingBlockEntity e) for (Body b : e.bodies()) if (b.thing.wide() && b.cells().contains(worldPosition.subtract(e.worldPosition))) l.add(new Here(e, b));
		return l;
	}

	Vec3 shift(ThingBlockEntity host) { return Vec3.atLowerCornerOf(host.worldPosition.subtract(worldPosition)); }

	/** For a player looking at it. */
	VoxelShape pointed(boolean answering) {
		AABB a = null; for (Here h : here()) if (!answering || !h.thing().click().isEmpty()) { AABB b = h.body.bounds.move(shift(h.host)); a = a == null ? b : a.minmax(b); }
		return a == null ? Shapes.empty() : new Pointed(this, a, answering);
	}

	/** For everything else that looks; never empty, the game takes its measure while the block is being broken. */
	VoxelShape outline() { VoxelShape s = Shapes.empty(); for (Here h : here()) s = Shapes.or(s, Shapes.create(h.body.bounds.move(shift(h.host)))); return s.isEmpty() ? Shapes.block() : s; }

	/** What one bumps into in this cell. */
	VoxelShape hard() {
		VoxelShape s = hard; if (s != null) return s; s = Shapes.empty(); boolean all = true; AABB cell = new AABB(0, 0, 0, 1, 1, 1);
		if (level != null) for (int g : guests) all &= level.getBlockEntity(worldPosition.offset(unpack(g))) instanceof ThingBlockEntity;
		for (Here h : here()) if (h.thing().is(Thing.HARD)) { Vec3 o = shift(h.host); for (AABB b : h.body.solid()) { AABB q = b.move(o); if (q.intersects(cell)) s = Shapes.joinUnoptimized(s, Shapes.create(q.intersect(cell)), BooleanOp.OR); } }
		s = s.optimize(); if (all) hard = s; return s;
	}

	/** The thing nearest to a point in the world. */
	public @Nullable Here at(Vec3 hit, boolean answering) {
		Here best = null; double d = 1e9;
		for (Here h : here()) if (!answering || !h.thing().click().isEmpty()) { double q = h.body.distance(hit.subtract(Vec3.atLowerCornerOf(h.host.worldPosition))) + (h.thing().pieces().isEmpty() ? .01 : 0); if (q < d - 1e-6) { d = q; best = h; } }
		return best;
	}

	// ---------------------------------------------------------------- storage
	@Override protected void saveAdditional(ValueOutput out) { super.saveAdditional(out); out.store("T", Thing.CODEC.listOf(), things); if (guests.length > 0) out.putIntArray("R", guests); }

	@Override protected void loadAdditional(ValueInput in) {
		super.loadAdditional(in); boolean live = level != null && level.isClientSide(); Set<BlockPos> r = live ? reach() : Set.of(); load(in.read("T", Thing.CODEC.listOf()).orElse(List.of())); guests = in.getIntArray("R").orElse(new int[0]); if (!live) return;
		r.addAll(reach()); for (BlockPos d : r) if (level.getBlockEntity(worldPosition.offset(d)) instanceof ThingBlockEntity e) e.hard = null;
		level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_ALL);
	}

	@Override public ClientboundBlockEntityDataPacket getUpdatePacket() { return ClientboundBlockEntityDataPacket.create(this); }
	@Override public CompoundTag getUpdateTag(HolderLookup.Provider p) { return saveCustomOnly(p); }
}
