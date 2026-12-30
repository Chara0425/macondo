package macondo.launcher.sodium.mixin;

import macondo.thing.ThingBlockEntity;
import net.caffeinemc.mods.sodium.client.world.LevelSlice;
import net.caffeinemc.mods.sodium.client.world.cloned.ClonedChunkSectionCache;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Sodium's builder sees 2 blocks beyond its section, the game's own sees 16. Things reach further than 2, and would be black at that end. */
@Mixin(value = LevelSlice.class, remap = false)
public class LevelSliceMixin {
	@Unique private static boolean launcher$things;

	@Inject(method = "prepare", at = @At("HEAD"))
	private static void launcher$look(Level l, SectionPos at, ClonedChunkSectionCache c, CallbackInfoReturnable<?> ci) {
		launcher$things = false; for (BlockEntity e : l.getChunk(at.x(), at.z()).getBlockEntities().values()) if (e instanceof ThingBlockEntity && e.getBlockPos().getY() >> 4 == at.y()) { launcher$things = true; return; }
	}

	@ModifyConstant(method = "prepare", constant = @Constant(intValue = 2))
	private static int launcher$further(int two) { return launcher$things ? 16 : two; }
}
