package macondo.thing;

import java.util.LinkedHashMap;
import java.util.Map;
import macondo.Macondo;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;

/** Registration of everything that can stand about. */
public final class Things {
	public static final ThingBlock BLOCK = Registry.register(BuiltInRegistries.BLOCK, Macondo.id("thing"), new ThingBlock(BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, Macondo.id("thing")))
		.mapColor(MapColor.WOOD).strength(.5F).sound(SoundType.WOOD).noOcclusion().dynamicShape().pushReaction(PushReaction.BLOCK).lightLevel(s -> s.getValue(ThingBlock.LIGHT))
		.isValidSpawn((s, g, p, t) -> false).isRedstoneConductor((s, g, p) -> false).isSuffocating((s, g, p) -> false).isViewBlocking((s, g, p) -> false)));
	public static final BlockEntityType<ThingBlockEntity> ENTITY = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, Macondo.id("thing"), FabricBlockEntityTypeBuilder.create(ThingBlockEntity::new, BLOCK).build());
	public static final DataComponentType<Thing> THING = Registry.register(BuiltInRegistries.DATA_COMPONENT_TYPE, Macondo.id("thing"), DataComponentType.<Thing>builder().persistent(Thing.CODEC).networkSynchronized(ByteBufCodecs.fromCodecWithRegistries(Thing.CODEC)).cacheEncoding().build());
	public static final Map<String, ThingItem> ITEMS = new LinkedHashMap<>();
	public static final ThingItem BUNDLE = item("bundle", "");

	private static ThingItem item(String id, String kind) { return Registry.register(BuiltInRegistries.ITEM, Macondo.id(id), new ThingItem(kind, new Item.Properties().setId(ResourceKey.create(Registries.ITEM, Macondo.id(id))))); }

	public static void init() { for (String id : Catalog.ALL.keySet()) ITEMS.put(id, item(id, id)); }

	private Things() {}
}
