package macondo.client.map;

import java.util.ArrayList;
import java.util.List;
import macondo.client.mesh.Models;
import macondo.map.Gale;
import macondo.map.MapInit;
import macondo.thing.Piece;
import macondo.thing.Thing;
import macondo.thing.ThingBlockEntity;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import org.joml.Matrix4f;

/** Gives the camera's storm (Whirl.java) the means by which the map draws its own last wind: loose blocks and furniture in the air. */
public final class Debris {
	private static Gale gale; private static List<EndScene.Loose> now = List.of();

	public static Object block(BlockState s) { EndScene.Loose q = new EndScene.Loose(); q.block = s; q.light = 15 << 20; return q; }

	/** The furniture that stands in a place, each with where it stands in it. */
	public static List<Object> things(ThingBlockEntity e, List<float[]> where) {
		List<Object> l = new ArrayList<>();
		for (Thing t : e.things()) if (!t.is(Thing.SHARED)) for (Piece c : t.pieces()) {
			Models.Model m = Models.get(c.model()); if (m == null || m.n > 6000 || (m.flags[0] & Models.BEAM) != 0) continue;
			Matrix4f a = c.matrix(); float x = a.m30(), y = a.m31(), z = a.m32(); EndScene.Loose q = new EndScene.Loose(); q.model = m; q.at = a.translateLocal(-x, -y, -z, new Matrix4f()); q.light = 15 << 20; l.add(q); where.add(new float[] {x - .5F, y - .5F, z - .5F});
		}
		return l;
	}

	public static void put(Object o, double x, double y, double z, float ax, float ay, float az, float turn) { EndScene.Loose q = (EndScene.Loose) o; q.x = q.ox = x; q.y = q.oy = y; q.z = q.oz = z; q.ax = ax; q.ay = ay; q.az = az; q.turn = q.oturn = turn; }

	/** What is in the air now, seen from here. */
	@SuppressWarnings({"unchecked", "rawtypes"})
	public static void show(ClientLevel l, BlockPos eye, List<Object> all) {
		if (gale == null || gale.level() != l || gale.isRemoved()) { gale = new Gale(MapInit.GALE, l); gale.setId(-1968); l.addEntity(gale); }
		gale.setPos(eye.getX(), eye.getY(), eye.getZ()); gale.setOldPosAndRot(); EndScene.get().pieces = now = (List) all;
	}

	public static void over() { if (gale != null) { gale.discard(); gale = null; } EndScene.get().pieces = now = List.of(); }
	private Debris() {}
}
