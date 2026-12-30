package macondo.map;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;

/** What the last wind carries away; the player's side fills and draws it. */
public class Gale extends Mover {
	public Gale(EntityType<?> t, Level l) { super(t, l); }
	@Override public boolean shouldRenderAtSqrDistance(double d) { return true; }
}
