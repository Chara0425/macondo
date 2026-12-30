package macondo.client.mixin;

import com.mojang.blaze3d.opengl.GlCommandEncoder;
import com.mojang.blaze3d.opengl.GlStateManager;
import com.mojang.blaze3d.pipeline.RenderPipeline;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** A boat keeps the water out of itself with a sheet that writes no colour. If it is the last thing drawn, the writing stays off, the light of OptiFine's shaders goes nowhere and the whole picture turns white. */
@Mixin(GlCommandEncoder.class)
public class GlCommandEncoderMixin {
	@Shadow private RenderPipeline lastPipeline;

	@Inject(method = "finishRenderPass", at = @At("TAIL"))
	private void macondo$write(CallbackInfo ci) { if (lastPipeline != null && !lastPipeline.isWriteColor()) { lastPipeline = null; GlStateManager._colorMask(true, true, true, true); } }
}
