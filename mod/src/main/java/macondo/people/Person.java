package macondo.people;

import java.util.function.BiConsumer;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ColorParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.InterpolationHandler;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Somebody of Macondo. Does nothing on the server; everything alive about it is drawn by the player's own game (macondo.client.people). The position is where the feet of a standing figure are, a sitting one's seat is .6 of its size above that. */
public class Person extends Entity {
	private static final EntityDataAccessor<Look> LOOK = SynchedEntityData.defineId(Person.class, PeopleInit.LOOKS);
	/** Told by the game's client when a player speaks to somebody. */
	public static BiConsumer<Person, Player> spoken = (a, b) -> {};
	/** The client's side of this person. */
	public Object body;
	private final InterpolationHandler path = new InterpolationHandler(this, 3);

	public Person(EntityType<?> t, Level l) { super(t, l); }

	public Look look() { return entityData.get(LOOK); }
	public void dress(Look l) { entityData.set(LOOK, l); setBoundingBox(makeBoundingBox()); }

	/** Which part of the town this one belongs to (known to the server only). */
	public String home = "";

	@Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(LOOK, Look.NOBODY); }
	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> d) { super.onSyncedDataUpdated(d); if (LOOK.equals(d)) setBoundingBox(makeBoundingBox()); }
	@Override protected void readAdditionalSaveData(ValueInput in) { in.read(Look.MAP).or(() -> in.getString("who").map(Cast.ALL::get).map(Cast.Entry::look)).ifPresent(this::dress); home = in.getStringOr("home", ""); }
	@Override protected void addAdditionalSaveData(ValueOutput out) { out.store(Look.MAP, look()); if (!home.isEmpty()) out.putString("home", home); }

	@Override public void tick() { if (level().isClientSide()) path.interpolate(); }
	@Override public InterpolationHandler getInterpolation() { return path; }

	/** Height of the eyes above the position. */
	public double eyes() { Look l = look(); return l.scale() * (l.stance() == Look.Stance.CROUCHING ? 1.27 : l.stance() == Look.Stance.LYING || l.stance() == Look.Stance.SWIMMING ? .3 : 1.64); }

	@Override protected AABB makeBoundingBox(Vec3 p) {
		Look l = look(); double k = l.scale(), w = .3 * k, a = Math.toRadians(getYRot());
		return switch (l.stance()) {
			case STANDING -> new AABB(p.x - w, p.y, p.z - w, p.x + w, p.y + 1.85 * k, p.z + w);
			case CROUCHING -> new AABB(p.x - w, p.y, p.z - w, p.x + w, p.y + 1.45 * k, p.z + w);
			case SITTING -> { double x = p.x - Math.sin(a) * .25 * k, z = p.z + Math.cos(a) * .25 * k; w += .08; yield new AABB(x - w, p.y + .45 * k, z - w, x + w, p.y + 1.85 * k, z + w); }
			case LYING -> { double x = -Math.cos(a) * .94 * k, z = Math.sin(a) * .94 * k, u = Math.abs(x) + w, v = Math.abs(z) + w; yield new AABB(p.x + x - u, p.y - .22 * k, p.z + z - v, p.x + x + u, p.y + .28 * k, p.z + z + v); }
			case SWIMMING -> { double u = Math.abs(Math.sin(a)) * k + w, v = Math.abs(Math.cos(a)) * k + w; yield new AABB(p.x - u, p.y, p.z - v, p.x + u, p.y + .6 * k, p.z + v); }
		};
	}

	/** Whom a player's look meets within so many blocks, null if nobody. */
	public static @Nullable Person met(Player p, double far) {
		Vec3 a = p.getEyePosition(), b = a.add(p.getViewVector(1).scale(far)); Person best = null; double d = 1e9;
		for (Person q : p.level().getEntitiesOfClass(Person.class, new AABB(a, b).inflate(1))) if (q.getBoundingBox().clip(a, b).orElse(null) instanceof Vec3 h && h.distanceToSqr(a) < d) { d = h.distanceToSqr(a); best = q; }
		return best;
	}

	@Override public InteractionResult interact(Player p, InteractionHand h) {
		if (p.isSecondaryUseActive() && p.getItemInHand(h).getItem() instanceof AlbumItem) return AlbumItem.takeBack(this, p, p.getItemInHand(h));
		ItemStack s = p.getItemInHand(h); if (s.is(Items.NAME_TAG) && s.has(DataComponents.CUSTOM_NAME) && p.mayBuild()) {                       // a name tag names him anew
			if (!level().isClientSide()) { dress(look().named(s.get(DataComponents.CUSTOM_NAME).getString())); s.consume(1, p); } return InteractionResult.SUCCESS;
		}
		if (h == InteractionHand.OFF_HAND) return InteractionResult.PASS;
		if (level().isClientSide()) spoken.accept(this, p);
		return InteractionResult.CONSUME;
	}

	/** Smoke of the flash powder, and the flash itself. */
	public void puff(ServerLevel l) {
		double y = getY() + eyes() * .55; l.sendParticles(ParticleTypes.POOF, getX(), y, getZ(), 14, .25, .5, .25, .02); l.sendParticles(ParticleTypes.WHITE_ASH, getX(), y, getZ(), 24, .4, .7, .4, 0);
		l.sendParticles(ColorParticleOption.create(ParticleTypes.FLASH, 1, .95F, .82F), getX(), y + .3, getZ(), 1, 0, 0, 0, 0); l.playSound(null, getX(), y, getZ(), SoundEvents.FIRECHARGE_USE, SoundSource.NEUTRAL, .25F, 1.7F + Mth.randomBetween(random, -.1F, .1F));
	}

	@Override public boolean hurtServer(ServerLevel l, DamageSource s, float f) { if (!s.isCreativePlayer()) return false; puff(l); discard(); return true; }
	@Override public boolean isPickable() { return true; }
	@Override public boolean shouldRenderAtSqrDistance(double d) { return d < 128 * 128; }
	@Override public boolean ignoreExplosion(Explosion e) { return true; }
	@Override public PushReaction getPistonPushReaction() { return PushReaction.IGNORE; }
	@Override protected Component getTypeName() { return Component.literal(look().called()); }
	@Override public ItemStack getPickResult() { return AlbumItem.with(look()); }
}
