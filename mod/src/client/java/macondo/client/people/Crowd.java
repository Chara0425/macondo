package macondo.client.people;

import it.unimi.dsi.fastutil.longs.Long2ObjectMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectMaps;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import macondo.client.mesh.Mesher;
import macondo.people.Person;
import net.minecraft.client.Minecraft;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Everybody the player's game knows of, and who of them is part of the terrain just now. Changes over by whole 16-block sections: as soon as one person of a section is near, all of them are entities, so that the section is built anew only once. */
public final class Crowd {
	private static final double IN = 20, OUT = 25, FAR = 128;                      // beyond FAR nobody is drawn, so nothing need be built anew

	/** A section of the terrain with people in it. built: the version of the guest list that the terrain on the screen knows. */
	static final class Spot { final long key; boolean near, owed; double least; volatile int built = -1; Spot(long key) { this.key = key; } }

	private static final List<Body> ALL = new ArrayList<>();
	private static final Map<Long, Spot> SPOTS = new ConcurrentHashMap<>();
	private static final Set<Spot> CHANGED = new HashSet<>();
	private static Object level; static Vec3 eye = Vec3.ZERO;
	/** Counts the lists handed to the Mesher. */
	public static volatile int version;
	/** Brightness of faces looking down, up, north, south, west, east. */
	static final float[] shade = new float[6];

	static Spot spot(long key) { Spot s = SPOTS.computeIfAbsent(key, Spot::new); s.least = 0; return s; }                      // 0: somebody is in it, even if he has just come

	/** The guests of this section change with the next list, whose number is returned. */
	static int change(Spot s) { CHANGED.add(s); return version + 1; }

	/** The terrain of a section on the screen has been replaced by one that was asked for when the guest list had this number. */
	public static void built(long section, int asked) { Spot s = SPOTS.get(section); if (s != null) s.built = asked; }

	static Body of(Person p) { return p.body instanceof Body b ? b : null; }

	static void enter(Person p) { Body b = new Body(p); p.body = b; ALL.add(b); }
	static void leave(Person p) { Body b = of(p); if (b != null && ALL.remove(b) && b.guest) b.leave(); }

	static void tick(Minecraft mc) {
		if (mc.level != level) { level = mc.level; ALL.removeIf(b -> b.person.level() != level); SPOTS.clear(); CHANGED.clear(); Mesher.guests = Long2ObjectMaps.emptyMap(); version++; if (level == null) Speech.forget(); }
		if (mc.level == null) return;
		eye = mc.gameRenderer.getMainCamera().position(); long time = mc.level.getGameTime(); for (Direction d : Direction.values()) shade[d.get3DDataValue()] = mc.level.getShade(d, true);
		for (Spot s : SPOTS.values()) s.least = 1e9;
		for (Body b : ALL) if (b.spot != null) b.spot.least = Math.min(b.spot.least, b.person.position().distanceToSqr(eye));
		for (Spot s : SPOTS.values()) s.near = s.least < (s.near ? OUT * OUT : IN * IN);
		for (Body b : ALL) b.step(mc.level, time);
		if (!CHANGED.isEmpty()) {
			Long2ObjectMap<List<Mesher.Guest>> m = new Long2ObjectOpenHashMap<>(); for (Body b : ALL) if (b.guest) m.computeIfAbsent(b.cell, k -> new ArrayList<>(2)).add(b);
			Mesher.guests = m; version++; for (Spot s : CHANGED) s.owed = true; CHANGED.clear();
		}
		SPOTS.values().removeIf(s -> {
			int x = SectionPos.x(s.key), y = SectionPos.y(s.key), z = SectionPos.z(s.key); if (s.owed && eye.distanceToSqr(x * 16 + 8, y * 16 + 8, z * 16 + 8) < FAR * FAR) { s.owed = false; mc.levelRenderer.setSectionDirty(x, y, z); }
			return s.least == 1e9 && !s.owed;
		});
		if (mc.player != null && !mc.player.isSpectator() && !mc.player.noPhysics && !mc.player.isPassenger()) for (Body b : ALL) if (b.spot != null && b.spot.near) push(b.person, mc.player);
	}

	/** Whoever walks into somebody slides gently past, on the side he is on already. */
	private static void push(Person p, Player q) {
		AABB a = p.getBoundingBox(), b = q.getBoundingBox(); if (a.maxY < b.minY + .1 || a.minY > b.maxY) return; Vec3 c = a.getCenter(), v = q.getDeltaMovement(); double x = q.getX() - c.x, z = q.getZ() - c.z, reach = Math.min(a.getXsize(), a.getZsize()) / 2 + .42, d = Math.sqrt(x * x + z * z); if (d > reach || !a.inflate(.12).intersects(b)) return;
		double k = 1 - d / reach, w = Math.sqrt(v.x * v.x + v.z * v.z), s = 0; if (d < .01) { x = 1; d = 1; }
		if (w > .02 && v.x * x + v.z * z < 0) s = (v.x * z - v.z * x >= 0 ? 1 : -1) * .16 * k / w; k *= .05 / d; q.push(x * k - v.z * s, 0, z * k + v.x * s);
	}

	private Crowd() {}
}
