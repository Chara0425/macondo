package macondo.client.mixin;

import macondo.Macondo;
import net.minecraft.client.renderer.PanoramaRenderer;
import net.minecraft.resources.Identifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** The veil between the town and the buttons, without the colour a resource pack may give it. */
@Mixin(PanoramaRenderer.class)
public class PanoramaVeilMixin {
	@ModifyArg(method = "render", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/gui/GuiGraphics;blit(Lcom/mojang/blaze3d/pipeline/RenderPipeline;Lnet/minecraft/resources/Identifier;IIFFIIIIII)V"), index = 1)
	private Identifier macondo$veil(Identifier vanilla) { return Macondo.id("textures/gui/title/veil.png"); }
}
