package macondo.map;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;
import java.util.zip.GZIPOutputStream;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.protocol.game.ClientboundGameEventPacket;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTimePacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraft.world.phys.Vec3;

/** The rules of the town while its world is open: the sun that goes with the visitor, zones, weather, travelling, the gold fishes. */
public final class MapRules {
	/** The rules of the world that is open now, null if it has no town. */
	public static MapRules now;

	/** A visitor as long as he is here. */
	private static final class Guest { String zone = "", shown = ""; int shownAt = -1000, dry; float rain, sent; int loaded; Vec3 firm; Net.State told; }

	final MinecraftServer server; final MapFile file; final MapState state; private final List<MapFile.Stop> stops; private final byte[] packed; private final Ending ending;
	private final Map<UUID, Guest> guests = new HashMap<>(); private int tick; private long sentTime = -1; private boolean clouded; private int calm; private Vec3 stood = Vec3.ZERO;

	private MapRules(MinecraftServer server, String text) throws IOException {
		this.server = server; file = MapFile.read(text); stops = file.stops(); state = level().getDataStorage().computeIfAbsent(MapState.TYPE); ending = new Ending(this);
		ByteArrayOutputStream b = new ByteArrayOutputStream(); try (GZIPOutputStream z = new GZIPOutputStream(b)) { z.write(text.getBytes(StandardCharsets.UTF_8)); } packed = b.toByteArray();
	}

	static void open(MinecraftServer s) {
		Path p = s.getWorldPath(LevelResource.ROOT).resolve(MapFile.NAME); now = null; if (!Files.exists(p)) return;
		try { now = new MapRules(s, Files.readString(p)); } catch (IOException e) { throw new IllegalStateException(e); }
	}

	ServerLevel level() { return server.overworld(); }
	private Guest guest(ServerPlayer p) { return guests.computeIfAbsent(p.getUUID(), k -> new Guest()); }

	// ---------------------------------------------------------------- words
	static void say(ServerPlayer p, String s, int color) { say(p, color, s); }

	/** Each part by itself: the player's game may put it into his language. */
	private static void say(ServerPlayer p, int color, String... parts) { MutableComponent c = Component.empty(); for (String s : parts) c.append(s); p.displayClientMessage(c.withColor(color), true); }

	static void title(ServerPlayer p, String big, String small, int in, int stay, int out) {
		p.connection.send(new ClientboundSetTitlesAnimationPacket(in, stay, out)); p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(small).withColor(0xE2D8C0))); p.connection.send(new ClientboundSetTitleTextPacket(Component.literal(big).withColor(0xF2D9A0)));
	}

	static void sound(ServerPlayer p, String id, float volume, float pitch) { p.connection.send(new ClientboundSoundPacket(Holder.direct(SoundEvent.createVariableRangeEvent(Identifier.parse(id))), SoundSource.AMBIENT, p.getX(), p.getY(), p.getZ(), volume, pitch, p.getRandom().nextLong())); }

	// ---------------------------------------------------------------- coming and going
	void join(ServerPlayer p) {
		MapState.Visitor v = state.of(p.getUUID()); guests.remove(p.getUUID()); ServerPlayNetworking.send(p, new Net.Town(packed));
		if (!v.arrived) {
			server.getRecipeManager().getRecipes().forEach(r -> p.getRecipeBook().add(r.id())); p.getRecipeBook().sendInitialRecipeBook(p);                  // no news about boats when he steps into the river
			p.setGameMode(GameType.ADVENTURE); go(p, file.spawn()[0], file.spawn()[1], file.spawn()[2], (float) file.spawn()[3], (float) file.spawn()[4]);
		}
		if (v.flies) flies(p, true, !p.onGround());
		tell(p);
	}

	/** A reader alone finds the last page where he left it; with others here the ending does not wait for him. */
	void leave(ServerPlayer p) { guests.remove(p.getUUID()); if (state.end > 0 && p.getUUID().equals(state.reader) && server.getPlayerList().getPlayerCount() > 1) state.end = 0; }

	void wake(ServerPlayer p) { guest(p).sent = -1; if (state.of(p.getUUID()).flies) flies(p, true, false); }

	private void tell(ServerPlayer p) {
		Guest g = guest(p); Net.State s = new Net.State(state.still, state.of(p.getUUID()).flies, state.fish, p.getUUID().equals(state.reader) ? state.end : 0);
		if (g.told == null || !g.told.equals(s) && (s.end() == 0 || g.told.end() == 0 || s.end() < g.told.end() || s.end() > g.told.end() + 100)) { g.told = s; ServerPlayNetworking.send(p, s); }                    // the reader counts the ticks of the ending himself
	}

	static void go(ServerPlayer p, double x, double y, double z, float yaw, float pitch) { p.stopRiding(); p.teleportTo(p.level().getServer().overworld(), x, y, z, Set.of(), yaw, pitch, true); p.resetFallDistance(); }

	/** The visitor the sun goes with: whoever opened the world, otherwise the one who has been here longest. */
	private ServerPlayer leader() {
		List<ServerPlayer> l = server.getPlayerList().getPlayers(); for (ServerPlayer p : l) if (server.isSingleplayerOwner(p.nameAndId())) return p;
		return l.isEmpty() ? null : l.getFirst();
	}

	// ---------------------------------------------------------------- every tick
	void tick() {
		tick++; ServerPlayer first = leader(); if (first == null) return;
		for (ServerPlayer p : List.copyOf(server.getPlayerList().getPlayers())) if (p.level() == level()) visit(p, guest(p)); else guest(p).sent = -1;
		if (!ending.tick() && !state.still && first.level() == level()) sun(first);
		if (tick % 10 == 0 && state.fish >= file.fish()) for (ServerPlayer p : level().players()) if (p.distanceToSqr(file.tin()[0], file.tin()[1], file.tin()[2]) < 16) { melt(p); break; }
		state.setDirty();
	}

	private void visit(ServerPlayer p, Guest g) {
		MapState.Visitor v = state.of(p.getUUID()); boolean reading = state.end > 0 && p.getUUID().equals(state.reader);
		if (p.connection.hasClientLoaded() && ++g.loaded == 15 && !v.arrived) { v.arrived = true; scroll(p); title(p, file.title(), file.line(), 30, 90, 40); }
		MapFile.Zone z = file.zone(p.getX(), p.getY(), p.getZ());
		if (tick % 10 == 0 && !reading && v.arrived && g.loaded > 60) enter(p, g, v, z);
		rain(p, g, z == null || !z.rain() || reading ? 0 : z.id().startsWith("rain") ? 1 : .6F);                      // over the grey sea it is only overcast
		if (tick % 20 == 7 && v.arrived && !p.isCreative() && !p.isSpectator()) scroll(p);
		if (tick % 20 == 3) { if (v.flies && !p.getAbilities().mayfly) flies(p, true, false); if (p.onGround() && p.getY() > level().getMinY() + 4) g.firm = p.position(); tell(p); }
		if (p.getY() < level().getMinY() - 6) {                                                                 // nobody falls out of the world
			Vec3 b = g.firm == null ? new Vec3(file.spawn()[0], file.spawn()[1], file.spawn()[2]) : g.firm; go(p, b.x, b.y, b.z, p.getYRot(), 0); p.setDeltaMovement(Vec3.ZERO); say(p, "下面什么也没有写。你被翻回了上一页。", 0xE8D9B0);
		}
		if (!reading && p.isInWater() && p.getX() - file.far() > file.river()[0] && p.getX() - file.far() < file.river()[1]) {                       // the river before the town flows into the river behind it
			double[] s = file.spawn(); go(p, s[0], s[1], s[2], (float) s[3], (float) s[4]); title(p, file.title(), file.line(), 30, 80, 40);
		}
	}

	private void enter(ServerPlayer p, Guest g, MapState.Visitor v, MapFile.Zone z) {
		String id = z == null ? "" : z.id(); if (id.equals(g.zone)) return;
		g.zone = id; if (z == null) return;
		if (v.seen.add(id)) { title(p, z.title(), z.line(), 12, 70, 30); if (!z.sound().isEmpty()) sound(p, z.sound(), .8F, 1); }
		else if (!z.title().equals(g.shown) || tick - g.shownAt > 200) say(p, z.title(), 0xE8D9B0);
		g.shown = z.title(); g.shownAt = tick;
	}

	/** Every visitor has the weather of the place where he stands. */
	private void rain(ServerPlayer p, Guest g, float wet) {
		float to = tick >= g.dry ? wet : 0; g.rain = to > g.rain ? Math.min(to, g.rain + .012F) : Math.max(to, g.rain - .025F);
		if (g.rain != g.sent) { g.sent = g.rain; p.connection.send(new ClientboundGameEventPacket(ClientboundGameEventPacket.RAIN_LEVEL_CHANGE, g.rain)); }
	}

	public void dry(ServerPlayer p, int ticks) { guest(p).dry = tick + ticks; }

	// ---------------------------------------------------------------- the sun
	private void sun(ServerPlayer p) {
		boolean empty = p.getX() > file.far() - 600; double t = empty ? Math.min(250, file.time(p.getX() - file.far(), p.getY(), p.getZ())) : file.time(p.getX(), p.getY(), p.getZ()), d = t - state.time;
		MapFile.Zone z = file.zone(p.getX(), p.getY(), p.getZ()); boolean cloud = z != null && z.id().startsWith("rain"), jump = p.position().distanceToSqr(stood) > 900; if (jump) calm = 0; else if (cloud != clouded) calm = tick + 400; clouded = cloud; stood = p.position();
		double most = tick < calm ? 18 : 120;                                       // on foot into the rain the clouds cover how the sun leaps
		time(state.time + (Math.abs(d) < 1 ? d : Mth.clamp(d / 12 + Math.signum(d) * .5, -most, empty ? 1.4 : most)));                               // over the empty land it rises slowly
	}

	void time(double t) {
		state.time = t; long l = 24000 + Math.round(t); if (l == sentTime) return;
		sentTime = l; level().setDayTime(l); server.getPlayerList().broadcastAll(new ClientboundSetTimePacket(level().getGameTime(), l, level().getGameRules().get(GameRules.ADVANCE_TIME)), level().dimension());
	}

	// ---------------------------------------------------------------- the parchment
	private void scroll(ServerPlayer p) {
		Predicate<ItemStack> it = s -> s.is(MapInit.PARCHMENT);
		if (p.getInventory().contains(it) || it.test(p.containerMenu.getCarried()) || p.inventoryMenu.getInputGridSlots().stream().anyMatch(s -> it.test(s.getItem()))) return;
		for (ItemEntity e : level().getEntitiesOfClass(ItemEntity.class, p.getBoundingBox().inflate(32), e -> it.test(e.getItem()))) e.discard();
		ItemStack s = new ItemStack(MapInit.PARCHMENT); if (p.getInventory().getItem(8).isEmpty()) p.getInventory().setItem(8, s); else p.getInventory().add(s);
	}

	void ask(ServerPlayer p, int what) {
		if (state.end > 0 && p.getUUID().equals(state.reader)) return;
		if (what == Net.Ask.SUN) { state.still = !state.still; say(p, state.still ? "太阳停住了" : "太阳又跟着你走了", 0xFFD98A); }
		else if (what == Net.Ask.FLY) { boolean f = !state.of(p.getUUID()).flies; state.of(p.getUUID()).flies = f; flies(p, f, f); say(p, f ? "你比空气轻了。落地以后，双击空格再起飞" : "你又有了重量", 0xFFD98A); }
		else if (what >= 0 && what < stops.size()) { MapFile.Stop s = stops.get(what); go(p, s.pos()[0], s.pos()[1], s.pos()[2], s.yaw(), s.pitch()); sound(p, "macondo:event.page", .8F, 1); arrive(p, s); }
		tell(p);
	}

	/** By parchment one reads the name of the place, unless its part of the town is seen for the first time. */
	private void arrive(ServerPlayer p, MapFile.Stop s) {
		Guest g = guest(p); MapFile.Zone z = file.zone(s.pos()[0], s.pos()[1], s.pos()[2]); say(p, 0xE8D9B0, s.title(), "  ", s.line());
		if (z == null || state.of(p.getUUID()).seen.contains(z.id())) { g.zone = z == null ? "" : z.id(); g.shown = z == null ? "" : z.title(); g.shownAt = tick; }
	}

	private static void flies(ServerPlayer p, boolean may, boolean up) {
		p.getAbilities().mayfly = may || p.isCreative() || p.isSpectator(); p.getAbilities().flying = up; if (up && p.onGround()) p.teleportRelative(0, .6, 0); p.onUpdateAbilities();
	}

	// ---------------------------------------------------------------- the gold fishes
	boolean take(ServerPlayer p, Vec3 at) {
		if (state.end > 0) return false;
		state.fish++; level().playSound(null, at.x, at.y, at.z, MapInit.SOUNDS.get("event.goldsmith"), SoundSource.AMBIENT, 1, 1.3F); level().sendParticles(MapInit.GLINT, at.x, at.y + .25, at.z, 14, .2, .15, .2, .03);
		if (state.fish < file.fish()) say(p, 0xFFCF4A, "小金鱼  ", state.fish + " / " + file.fish()); else title(p, " ", "八条都在你手里了。作坊的铁罐里还有十七条。", 10, 80, 30);
		tell(p); return true;
	}

	private void melt(ServerPlayer p) {
		double[] t = file.tin(); state.fish = 0; state.melted++; level().sendParticles(ParticleTypes.LAVA, t[0], t[1], t[2], 14, .2, .1, .2, 0); level().playSound(null, t[0], t[1], t[2], SoundEvents.LAVA_EXTINGUISH, SoundSource.AMBIENT, 1, 1.2F);
		title(p, "二十五条", "他把它们全部熔掉，从第一条重新做起。", 10, 80, 30); tell(p);
	}

	public void read(ServerPlayer p) { ending.begin(p); tell(p); }
}
