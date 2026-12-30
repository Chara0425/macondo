package macondo.launcher.sodium.mixin;

import java.util.HashSet;
import java.util.Set;
import net.caffeinemc.mods.sodium.client.render.chunk.RenderSection;
import net.caffeinemc.mods.sodium.client.render.chunk.RenderSectionManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** A section asked for once more while Sodium is still at its first build is built again afterwards: Sodium itself forgets that, and small things and people near the eye would be missing. */
@Mixin(value = RenderSectionManager.class, remap = false)
public abstract class RenderSectionManagerMixin {
	@Shadow public abstract void scheduleRebuild(int x, int y, int z, boolean playerChanged);
	@Shadow private RenderSection getRenderSection(int x, int y, int z) { throw new AssertionError(); }
	@Unique private final Set<RenderSection> launcher$later = new HashSet<>();

	@Inject(method = "scheduleRebuild", at = @At("HEAD"))
	private void launcher$later(int x, int y, int z, boolean playerChanged, CallbackInfo ci) { RenderSection s = getRenderSection(x, y, z); if (s != null && !s.isBuilt() && s.getRunningJob() != null) launcher$later.add(s); }

	@Inject(method = "uploadChunks", at = @At("TAIL"))
	private void launcher$now(CallbackInfo ci) { if (!launcher$later.isEmpty()) launcher$later.removeIf(s -> { if (s.isBuilt() && !s.isDisposed()) scheduleRebuild(s.getChunkX(), s.getChunkY(), s.getChunkZ(), false); return s.isBuilt() || s.isDisposed(); }); }
}
