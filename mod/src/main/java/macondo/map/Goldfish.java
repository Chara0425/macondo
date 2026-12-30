package macondo.map;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** One of the little gold fishes lying about in the town. Taken ones are only hidden: once the tin has melted them they lie here again. */
public class Goldfish extends Mover {
	private static final EntityDataAccessor<Boolean> TAKEN = SynchedEntityData.defineId(Goldfish.class, EntityDataSerializers.BOOLEAN);
	/** Which round of the melting it was taken in. */
	private int round;

	public Goldfish(EntityType<?> t, Level l) { super(t, l); }

	public boolean taken() { return entityData.get(TAKEN); }

	@Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(TAKEN, false); }
	@Override protected void readAdditionalSaveData(ValueInput in) { entityData.set(TAKEN, in.getBooleanOr("taken", false)); round = in.getIntOr("round", 0); }
	@Override protected void addAdditionalSaveData(ValueOutput out) { out.putBoolean("taken", taken()); out.putInt("round", round); }

	@Override public void tick() {
		if (level().isClientSide()) { if (!taken() && random.nextInt(34) == 0 && level().getNearestPlayer(this, 14) != null) level().addParticle(MapInit.GLINT, getX() + random.nextGaussian() * .14, getY() + .25 + random.nextGaussian() * .1, getZ() + random.nextGaussian() * .14, 0, 0, 0); }
		else if (taken() && tickCount % 20 == 0 && MapRules.now != null && MapRules.now.state.melted != round) entityData.set(TAKEN, false);
	}

	@Override public boolean isPickable() { return !taken(); }

	@Override public InteractionResult interact(Player p, InteractionHand h) {
		if (h != InteractionHand.MAIN_HAND || taken()) return InteractionResult.PASS;
		if (p instanceof ServerPlayer q) { if (MapRules.now == null) MapRules.say(q, "一条小金鱼。作坊里还有二十四条。", 0xFFCF4A); else if (MapRules.now.take(q, position())) { round = MapRules.now.state.melted; entityData.set(TAKEN, true); } }
		return InteractionResult.SUCCESS;
	}
}
