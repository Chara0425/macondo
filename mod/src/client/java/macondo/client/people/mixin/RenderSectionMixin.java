package macondo.client.people.mixin;

import macondo.client.people.Crowd;
import net.minecraft.client.renderer.chunk.RenderRegionCache;
import net.minecraft.client.renderer.chunk.SectionMesh;
import net.minecraft.client.renderer.chunk.SectionRenderDispatcher;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Tells the crowd which guest list the terrain on the screen was built from. */
@Mixin(SectionRenderDispatcher.RenderSection.class)
public abstract class RenderSectionMixin {
	@Unique private volatile int macondo$asked;

	@Shadow public abstract long getSectionNode();

	@Inject(method = "createCompileTask", at = @At("HEAD"))
	private void macondo$ask(RenderRegionCache c, CallbackInfoReturnable<SectionRenderDispatcher.RenderSection.CompileTask> ci) { macondo$asked = Crowd.version; }

	@Inject(method = "setSectionMesh", at = @At("HEAD"))
	private void macondo$built(SectionMesh m, CallbackInfo ci) { Crowd.built(getSectionNode(), macondo$asked); }
}
