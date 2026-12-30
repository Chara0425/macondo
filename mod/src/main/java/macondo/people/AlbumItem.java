package macondo.people;

import java.util.function.Consumer;
import macondo.people.Look.Stance;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;

/** The daguerreotype album. Use: leaf through it and take a picture out; use on the ground: the one in the picture steps out (sneaking: and sits down); sneak-use on a person: back into the album. */
public class AlbumItem extends Item {
	/** Opens the album; set by the game's client. */
	public static Consumer<InteractionHand> opened = h -> {};

	public AlbumItem(Properties p) { super(p); }

	public static ItemStack with(Look l) { ItemStack s = new ItemStack(PeopleInit.ALBUM); s.set(PeopleInit.PICTURE, l); return s; }

	@Override public InteractionResult use(Level l, Player p, InteractionHand h) { if (l.isClientSide()) opened.accept(h); return InteractionResult.CONSUME; }

	@Override public InteractionResult useOn(UseOnContext c) {
		ItemStack s = c.getItemInHand(); Look k = s.get(PeopleInit.PICTURE); if (k == null) return InteractionResult.PASS;
		if (c.getClickedFace() == Direction.DOWN) return InteractionResult.FAIL;
		if (c.getLevel() instanceof ServerLevel l) {
			Player p = c.getPlayer(); Vec3 at = c.getClickLocation().add(new Vec3(c.getClickedFace().step()).scale(c.getClickedFace().getAxis().isVertical() ? 0 : .35)); if (c.getClickedFace().getAxis().isHorizontal()) at = floor(l, at); boolean other = p != null && p.isSecondaryUseActive();
			Stance t = other ? k.stance() == Stance.SITTING ? Stance.STANDING : Stance.SITTING : k.stance(); double down = t == Stance.SITTING ? .6 * k.scale() : 0; Person q = new Person(PeopleInit.PERSON, l);
			q.snapTo(at.x, at.y - down, at.z, p == null ? 0 : (float) Math.toDegrees(Math.atan2(at.x - p.getX(), p.getZ() - at.z)), 0); q.dress(k.in(t)); l.addFreshEntity(q); q.puff(l); s.remove(PeopleInit.PICTURE);
			if (p != null) p.displayClientMessage(Component.literal(k.called()).append(t == Stance.SITTING ? "从相片里出来，坐下了" : "从相片里走了出来"), true);
		}
		return InteractionResult.SUCCESS;
	}

	/** Down from a wall to what one can stand on. */
	private static Vec3 floor(Level l, Vec3 at) {
		BlockPos q = BlockPos.containing(at); for (int i = 0; i < 5; i++, q = q.below()) { VoxelShape s = l.getBlockState(q).getCollisionShape(l, q); if (!s.isEmpty() && q.getY() + s.max(Direction.Axis.Y) < at.y + .01) return new Vec3(at.x, q.getY() + s.max(Direction.Axis.Y), at.z); }
		return at;
	}

	static InteractionResult takeBack(Person q, Player p, ItemStack s) {
		if (!p.mayBuild()) return InteractionResult.PASS;
		if (q.level() instanceof ServerLevel l) { q.puff(l); s.set(PeopleInit.PICTURE, q.look()); q.discard(); l.playSound(null, p.blockPosition(), SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, .7F, .9F); p.displayClientMessage(Component.empty().append(q.getName()).append("回到了相册里，相片还夹在手边"), true); }
		return InteractionResult.SUCCESS;
	}

	@Override public void appendHoverText(ItemStack s, TooltipContext c, TooltipDisplay d, Consumer<Component> out, TooltipFlag f) {
		Look k = s.get(PeopleInit.PICTURE); out.accept((k == null ? Component.literal("对着空处用：翻开相册") : Component.literal("取下的相片：").append(k.called())).withColor(0xC9A46A));
		if (k != null) out.accept(Component.literal("对着地面用，人就出来；潜行着用，人就坐下").withColor(0x9A8462));
		out.accept(Component.literal("潜行着对人用：收回相册").withColor(0x9A8462));
	}
}
