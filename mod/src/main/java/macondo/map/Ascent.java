package macondo.map;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Remedios going up to heaven with the good sheets, again and again. */
public class Ascent extends Mover {
	private static final EntityDataAccessor<Float> TOP = SynchedEntityData.defineId(Ascent.class, EntityDataSerializers.FLOAT);

	public Ascent(EntityType<?> t, Level l) { super(t, l); }

	/** How many blocks above her start she is out of sight. */
	public float top() { return entityData.get(TOP); }

	@Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(TOP, 78F); }
	@Override protected void readAdditionalSaveData(ValueInput in) { entityData.set(TOP, in.getFloatOr("top", 78)); }
	@Override protected void addAdditionalSaveData(ValueOutput out) { out.putFloat("top", top()); }
	@Override public boolean shouldRenderAtSqrDistance(double d) { return d < 240 * 240; }
}
