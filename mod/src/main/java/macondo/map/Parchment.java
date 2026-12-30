package macondo.map;

import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** The traveller's parchment: opens the scroll with all places. */
public class Parchment extends Item {
	/** Set by the client. */
	public static Runnable open = () -> {};

	public Parchment(Properties p) { super(p); }

	@Override public InteractionResult use(Level l, Player p, InteractionHand h) { if (l.isClientSide()) open.run(); return InteractionResult.SUCCESS; }
	@Override public Component getName(ItemStack s) { return Component.translatableWithFallback("item.macondo.parchment", "羊皮卷").withColor(0xE8C98A); }
}
