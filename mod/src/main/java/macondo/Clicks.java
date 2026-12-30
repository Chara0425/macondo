package macondo;

import com.google.gson.Gson;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import com.google.gson.reflect.TypeToken;
import macondo.map.MapRules;
import macondo.people.Person;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundStopSoundPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.phys.Vec3;

/** What happens when somebody uses a thing. The reactions are written in data/macondo/clicks.json. */
public final class Clicks {
	/** One of them is set in every step: say, sound, give, particle, effect, hush, dry, end. */
	private record Step(List<String> say, String color, String sound, float volume, float pitch, double reach, int notes, String give, String name, List<String> lore, String particle, double[] spread, double speed, int count, String effect, int seconds, List<String> hush, int dry, boolean end) {}
	private static final Map<String, List<Step>> ALL;
	/** A piece of music that goes on; a second click ends it. */
	private record Tune(String tag, ServerLevel level, Vec3 at, String sound, double reach, long until) {}
	private static final List<Tune> TUNES = new ArrayList<>();

	static {
		try (InputStreamReader r = new InputStreamReader(Clicks.class.getResourceAsStream("/data/macondo/clicks.json"), StandardCharsets.UTF_8)) { ALL = new Gson().fromJson(r, new TypeToken<Map<String, List<Step>>>() {}.getType()); }
		catch (IOException e) { throw new IllegalStateException(e); }
	}

	/** A box that answers may stand round a person: whoever is looked at speaks for himself. False if the box has nothing to add. */
	public static boolean after(String tag, Player p, Vec3 at) {
		Person q = Person.met(p, at.distanceTo(p.getEyePosition()) + 1.5); if (q == null) return true;
		if (p.level().isClientSide()) Person.spoken.accept(q, p);
		List<Step> l = ALL.get(tag); return l == null || l.stream().noneMatch(s -> s.say != null);
	}

	public static void run(String tag, ServerPlayer p, Vec3 at) {
		List<Step> l = ALL.get(tag); if (l == null) return;
		ServerLevel w = p.level();
		for (Tune t : TUNES) if (t.tag.equals(tag) && t.level == w && t.at.closerThan(at, 3)) { for (ServerPlayer q : w.players()) q.connection.send(new ClientboundStopSoundPacket(Identifier.parse(t.sound), SoundSource.RECORDS)); TUNES.remove(t); return; }
		if (MapRules.now == null && !p.isCreative()) for (Step s : l) if (s.give != null && p.getInventory().clearOrCountMatchingItems(q -> q.is(item(s)) && !q.has(DataComponents.CUSTOM_NAME), 1, p.inventoryMenu.getCraftSlots()) == 0) { p.displayClientMessage(Component.literal("没有纸，空转了一圈").withColor(0xF0E2BD), true); return; }      // in his own world he brings the paper himself
		for (Step s : l) step(tag, s, p, w, at);
	}

	private static Item item(Step s) { return BuiltInRegistries.ITEM.getValue(Identifier.parse(s.give)); }

	private static void step(String tag, Step s, ServerPlayer p, ServerLevel w, Vec3 at) {
		if (s.say != null) p.displayClientMessage(Component.literal(s.say.get(p.getRandom().nextInt(s.say.size()))).withColor(Integer.parseInt(s.color.substring(1), 16)), true);
		if (s.sound != null) {
			Holder<SoundEvent> e = Holder.direct(SoundEvent.createFixedRangeEvent(Identifier.parse(s.sound), (float) s.reach)); w.playSeededSound(null, at.x, at.y, at.z, e, s.notes > 0 ? SoundSource.RECORDS : SoundSource.AMBIENT, s.volume, s.pitch, p.getRandom().nextLong());
			if (s.notes > 0) TUNES.add(new Tune(tag, w, at, s.sound, s.reach, w.getGameTime() + s.notes * 20L));
		}
		if (s.give != null) {
			ItemStack i = new ItemStack(item(s)); i.set(DataComponents.CUSTOM_NAME, Component.literal(s.name).withStyle(t -> t.withColor(0xF0E2BD).withItalic(false)));
			List<Component> r = new ArrayList<>(); for (String q : s.lore) r.add(Component.literal(q).withStyle(t -> t.withColor(0xAAAAAA).withItalic(false))); i.set(DataComponents.LORE, new ItemLore(r)); if (MapRules.now == null || !p.getInventory().contains(q -> ItemStack.isSameItemSameComponents(q, i))) p.getInventory().placeItemBackInInventory(i);
		}
		if (s.particle != null) w.sendParticles((ParticleOptions) BuiltInRegistries.PARTICLE_TYPE.getValue(Identifier.parse(s.particle)), at.x, at.y, at.z, s.count, s.spread[0], s.spread[1], s.spread[2], s.speed);
		if (s.effect != null) p.addEffect(new MobEffectInstance(BuiltInRegistries.MOB_EFFECT.get(Identifier.parse(s.effect)).orElseThrow(), s.seconds * 20, 0, false, false));
		if (s.hush != null) for (String q : s.hush) for (SoundSource o : SoundSource.values()) if (o.getName().equals(q)) p.connection.send(new ClientboundStopSoundPacket(null, o));
		if (s.dry > 0 && MapRules.now != null) MapRules.now.dry(p, s.dry);
		if (s.end) { if (MapRules.now != null) MapRules.now.read(p); else p.displayClientMessage(Component.literal("梵文。你认得的只有一个词：以后。").withColor(0xF0E2BD), true); }
	}

	/** The world is closed. */
	public static void end() { TUNES.clear(); }

	/** Notes rise from whatever is playing. */
	public static void tick(MinecraftServer s) {
		TUNES.removeIf(t -> t.level.getGameTime() >= t.until);
		for (Tune t : TUNES) if ((t.level.getGameTime() + t.at.hashCode()) % 7 == 0) t.level.sendParticles(ParticleTypes.NOTE, t.at.x + t.level.random.nextGaussian() * .35, t.at.y + .2, t.at.z + t.level.random.nextGaussian() * .35, 0, t.level.random.nextInt(25) / 24., 0, 0, 1);
	}

	private Clicks() {}
}
