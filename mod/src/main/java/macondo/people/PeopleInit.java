package macondo.people;

import macondo.Macondo;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricTrackedDataRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.network.syncher.EntityDataSerializer;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** Registration of the people and their album. */
public final class PeopleInit {
	private static final StreamCodec<RegistryFriendlyByteBuf, Look> LOOK_STREAM = ByteBufCodecs.fromCodecWithRegistries(Look.CODEC);
	static final EntityDataSerializer<Look> LOOKS = EntityDataSerializer.forValueType(LOOK_STREAM);
	public static final EntityType<Person> PERSON = Registry.register(BuiltInRegistries.ENTITY_TYPE, Macondo.id("person"), EntityType.Builder.<Person>of(Person::new, MobCategory.MISC).sized(.6F, 1.8F).eyeHeight(1.62F).fireImmune().clientTrackingRange(10).updateInterval(3)
		.build(ResourceKey.create(Registries.ENTITY_TYPE, Macondo.id("person"))));
	/** The picture taken out of the album. */
	public static final DataComponentType<Look> PICTURE = Registry.register(BuiltInRegistries.DATA_COMPONENT_TYPE, Macondo.id("picture"), DataComponentType.<Look>builder().persistent(Look.CODEC).networkSynchronized(LOOK_STREAM).cacheEncoding().build());
	public static final AlbumItem ALBUM = Registry.register(BuiltInRegistries.ITEM, Macondo.id("album"), new AlbumItem(new Item.Properties().setId(ResourceKey.create(Registries.ITEM, Macondo.id("album"))).stacksTo(1).component(DataComponents.ITEM_NAME, Component.translatableWithFallback("item.macondo.album", "银版相册"))));

	/** A player takes the picture of who out of the album in that hand ("" puts it back). */
	public record Pick(String who, boolean main) implements CustomPacketPayload {
		public static final Type<Pick> TYPE = new Type<>(Macondo.id("pick")); static final StreamCodec<RegistryFriendlyByteBuf, Pick> CODEC = StreamCodec.composite(ByteBufCodecs.STRING_UTF8, Pick::who, ByteBufCodecs.BOOL, Pick::main, Pick::new);
		@Override public Type<Pick> type() { return TYPE; }
	}

	public static void init() {
		FabricTrackedDataRegistry.register(Macondo.id("look"), LOOKS); PayloadTypeRegistry.playC2S().register(Pick.TYPE, Pick.CODEC);
		ServerPlayNetworking.registerGlobalReceiver(Pick.TYPE, (m, c) -> {
			ItemStack s = c.player().getItemInHand(m.main ? InteractionHand.MAIN_HAND : InteractionHand.OFF_HAND); Cast.Entry e = Cast.ALL.get(m.who); if (!s.is(ALBUM)) return;
			if (e == null) s.remove(PICTURE); else s.set(PICTURE, e.look());
		});
		ItemGroupEvents.modifyEntriesEvent(CreativeModeTabs.TOOLS_AND_UTILITIES).register(l -> l.accept(ALBUM));
	}

	private PeopleInit() {}
}
