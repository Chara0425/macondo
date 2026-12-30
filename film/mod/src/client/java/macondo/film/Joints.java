package macondo.film;

import java.util.EnumSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.core.Direction;

/** A limb of the game's own figure cut in two, so that it bends in the middle. The hinge lies on the outer edge of the bend: there is no gap, the lower half sinks into the upper one on the inside. */
public final class Joints {
	private static final Set<Direction> SIDES = EnumSet.of(Direction.NORTH, Direction.SOUTH, Direction.EAST, Direction.WEST), UPPER = EnumSet.of(Direction.NORTH, Direction.SOUTH, Direction.EAST, Direction.WEST, Direction.DOWN), END = EnumSet.of(Direction.UP);
	public final ModelPart upper, lower; private final boolean leg;

	/** (u, v), (u2, v2): the corner of the limb and of what is worn over it on the skin; x, y: corner of its box. */
	public Joints(int u, int v, int u2, int v2, float x, float y, boolean leg) {
		this.leg = leg; float hinge = leg ? -2 : 2; lower = new ModelPart(List.of(cube(u, v + 6, x, 0, 6, hinge, -.02F, SIDES), cube(u, v, x, 6, 0, hinge, -.02F, END), cube(u2, v2 + 6, x, 0, 6, hinge, .23F, SIDES), cube(u2, v2, x, 6, 0, hinge, .23F, END)), Map.of());
		upper = new ModelPart(List.of(cube(u, v, x, y, 6, 0, 0, UPPER), cube(u2, v2, x, y, 6, 0, .25F, UPPER)), Map.of("lower", lower)); lower.setPos(0, y + 6, hinge);
	}

	private static ModelPart.Cube cube(int u, int v, float x, float y, float h, float hinge, float grow, Set<Direction> faces) { return new ModelPart.Cube(u, v, x, y, -2 - hinge, 4, h, 4, grow, h == 0 ? grow : 0, grow, false, 64, 64, faces); }

	/** Hangs where the whole limb hangs, turned as it is, bent by so many degrees. */
	public void like(ModelPart whole, double bend) {
		upper.setPos(whole.x, whole.y, whole.z); upper.setRotation(whole.xRot, whole.yRot, whole.zRot); lower.xRot = (float) Math.toRadians(leg ? bend : -bend); show(whole, true);
	}
	public void show(ModelPart whole, boolean bent) { upper.visible = bent; whole.visible = !bent; }
}
