package macondo.thing;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import macondo.thing.Catalog.Entry;
import macondo.thing.Catalog.Mount;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.locale.Language;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.joml.Matrix4f;
import org.jspecify.annotations.Nullable;

/** A piece of furniture in the hand. Big pieces are put down on the grid, with their back to the wall one clicks or their front to the player; small ones exactly where one points. Sneaking does it the other way round. */
public class ThingItem extends Item {
	/** Empty for the bundle, which holds whatever was picked up. */
	public final String kind;

	public ThingItem(String kind, Properties p) { super(p); this.kind = kind; }

	public static @Nullable Thing thingOf(ItemStack s) {
		Thing t = s.get(Things.THING); if (t != null) return t;
		return s.getItem() instanceof ThingItem i && Catalog.ALL.get(i.kind) instanceof Entry e ? e.thing() : null;
	}

	private static boolean picture(Thing t) { return !t.pieces().isEmpty() && t.pieces().getFirst().model().startsWith("p/"); }
	private static Mount mountOf(Thing t) { Entry e = Catalog.ALL.get(t.kind()); return e != null ? e.mount() : picture(t) ? Mount.WALL : Mount.FLOOR; }
	public static SoundType sound(Thing t) { Entry e = Catalog.ALL.get(t.kind()); return e == null ? SoundType.WOOD : e.sound(); }

	// ---------------------------------------------------------------- picking up
	/** The thing as an item: a plain one if it is as in the catalogue, wherever and however big it stood; otherwise with its own shape kept. */
	public static ItemStack stackOf(Thing t) {
		for (Entry e : Catalog.family(t.kind())) if (same(t, e)) return new ItemStack(Things.ITEMS.get(e.id()));
		Item i = Things.ITEMS.get(t.kind()); ItemStack s = new ItemStack(i == null ? Things.BUNDLE : i); s.set(Things.THING, homed(t)); return s;
	}

	private static Matrix4f placing(Thing t, Thing home) { return t.pieces().getFirst().matrix().mul(home.pieces().getFirst().matrix().invert()); }

	private static boolean same(Thing t, Entry e) {
		List<Piece> a = t.pieces(), b = e.thing().pieces(); if (a.isEmpty() || a.size() != b.size() && a.size() != e.shown()) return false;
		for (int i = 0; i < a.size(); i++) if (!a.get(i).model().equals(b.get(i).model())) return false;
		Matrix4f m = placing(t, e.thing()); float k = (float) Math.cbrt(m.determinant3x3()); if (!(k > .85F && k < 1.18F) || Math.abs(m.m11() - k) > .03F || Math.abs(m.m01()) + Math.abs(m.m21()) + Math.abs(m.m10()) + Math.abs(m.m12()) > .03F || Math.abs(m.m00() - m.m22()) > .03F) return false;
		for (int i = 0; i < a.size(); i++) { float[] p = a.get(i).at(), q = b.get(i).moved(m).at(); for (int j = 0; j < 12; j++) if (Math.abs(p[j] - q[j]) > .05F) return false; }
		return true;
	}

	/** The same thing with the finer boxes of the catalogue, if it is one of those there and came without (the map's builder writes only the outer one). */
	static Thing fitted(Thing t) {
		if (!t.parts().isEmpty() || t.yaw() != 0 || t.kind().isEmpty()) return t;
		for (Entry e : Catalog.family(t.kind())) if (!e.thing().parts().isEmpty() && same(t, e)) return e.thing().moved(placing(t, e.thing()));
		return t;
	}

	/** Moved so that it stands as the things in the catalogue do. */
	private static Thing homed(Thing t) {
		Entry e = Catalog.ALL.get(t.kind()); Mount w = mountOf(t); boolean known = e != null && !e.thing().pieces().isEmpty() && !t.pieces().isEmpty(); double a = 0; List<Float> b = t.box();
		if (known) { Matrix4f m = placing(t, e.thing()); a = Math.atan2(-m.m02(), m.m00()); } else if (picture(t)) { float[] p = t.pieces().getFirst().at(); a = Math.atan2(p[2], p[10]); }
		double x = (b.get(0) + b.get(3)) / 2, z = (b.get(2) + b.get(5)) / 2, wide = b.get(3) - b.get(0), deep = b.get(5) - b.get(2), h = b.get(4) - b.get(1), c = Math.abs(Math.cos(a)), s = Math.abs(Math.sin(a)), q = c * c - s * s;
		if (t.yaw() == 0) { double u = Math.abs(q) > .2 ? (wide * c - deep * s) / q : (wide + deep) / 2 / (c + s), v = Math.abs(q) > .2 ? (deep * c - wide * s) / q : u; wide = Math.max(u, .02); deep = Math.max(v, .02); }      // a straight box round something askew is too big: back to its own size
		double hx = 0, hz = w == Mount.WALL ? deep / 2 : 0, hy = w == Mount.FLOOR ? h / 2 : w == Mount.CEILING ? -h / 2 : 0; if (known && w == Mount.FLOOR) { List<Float> k = e.thing().box(); hx = (k.get(0) + k.get(3)) / 2; hz = (k.get(2) + k.get(5)) / 2; }
		Matrix4f m = new Matrix4f().translate((float) hx, (float) (hy - (b.get(1) + b.get(4)) / 2), (float) hz).rotateY((float) -a).translate((float) -x, 0, (float) -z); List<Piece> l = new ArrayList<>(); for (Piece p : t.pieces()) l.add(p.moved(m));
		return new Thing(t.kind(), List.copyOf(l), List.of((float) (hx - wide / 2), (float) (hy - h / 2), (float) (hz - deep / 2), (float) (hx + wide / 2), (float) (hy + h / 2), (float) (hz + deep / 2)), t.click(), t.flags() & (Thing.HARD | Thing.LOOSE));
	}

	/** The thing in a cell that a player looks at. */
	private static ThingBlockEntity.@Nullable Here looked(Player p, BlockPos pos, ThingBlockEntity e) {
		Vec3 eye = p.getEyePosition(); BlockHitResult hit = e.pointed(false).clip(eye, eye.add(p.getViewVector(1).scale(p.blockInteractionRange() + 1)), pos); return e.at(hit == null ? Vec3.atCenterOf(pos) : hit.getLocation(), false);
	}

	/** What the middle mouse button takes: the thing looked at. */
	static @Nullable ItemStack picked(Player p, BlockPos pos) { return p.level().getBlockEntity(pos) instanceof ThingBlockEntity e && looked(p, pos, e) instanceof ThingBlockEntity.Here h && !h.thing().pieces().isEmpty() ? stackOf(h.thing()) : null; }

	/** Takes the thing a player looks at out of a cell and, unless he creates things out of nothing, lets it fall as an item. False if there is nothing to take. */
	public static boolean take(Level l, Player p, BlockPos pos) {
		if (!(l.getBlockEntity(pos) instanceof ThingBlockEntity e)) return false;
		ThingBlockEntity.Here h = looked(p, pos, e); if (h == null) return false; Thing t = h.thing(); if (t.is(Thing.FIXED) && !p.isCreative()) return true;
		AABB b = h.body().bounds.move(h.host().getBlockPos()); h.host().remove(t); if (!(l instanceof ServerLevel s) || t.pieces().isEmpty()) return true;
		Vec3 m = b.getCenter(); ItemStack i = stackOf(t); SoundType q = sound(t); l.playSound(null, m.x, m.y, m.z, q.getBreakSound(), SoundSource.BLOCKS, (q.getVolume() + 1) / 2, q.getPitch() * .9F); l.gameEvent(p, GameEvent.BLOCK_DESTROY, pos);
		s.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, i), m.x, m.y, m.z, 10 + (int) Math.min(30, b.getSize() * 12), b.getXsize() / 4, b.getYsize() / 4, b.getZsize() / 4, .04);
		if (!p.preventsBlockDrops() && !t.is(Thing.FIXED)) Block.popResource(l, BlockPos.containing(m), i); return true;
	}

	// ---------------------------------------------------------------- turning
	/** A quarter turn for what stands on the grid, a sixteenth for the rest. The same thing if it cannot be turned, null if there is no room for that. */
	static @Nullable Thing turned(Level l, BlockPos at, Thing t) {
		if (mountOf(t) == Mount.WALL) return t; Entry e = Catalog.ALL.get(t.kind()); Body b = new Body(t); float x = (float) b.middleX(), z = (float) b.middleZ(); boolean grid = e != null && e.cells().size() == 2 && t.yaw() % 90 < .01;
		Matrix4f m = new Matrix4f().translate(x, 0, z).rotateY((float) Math.toRadians(grid ? -90 : -22.5)).translate(-x, 0, -z);
		if (!grid || (e.cells().get(0) + e.cells().get(1)) % 2 == 0) { Thing n = t.moved(m); return room(l, n, at, t) ? n : null; }
		for (int i = 0; i < 4; i++) {                                                 // two by one: back onto the grid, and not out of the block that holds it
			Thing n = t.moved(new Matrix4f().translation(i % 2 == 0 ? .5F : -.5F, 0, i < 2 ? .5F : -.5F).mul(m)); AABB q = new Body(n).bounds; if (q.minX < .5 && q.maxX > .5 && q.minZ < .5 && q.maxZ > .5 && room(l, n, at, t)) return n;
		}
		return null;
	}

	// ---------------------------------------------------------------- putting down
	/** Where it would stand now: the block that holds it and the thing in place; or why it cannot. */
	private record Place(BlockPos at, @Nullable Thing thing, String why) {}

	private static Place no(String why) { return new Place(BlockPos.ZERO, null, why); }

	private static boolean room(Level l, Thing t, BlockPos at) {
		if (!t.is(Thing.HARD)) return true; for (AABB a : new Body(t).solid()) { AABB b = a.move(at).deflate(.07); if (b.getXsize() > 0 && b.getYsize() > 0 && b.getZsize() > 0 && !l.noBlockCollision(null, b)) return false; }
		return true;
	}

	/** The same for a thing that stands there already and is not to be in its own way. */
	private static boolean room(Level l, Thing t, BlockPos at, Thing own) {
		if (!t.is(Thing.HARD)) return true; for (AABB a : new Body(t).solid()) {
			AABB b = a.move(at).deflate(.07); if (b.getXsize() <= 0 || b.getYsize() <= 0 || b.getZsize() <= 0) continue;
			for (BlockPos q : BlockPos.betweenClosed(b)) {
				if (!(l.getBlockEntity(q) instanceof ThingBlockEntity e)) { if (Shapes.joinIsNotEmpty(l.getBlockState(q).getCollisionShape(l, q).move(q), Shapes.create(b), BooleanOp.AND)) return false; continue; }
				for (ThingBlockEntity.Here h : e.here()) if (h.thing() != own && h.thing().is(Thing.HARD)) for (AABB s : h.body().solid()) if (s.move(h.host().getBlockPos()).intersects(b)) return false;
			}
		}
		return true;
	}

	private static boolean open(Level l, BlockPos p) { BlockState s = l.getBlockState(p); return s.is(Things.BLOCK) || s.canBeReplaced(); }

	private static Matrix4f stand(double x, double y, double z, float yaw) { return new Matrix4f().translate((float) x, (float) y, (float) z).rotateY((float) Math.toRadians(-yaw)); }

	private Place place(UseOnContext c, Thing t) {
		Level l = c.getLevel(); Player p = c.getPlayer(); Direction f = c.getClickedFace(); Vec3 h = c.getClickLocation(); Entry e = Catalog.ALL.get(t.kind()); Mount m = mountOf(t); boolean sneak = p != null && p.isSecondaryUseActive(), wall = f.getAxis().isHorizontal();
		if (m == Mount.WALL && !wall) return no("wall"); if (m == Mount.CEILING && f != Direction.DOWN) return no("ceiling"); if (m == Mount.FLOOR && f == Direction.DOWN) return no("floor");
		BlockPos at = BlockPos.containing(h.x + f.getStepX() * .01, h.y + f.getStepY() * .01, h.z + f.getStepZ() * .01); if (!wall && l.getBlockState(c.getClickedPos()).canBeReplaced()) { at = c.getClickedPos(); h = new Vec3(h.x, at.getY(), h.z); } if (!open(l, at)) return no("room");
		boolean grid = e != null && e.cells().size() == 2 && !sneak; float look = c.getRotation() + 180, yaw = wall ? f.toYRot() : Mth.wrapDegrees(grid ? Math.round(look / 90) * 90 : Math.round(look / 22.5F) * 22.5F); if (m == Mount.FLOOR && !wall && !sneak && atTable(l, t, e, at, Direction.fromYRot(yaw).getOpposite())) yaw = Mth.wrapDegrees(Math.round(yaw / 90) * 90 + 180);
		if (m == Mount.WALL) return onWall(l, t, e, f, h, at, yaw, grid, sneak);
		if (m == Mount.CEILING) { double x = sneak ? Math.round(h.x * 16) / 16. : at.getX() + .5, z = sneak ? Math.round(h.z * 16) / 16. : at.getZ() + .5; return new Place(at, t.moved(stand(x - at.getX(), h.y - at.getY(), z - at.getZ(), yaw)), ""); }
		if (wall) for (BlockPos q = at; at.getY() - q.getY() < 4 && open(l, q); q = q.below()) if (!l.getBlockState(q.below()).getCollisionShape(l, q.below()).isEmpty()) { at = q; break; }          // clicked at eye level: down to the floor
		double y = h.y; if (wall) { y = at.getY(); double low = l.getBlockState(at.below()).getCollisionShape(l, at.below()).max(Direction.Axis.Y); if (low > .1 && low < 1) y += low - 1; }
		if (grid) {
			boolean across = Math.round(yaw / 90) % 2 != 0; int w = e.cells().get(0), d = e.cells().get(1); Direction front = Direction.fromYRot(yaw), side = front.getCounterClockWise(); double u = side.getAxis() == Direction.Axis.X ? h.x - at.getX() : h.z - at.getZ(); boolean more = side.getAxisDirection() == Direction.AxisDirection.POSITIVE ? u > .5 : u < .5;
			List<Integer> along = new ArrayList<>(); for (int i = 0; i < w; i++) along.add(i); double mid = (w - 1) / 2. + (w % 2 == 0 ? more ? -.1 : .1 : 0); along.sort((i, j) -> Double.compare(Math.abs(i - mid), Math.abs(j - mid)));
			for (int k = 0; k < d; k++) for (int i : along) {                              // which of its cells is the one clicked: seen from its left end, and from its front or, at a wall, its back
				int deep = wall ? k : -k; double x = at.getX() + .5 + side.getStepX() * ((w - 1) / 2. - i) + front.getStepX() * ((wall ? 1 : -1) * (d - 1) / 2. - deep), z = at.getZ() + .5 + side.getStepZ() * ((w - 1) / 2. - i) + front.getStepZ() * ((wall ? 1 : -1) * (d - 1) / 2. - deep);
				Thing r = t.moved(stand(x - at.getX(), y - at.getY(), z - at.getZ(), yaw)); if (room(l, r, at)) return new Place(at, r, "");
			}
			return no("room");
		}
		double x = Math.round(h.x * 16) / 16., z = Math.round(h.z * 16) / 16.; if (sneak && (e == null || e.cells().isEmpty())) { x = at.getX() + .5; z = at.getZ() + .5; }
		Thing r = t.moved(stand(x - at.getX(), y - at.getY(), z - at.getZ(), yaw)); AABB b = new Body(r).bounds; float dx = 0, dz = 0;       // out of the walls next to it
		if (b.minX < 0 && full(l, at.west())) dx = (float) -b.minX; else if (b.maxX > 1 && full(l, at.east())) dx = (float) (1 - b.maxX);
		if (b.minZ < 0 && full(l, at.north())) dz = (float) -b.minZ; else if (b.maxZ > 1 && full(l, at.south())) dz = (float) (1 - b.maxZ);
		if (dx != 0 || dz != 0) r = r.moved(new Matrix4f().translation(dx, 0, dz)); return room(l, r, at) ? new Place(at, r, "") : no("room");
	}

	/** A seat put down before a table looks at the table, not at whoever carries it. */
	private static boolean atTable(Level l, Thing t, @Nullable Entry e, BlockPos at, Direction away) {
		if (e == null || !e.group().equals("seat") || e.cells().size() == 2 && e.cells().get(1) > 1 || !(l.getBlockEntity(at.relative(away)) instanceof ThingBlockEntity b)) return false;
		VoxelShape s = b.hard(); return !s.isEmpty() && s.max(Direction.Axis.Y) > .6 && !(l.getBlockEntity(at.relative(away).above()) instanceof ThingBlockEntity c && !c.hard().isEmpty());
	}

	private static boolean full(Level l, BlockPos p) { return !l.getBlockState(p).is(Things.BLOCK) && l.getBlockState(p).isCollisionShapeFullBlock(l, p); }

	private static double grid(double v, int n) { return n % 2 != 0 ? Math.floor(v) + .5 : Math.round(v); }

	private Place onWall(Level l, Thing t, @Nullable Entry e, Direction f, Vec3 h, BlockPos at, float yaw, boolean grid, boolean sneak) {
		boolean alongX = f.getAxis() == Direction.Axis.Z; double u = alongX ? h.x : h.z, y = h.y;
		if (grid) { u = grid(u, e.cells().get(0)); y = grid(y, e.cells().get(1)); } else if (sneak && (e == null || e.cells().isEmpty())) { u = Math.floor(u) + .5; y = Math.floor(y) + .5; } else { u = Math.round(u * 8) / 8.; y = Math.round(y * 8) / 8.; }
		Vec3 m = new Vec3(alongX ? u : h.x, y, alongX ? h.z : u); BlockPos mid = BlockPos.containing(m.x + f.getStepX() * .01, m.y - .01, m.z + f.getStepZ() * .01); if (open(l, mid)) at = mid;
		return new Place(at, t.moved(stand(m.x - at.getX(), m.y - at.getY(), m.z - at.getZ(), yaw)), "");
	}

	@Override public InteractionResult useOn(UseOnContext c) {
		ItemStack i = c.getItemInHand(); Thing t = thingOf(i); Player p = c.getPlayer(); Level l = c.getLevel(); if (t == null) return InteractionResult.PASS; Place q = place(c, t);
		if (q.thing == null) { if (p != null && l.isClientSide()) p.displayClientMessage(Component.translatable("macondo.hint." + q.why), true); return InteractionResult.FAIL; }
		BlockPos at = q.at; BlockState s = l.getBlockState(at); boolean mine = s.is(Things.BLOCK); if (p != null && !p.mayUseItemAt(at, c.getClickedFace(), i)) return InteractionResult.FAIL;
		if (q.thing.is(Thing.HARD)) for (AABB b : new Body(q.thing).solid()) if (!l.isUnobstructed(null, Shapes.create(b.move(at).deflate(.02)))) return InteractionResult.FAIL;
		if (mine && l.getBlockEntity(at) instanceof ThingBlockEntity b && b.things().size() >= 24) return InteractionResult.FAIL;
		if (!l.isClientSide()) {
			if (!mine) l.setBlock(at, Things.BLOCK.defaultBlockState().setValue(ThingBlock.WATERLOGGED, l.getFluidState(at).getType() == Fluids.WATER), Block.UPDATE_ALL); if (!(l.getBlockEntity(at) instanceof ThingBlockEntity b)) return InteractionResult.FAIL;
			b.add(q.thing); SoundType o = sound(t); l.playSound(null, at, o.getPlaceSound(), SoundSource.BLOCKS, (o.getVolume() + 1) / 2, o.getPitch() * .9F); l.gameEvent(p, GameEvent.BLOCK_PLACE, at); i.consume(1, p);
		}
		return InteractionResult.SUCCESS;
	}

	// ---------------------------------------------------------------- words
	@Override public Component getName(ItemStack s) {
		if (!kind.isEmpty()) return super.getName(s);
		Thing t = s.get(Things.THING); return t == null || t.kind().isEmpty() ? super.getName(s) : Component.translatableWithFallback("item.macondo." + t.kind(), super.getName(s).getString());
	}

	@Override public void appendHoverText(ItemStack s, TooltipContext c, TooltipDisplay d, Consumer<Component> out, TooltipFlag f) {
		String k = "item.macondo." + kind + ".note"; if (Language.getInstance().has(k)) out.accept(Component.translatable(k).withStyle(ChatFormatting.GRAY));
	}
}
