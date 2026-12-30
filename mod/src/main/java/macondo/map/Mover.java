package macondo.map;

import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Something small that moves by itself in the eyes of the player only: the entity just marks the place. */
abstract class Mover extends Entity {
	Mover(EntityType<?> t, Level l) { super(t, l); noPhysics = true; }

	@Override public void tick() {}
	@Override protected void defineSynchedData(SynchedEntityData.Builder b) {}
	@Override protected void readAdditionalSaveData(ValueInput in) {}
	@Override protected void addAdditionalSaveData(ValueOutput out) {}
	@Override public boolean hurtServer(ServerLevel l, DamageSource s, float f) { return false; }
	@Override public PushReaction getPistonPushReaction() { return PushReaction.IGNORE; }
	@Override public boolean isIgnoringBlockTriggers() { return true; }
	@Override public boolean shouldRenderAtSqrDistance(double d) { return d < 96 * 96; }
}
