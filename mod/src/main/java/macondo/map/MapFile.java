package macondo.map;

import com.google.gson.Gson;
import java.util.List;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;

/** What the generator wrote about the town (macondo_map.json in the world's folder). Worlds without it know nothing of these rules. */
public record MapFile(String title, String line, double[] spawn, int far, double[] empty, double[] river, List<Zone> zones, Sun sun, List<Region> regions, List<Sound> sounds, List<Emit> emits, List<Click> clicks, double[] room, double[] tin, int fish, List<Line> ending, List<Line> after) {
	public record Zone(String id, double[] box, String title, String line, String sound, boolean rain) {}
	/** curve: pairs of a coordinate and the time of day there, falling or rising; the last place that holds the point wins. */
	public record Sun(double[][] curve, List<Place> places) {}
	public record Place(double[] box, String axis, double[][] curve) {}
	public record Region(String title, List<Stop> stops) {}
	public record Stop(String id, String title, String line, double[] pos, float yaw, float pitch) {}
	public record Sound(double[] pos, String event, int period, double radius, float volume) {}
	public record Emit(double[] pos, String particle, double[] spread, double speed, int count, int every, double radius) {}
	/** A box of the town that answers; its free cells hold it as things, this is for the solid blocks and animals in it. */
	public record Click(String tag, double[] box) {}
	public record Line(int at, String line) {}

	public static final String NAME = "macondo_map.json";

	public static MapFile read(String text) { return new Gson().fromJson(text, MapFile.class); }

	/** Boxes are given in whole blocks, both ends belong to them. */
	public static boolean in(double[] b, double x, double y, double z) { return x >= b[0] && y >= b[1] && z >= b[2] && x < b[3] + 1 && y < b[4] + 1 && z < b[5] + 1; }

	/** What answers when somebody uses a block at this point or an animal of this size, null if nothing. */
	public String touched(AABB a) { for (Click c : clicks) { double[] b = c.box; if (a.intersects(b[0] - .08, b[1] - .08, b[2] - .08, b[3] + .08, b[4] + .08, b[5] + .08)) return c.tag; } return null; }

	private static double at(double[][] c, double v) {
		if (c.length == 1) return c[0][1];
		for (int i = 0; i < c.length - 1; i++) if (v <= Math.max(c[i][0], c[i + 1][0]) && v >= Math.min(c[i][0], c[i + 1][0])) return Mth.lerp((v - c[i][0]) / (c[i + 1][0] - c[i][0]), c[i][1], c[i + 1][1]);
		return Math.abs(v - c[0][0]) < Math.abs(v - c[c.length - 1][0]) ? c[0][1] : c[c.length - 1][1];
	}

	/** Time of day (0 = sunrise) that belongs to a point of the town. */
	public double time(double x, double y, double z) {
		double t = at(sun.curve, x); for (Place p : sun.places) if (in(p.box, x, y, z)) t = at(p.curve, p.axis.equals("z") ? z : x);
		return t;
	}

	public Zone zone(double x, double y, double z) { for (Zone q : zones) if (in(q.box, x, y, z)) return q; return null; }

	public List<Stop> stops() { return regions.stream().flatMap(r -> r.stops.stream()).toList(); }
}
