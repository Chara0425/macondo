package macondo.map;

import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.nio.charset.StandardCharsets;
import macondo.Clicks;
import macondo.Macondo;
import macondo.thing.Things;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerChunkEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.fabricmc.fabric.api.particle.v1.FabricParticleTypes;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ColorParticleOption;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.ShelfBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** The town's rules, and the things of the mod that move. */
public final class MapInit {
	public static final Item PARCHMENT = Registry.register(BuiltInRegistries.ITEM, Macondo.id("parchment"), new Parchment(new Item.Properties().setId(ResourceKey.create(Registries.ITEM, Macondo.id("parchment"))).stacksTo(1)
		.component(DataComponents.LORE, new ItemLore(List.of(Component.literal("右键打开：去各处、管太阳、飞起来").withStyle(s -> s.withColor(0x9A9186).withItalic(false)))))));

	/** A petal of the yellow flowers (any colour): macondo:petal{color:[r,g,b,1.0]}. */
	public static final ParticleType<ColorParticleOption> PETAL = Registry.register(BuiltInRegistries.PARTICLE_TYPE, Macondo.id("petal"), FabricParticleTypes.complex(ColorParticleOption::codec, ColorParticleOption::streamCodec));
	public static final SimpleParticleType PAGE = particle("page"), DUST = particle("dust"), GLINT = particle("glint");

	public static final EntityType<Butterflies> BUTTERFLIES = entity("butterflies", EntityType.Builder.of(Butterflies::new, MobCategory.MISC).sized(.5F, .5F).clientTrackingRange(6));
	public static final EntityType<Shoal> SHOAL = entity("shoal", EntityType.Builder.of(Shoal::new, MobCategory.MISC).sized(.5F, .5F).clientTrackingRange(6));
	public static final EntityType<Ascent> ASCENT = entity("ascent", EntityType.Builder.of(Ascent::new, MobCategory.MISC).sized(.5F, .5F).clientTrackingRange(16));
	public static final EntityType<Goldfish> GOLDFISH = entity("goldfish", EntityType.Builder.of(Goldfish::new, MobCategory.MISC).sized(.7F, .75F).clientTrackingRange(4));
	/** The wind of the last page. Lives only in the reader's own game. */
	public static final EntityType<Gale> GALE = entity("gale", EntityType.Builder.of(Gale::new, MobCategory.MISC).sized(.5F, .5F).noSave().noSummon());

	public static final Map<String, SoundEvent> SOUNDS = new HashMap<>();

	private static SimpleParticleType particle(String id) { return Registry.register(BuiltInRegistries.PARTICLE_TYPE, Macondo.id(id), FabricParticleTypes.simple(true)); }
	private static <T extends Entity> EntityType<T> entity(String id, EntityType.Builder<T> b) { ResourceKey<EntityType<?>> k = ResourceKey.create(Registries.ENTITY_TYPE, Macondo.id(id)); return Registry.register(BuiltInRegistries.ENTITY_TYPE, k, b.updateInterval(Integer.MAX_VALUE).fireImmune().noLootTable().build(k)); }

	public static void init() {
		try (InputStreamReader r = new InputStreamReader(MapInit.class.getResourceAsStream("/assets/macondo/sounds.json"), StandardCharsets.UTF_8)) {
			for (String k : JsonParser.parseReader(r).getAsJsonObject().keySet()) { Identifier i = Macondo.id(k); SOUNDS.put(k, Registry.register(BuiltInRegistries.SOUND_EVENT, i, SoundEvent.createVariableRangeEvent(i))); }
		} catch (IOException e) { throw new IllegalStateException(e); }
		ItemGroupEvents.modifyEntriesEvent(CreativeModeTabs.TOOLS_AND_UTILITIES).register(l -> l.accept(PARCHMENT));
		Net.init(); ServerPlayNetworking.registerGlobalReceiver(Net.Ask.TYPE, (a, c) -> { if (MapRules.now != null) MapRules.now.ask(c.player(), a.what()); });
		ServerChunkEvents.CHUNK_GENERATE.register((l, c) -> {                       // the grey sea goes on to the horizon; everywhere else it is the ordinary one
			if (MapRules.now == null || l.dimension() != Level.OVERWORLD || c.getPos().getMaxBlockZ() >= -512) return;
			Holder<Biome> b = l.registryAccess().lookupOrThrow(Registries.BIOME).getOrThrow(ResourceKey.create(Registries.BIOME, Macondo.id("grey_sea"))); c.fillBiomesFromNoise((x, y, z, s) -> b, null);
		});
		ServerLifecycleEvents.SERVER_STARTED.register(MapRules::open); ServerLifecycleEvents.SERVER_STOPPED.register(s -> { MapRules.now = null; Clicks.end(); });
		ServerTickEvents.END_SERVER_TICK.register(s -> { Clicks.tick(s); if (MapRules.now != null) MapRules.now.tick(); });
		ServerPlayConnectionEvents.JOIN.register((h, o, s) -> { if (MapRules.now != null) MapRules.now.join(h.player); }); ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> { if (MapRules.now != null) MapRules.now.leave(h.player); });
		UseBlockCallback.EVENT.register((p, l, h, hit) -> {
			BlockState s = l.getBlockState(hit.getBlockPos()); if (s.is(Things.BLOCK)) return InteractionResult.PASS; InteractionResult r = h == InteractionHand.MAIN_HAND ? touch(p, l, new AABB(hit.getLocation(), hit.getLocation()), hit.getLocation()) : InteractionResult.PASS;
			if (r != InteractionResult.PASS || !(s.getBlock() instanceof ShelfBlock) || p.mayBuild() || (l.isClientSide() ? seen == null : MapRules.now == null)) return r;
			if (l.isClientSide() && p.getItemInHand(h).is(PARCHMENT)) Parchment.open.run(); return InteractionResult.FAIL;             // a visitor leaves nothing on the town's shelves
		});
		UseEntityCallback.EVENT.register((p, l, h, e, hit) -> h == InteractionHand.MAIN_HAND && hit != null && e instanceof Mob && EntityType.getKey(e.getType()).getNamespace().equals("minecraft") ? touch(p, l, e.getBoundingBox(), e.position()) : InteractionResult.PASS);
		ServerPlayerEvents.AFTER_RESPAWN.register((a, b, alive) -> { if (MapRules.now != null) MapRules.now.wake(b); });
	}

	/** The town as the player's own game knows it, null elsewhere. */
	public static MapFile seen;

	private static InteractionResult touch(Player p, Level l, AABB a, Vec3 at) {
		MapFile f = l.isClientSide() ? seen : MapRules.now == null ? null : MapRules.now.file; if (f == null || l.dimension() != Level.OVERWORLD || p.isSpectator() || p.isCreative() && !p.getMainHandItem().isEmpty()) return InteractionResult.PASS;
		String t = f.touched(a); if (t == null) return InteractionResult.PASS;
		if ((a.getSize() > 0 || Clicks.after(t, p, at)) && p instanceof ServerPlayer q) Clicks.run(t, q, at);
		return InteractionResult.SUCCESS;
	}

	private MapInit() {}
}
