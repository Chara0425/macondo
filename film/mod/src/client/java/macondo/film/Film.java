package macondo.film;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.BufferedOutputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.io.UncheckedIOException;
import java.lang.reflect.Field;
import java.net.Socket;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.concurrent.LinkedBlockingQueue;
import macondo.film.mixin.WindowMaker;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;

/** Takes the shots film.py asks for. Every picture is drawn at an exact moment of the film, however long the game needs for it. */
public final class Film {
	/** Columns of a shot's path: where the camera is, how it is turned, its lens, the hour (less than 0: as the town has it), the rain (less than 0: as the town has it). */
	private static final int COLUMNS = 9;
	private record Shot(JsonObject say, double[] path, double[] acting, int parts, int frames, int w, int h) {}
	/** Columns of the acting, one row for every part of every picture like the path. */
	private static final int LIMBS = 27; private static double[] row; private static Entity actor;
	/** What the maker of the map does now; null if he is not there or only stands. */
	public static double[] row() { return row; }
	/** Seconds since the first picture of the shot. */
	public static double since() { return rolling ? (clock - rolled) / 1000 : 0; }

	private static final LinkedBlockingQueue<Shot> ASKED = new LinkedBlockingQueue<>(); private static OutputStream out; private static Thread line;
	private static Shot shot; private static Lens lens_; private static Growth growth; private static Whirl whirl; private static int part, held, still; private static boolean rolling, taken; private static double clock, step; private static long shift, warmUntil, sinceReal; private static double sinceFilm; private static int limit = 30, stirred = -1;

	public static double[] at = new double[COLUMNS]; public static float lens = 70, rain = -1; public static double hour = -1;
	/** The age of the world at the first picture of the shot, in ticks: what moves by itself (she who goes to heaven) is then where one wants it. */
	public static long age = -1;
	public static long age() { return age + (rolling ? (long) ((clock - rolled) / 50) : 0); } private static double rolled;

	/** Is there nobody and nothing here yet, because the town has not risen so far? */
	public static boolean gone(double x, double z) { return growth != null && growth.gone(x, z) || whirl != null && whirl.gone(x, z); }
	/** The mod has made a new list of the people in the terrain. */
	public static void crowd() { if (growth != null) growth.crowd(); if (whirl != null) whirl.crowd(); }
	/** A drop or a petal right before the lens would cover half the picture. */
	public static boolean before(double x, double y, double z) { double a = x - at[0], b = z - at[2]; return shot != null && a * a + b * b < 5 && y > at[1] - 1.5; }

	public static boolean on() { return shot != null; }
	public static boolean rolling() { return shot != null && rolling; }
	public static int limit() { return limit; }

	private static void listen() {
		line = new Thread(() -> {
			try (Socket s = new Socket("127.0.0.1", Integer.getInteger("film.port"))) {
				s.setSendBufferSize(1 << 22); out = new BufferedOutputStream(s.getOutputStream(), 1 << 20); DataInputStream in = new DataInputStream(s.getInputStream());
				while (true) {
					byte[] t = new byte[in.readInt()]; in.readFully(t); JsonObject o = JsonParser.parseString(new String(t, StandardCharsets.UTF_8)).getAsJsonObject(); int parts = o.get("parts").getAsInt(), frames = o.get("frames").getAsInt();
					ASKED.add(new Shot(o, numbers(in, parts * frames * COLUMNS), o.has("acting") ? numbers(in, parts * frames * LIMBS) : null, parts, frames, o.get("w").getAsInt(), o.get("h").getAsInt()));
				}
			} catch (IOException e) { System.out.println("[film] over: " + e); }
		}, "film-line"); line.setDaemon(true); line.start();
	}

	private static double[] numbers(DataInputStream in, int n) throws IOException { byte[] p = new byte[n * 8]; in.readFully(p); double[] d = new double[n]; ByteBuffer.wrap(p).order(ByteOrder.LITTLE_ENDIAN).asDoubleBuffer().get(d); return d; }

	/** Before every picture. */
	public static void next(Minecraft mc) {
		if (mc.level == null || mc.player == null || Integer.getInteger("film.port") == null) return;
		if (line == null) listen();
		if (shot == null) { shot = ASKED.poll(); if (shot == null) return; begin(mc); }
		if (rolling && taken) { part++; taken = false; clock += step; held = still = 0; if (part == shot.parts * shot.frames) { end(mc); return; } if (growth != null && part % shot.parts == 0) growth.to(mc, rising(part / shot.parts)); act(mc); }
		place(mc); if (whirl != null && rolling && !taken && stirred != part) { stirred = part; whirl.to((part / shot.parts + .5 * (part % shot.parts) / shot.parts) / 60, part % shot.parts == 0); }
		if (!rolling) clock += 1000. / 60;
	}

	private static void begin(Minecraft mc) {
		JsonObject o = shot.say; part = 0; taken = rolling = fresh = false; held = still = 0; step = 1000. / 60 / shot.parts; limit = o.get("limit").getAsInt(); mc.options.hideGui = !o.has("gui"); mc.gameRenderer.setRenderBlockOutline(false); mc.setScreen(null);
		if (mc.getMainRenderTarget().width != shot.w || mc.getMainRenderTarget().height != shot.h) { WindowMaker m = (WindowMaker) (Object) mc.getWindow(); m.macondo$width(shot.w); m.macondo$height(shot.h); mc.resizeDisplay(); }
		GameType g = o.has("gui") ? GameType.CREATIVE : GameType.SPECTATOR; IntegratedServer s = mc.getSingleplayerServer(); s.execute(() -> s.getPlayerList().getPlayer(mc.player.getUUID()).setGameMode(g));
		age = o.has("age") ? o.get("age").getAsLong() : -1; clock = 0; base = last; warmUntil = System.currentTimeMillis() + (long) (1000 * o.get("warm").getAsDouble()); growth = null; whirl = null; stirred = -1; lens_ = new Lens(shot.w, shot.h, shot.parts, out); sinceReal = System.currentTimeMillis(); sinceFilm = 0;
	}

	/** Whom the film is about: a stand-in with the skin and the cape of the pack, put down at "me": [x, y, z, yaw, pitch] of a shot. */
	private static void me(Minecraft mc, JsonArray a) {
		IntegratedServer s = mc.getSingleplayerServer(); s.execute(() -> {
			java.util.List<Entity> old = new java.util.ArrayList<>(); for (Entity e : s.overworld().getAllEntities()) if (e.getType() == EntityType.MANNEQUIN) old.add(e); old.forEach(Entity::discard);
			if (a != null) s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), String.format(java.util.Locale.ROOT, "summon minecraft:mannequin %.3f %.3f %.3f {NoGravity:1b,immovable:1b,hide_description:1b,Rotation:[%.1ff,%.1ff],profile:{texture:\"macondo:me/skin\",cape:\"macondo:me/cape\",model:\"wide\"}}", a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble(), a.get(3).getAsDouble(), a.get(4).getAsDouble()));
		});
	}
	private static boolean met;

	private static void end(Minecraft mc) { if (shot.say.has("me")) me(mc, null); met = false; row = null; actor = null; lens_.close(); System.out.println("[film] taken " + shot.say.get("id").getAsString()); shot = null; age = -1; hour = -1; rain = -1; growth = null; if (whirl != null) whirl.over(); whirl = null; limit = 20; }

	private static void place(Minecraft mc) {
		System.arraycopy(shot.path, part * COLUMNS, at, 0, COLUMNS); lens = (float) at[6]; hour = at[7]; rain = (float) at[8]; LocalPlayer p = mc.player; double y = at[1] - p.getEyeHeight();
		p.setPos(at[0], y, at[2]); p.xo = p.xOld = at[0]; p.yo = p.yOld = y; p.zo = p.zOld = at[2]; p.setDeltaMovement(Vec3.ZERO); p.setYRot((float) at[3]); p.setXRot((float) at[4]); p.yRotO = (float) at[3]; p.xRotO = (float) at[4]; p.setYHeadRot((float) at[3]); p.getAbilities().flying = true;
		row = shot.acting == null ? null : Arrays.copyOfRange(shot.acting, part * LIMBS, (part + 1) * LIMBS); if (row == null) return;
		if (actor == null || actor.isRemoved()) { actor = null; for (Entity e : mc.level.entitiesForRendering()) if (e.getType() == EntityType.MANNEQUIN) actor = e; }
		if (actor != null) { actor.setPos(row[0], row[1], row[2]); actor.xo = actor.xOld = row[0]; actor.yo = actor.yOld = row[1]; actor.zo = actor.zOld = row[2]; }
	}

	/** How much of the town has returned at a picture; "rise": [first, last picture of it], else the whole shot. */
	private static double rising(int picture) { int a = 0, b = shot.frames - 1; if (shot.say.has("rise")) { JsonArray r = shot.say.getAsJsonArray("rise"); a = r.get(0).getAsInt(); b = r.get(1).getAsInt(); } return Math.clamp((picture - a) / (double) (b - a), -1, 1); }

	/** What the hand does: [[picture, "hit", x, y, z] ...]. */
	private static void act(Minecraft mc) {
		if (!shot.say.has("act") || part % shot.parts != 0) return;
		for (var e : shot.say.getAsJsonArray("act")) { JsonArray a = e.getAsJsonArray(); if (a.get(0).getAsInt() != part / shot.parts) continue; mc.player.swing(InteractionHand.MAIN_HAND); if (a.get(1).getAsString().equals("hit")) mc.gameMode.startDestroyBlock(new BlockPos(a.get(2).getAsInt(), a.get(3).getAsInt(), a.get(4).getAsInt()), Direction.UP); }
	}

	/** The time the game believes it is, in milliseconds. */
	public static long clock(long real) {
		if (shot == null) return last = real + shift;
		last = base + Math.round(clock); shift = last - real; return last;
	}
	private static long base, last, drawn;

	private static final Field[] SHADERS = shaders();
	private static Field[] shaders() {
		try { Class<?> c = Class.forName("net.optifine.shaders.Shaders"); Field[] f = {c.getDeclaredField("lastSystemTime"), c.getDeclaredField("frameTimeCounter")}; for (Field g : f) g.setAccessible(true); return f; } catch (ReflectiveOperationException e) { return null; }
	}

	/** The same for Iris. */
	public static float seconds() { return (float) ((100000 + clock) / 1000 % 3600); }
	public static float stepSeconds() { return (float) ((rolling ? step : 1000. / 60) / 1000); }

	/** Leaves, water and clouds of the shaders go by the clock on the wall: tell them ours. */
	public static void shaderClock() {
		if (SHADERS == null) return;
		try { long now = base + Math.round(clock); SHADERS[0].setLong(null, System.currentTimeMillis() - Math.clamp(now - drawn, 0, 100)); drawn = now; SHADERS[1].setFloat(null, (float) ((100000 + clock) / 1000 % 3600)); } catch (IllegalAccessException e) { throw new IllegalStateException(e); }
	}

	/** Is all terrain round the camera there, and drawn as it is now? */
	private static boolean ready(Minecraft mc) {
		int x = (int) Math.floor(at[0]) >> 4, z = (int) Math.floor(at[2]) >> 4, r = Math.min(mc.options.getEffectiveRenderDistance() - 2, shot.say.get("reach").getAsInt());
		for (int i = -r; i <= r; i++) for (int j = -r; j <= r; j++) if (i * i + j * j <= r * r && !mc.level.getChunkSource().hasChunk(x + i, z + j)) { still = 0; return false; }
		still = mc.levelRenderer.hasRenderedAllSections() ? still + 1 : 0; return still >= 3;
	}

	/** After a picture has been drawn: keep it, or draw it once more because something was missing. */
	public static void take(Minecraft mc) {
		if (shot == null) return;
		if (!rolling) {
			if (System.currentTimeMillis() < warmUntil || !ready(mc) && ++held < 4000) { since = 0; return; }
			if (IRIS && !fresh) { fresh = true; held = still = 0; refresh(mc); return; }
			if (!met && shot.say.has("me")) { met = true; me(mc, shot.say.getAsJsonArray("me")); held = still = 0; warmUntil = System.currentTimeMillis() + 5000; return; }
			if (growth == null && shot.say.has("grow")) { growth = new Growth(mc, Path.of(shot.say.get("grow").getAsString())); held = still = 0; warmUntil = System.currentTimeMillis() + 3000; return; }
			if (whirl == null && shot.say.has("gust")) { whirl = new Whirl(mc, shot.say); held = still = 0; warmUntil = System.currentTimeMillis() + 3000; return; }
			if (shot.say.has("bench") && speed(shot.say.get("bench").getAsDouble())) return;
			rolling = true; rolled = clock; held = still = 0; return;
		}
		if (!ready(mc) && (still < 1 || (growth != null || whirl != null) && part % shot.parts == 0) && ++held < 600) return;
		lens_.take(mc.getMainRenderTarget()); taken = true;
		if (part % 60 == 59) { long t = System.currentTimeMillis(); double rate = Math.clamp(20 * (clock - sinceFilm) / Math.max(1, t - sinceReal), 1, 100); sinceReal = t; sinceFilm = clock; IntegratedServer s = mc.getSingleplayerServer(); s.execute(() -> { if (Math.abs(s.tickRateManager().tickrate() / rate - 1) > .2) s.tickRateManager().setTickRate((float) rate); }); }
	}

	/** Sodium looks at a section again only when it is asked to, and small things are only built near the eye. So once more before the camera rolls. */
	private static void refresh(Minecraft mc) {
		int a = SectionPos.blockToSectionCoord(at[0]), b = SectionPos.blockToSectionCoord(at[1]), c = SectionPos.blockToSectionCoord(at[2]);
		for (int i = -7; i <= 7; i++) for (int j = -3; j <= 3; j++) for (int k = -7; k <= 7; k++) mc.levelRenderer.setSectionDirty(a + i, b + j, c + k);
	}

	private static final boolean IRIS = FabricLoader.getInstance().isModLoaded("iris"); private static boolean fresh;
	private static long since; private static int drawings;

	/** Counts for some seconds how many pictures the game draws here by itself. */
	private static boolean speed(double seconds) {
		long t = System.nanoTime(); if (since == 0) { since = t; drawings = 0; return true; }
		drawings++; if (t - since < seconds * 1e9) return true;
		System.out.printf("[film] speed %s %.1f%n", shot.say.get("id").getAsString(), drawings * 1e9 / (t - since)); since = 0; return false;
	}

	private Film() {}
}
