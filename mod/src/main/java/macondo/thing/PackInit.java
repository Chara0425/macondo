package macondo.thing;

import macondo.Macondo;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.PlayerPickItemEvents;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/** The furniture pack: its tabs in the creative inventory, and that one takes one thing at a time out of a cell. */
public final class PackInit {
	public static void init() {
		int n = 0; for (Catalog.Group g : Catalog.GROUPS) Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, Macondo.id("pack_" + ++n + "_" + g.id()),      // tabs stand in the order of their names
			 FabricItemGroup.builder().title(Component.translatable("itemGroup.macondo." + g.id())).icon(() -> new ItemStack(Things.ITEMS.get(g.icon())))
			.displayItems((p, out) -> { for (Catalog.Entry e : Catalog.ALL.values()) if (e.group().equals(g.id())) out.accept(Things.ITEMS.get(e.id())); }).build());
		Registry.register(BuiltInRegistries.RECIPE_SERIALIZER, Macondo.id("melting"), MeltingRecipe.SERIALIZER);
		PlayerPickItemEvents.BLOCK.register((p, pos, s, data) -> s.is(Things.BLOCK) ? ThingItem.picked(p, pos) : null);
		PlayerBlockBreakEvents.BEFORE.register((l, p, pos, s, e) -> !s.is(Things.BLOCK) || !ThingItem.take(l, p, pos));
	}

	private PackInit() {}
}
