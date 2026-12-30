package macondo.launcher.sodium.mixin;

import macondo.launcher.sodium.Through;
import net.minecraft.core.SectionPos;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Whoever has become part of the terrain, or has left it, changes over in the moment the new terrain is on the screen. */
@Pseudo
@Mixin(targets = "net.caffeinemc.mods.sodium.client.render.chunk.RenderSection", remap = false)
public class RenderSectionMixin {
	@Shadow @Final private int chunkX, chunkY, chunkZ;

	@Inject(method = "setInfo", at = @At("TAIL"))
	private void launcher$shown(CallbackInfoReturnable<Boolean> ci) { Through.shown(SectionPos.asLong(chunkX, chunkY, chunkZ)); }
}
