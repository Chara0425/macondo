package macondo.map;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Fishes swimming in rings, in water or through the wet air of a house in the fourth year of rain. */
public class Shoal extends Mover {
	/** Every fish: shape, x y z from the entity, direction, size; fishes parted by semicolons. */
	private static final EntityDataAccessor<String> FISH = SynchedEntityData.defineId(Shoal.class, EntityDataSerializers.STRING);

	public record Fish(String shape, float x, float y, float z, float yaw, float size) {}
	private Fish[] fish = {}; private String read = "";

	public Shoal(EntityType<?> t, Level l) { super(t, l); }

	public Fish[] fish() {
		String s = entityData.get(FISH);
		if (!s.equals(read)) { read = s; String[] l = s.split(";"); fish = new Fish[l.length]; for (int i = 0; i < l.length; i++) { String[] w = l[i].split(" "); fish[i] = new Fish(w[0], Float.parseFloat(w[1]), Float.parseFloat(w[2]), Float.parseFloat(w[3]), Float.parseFloat(w[4]), Float.parseFloat(w[5])); } }
		return fish;
	}

	@Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(FISH, "fish_tropical 0 .5 0 0 .3"); }
	@Override protected void readAdditionalSaveData(ValueInput in) { entityData.set(FISH, in.getStringOr("fish", "fish_tropical 0 .5 0 0 .3")); }
	@Override protected void addAdditionalSaveData(ValueOutput out) { out.putString("fish", entityData.get(FISH)); }
}
