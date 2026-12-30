package macondo.client.mixin;

import macondo.Macondo;
import macondo.client.Tongue;
import net.minecraft.client.gui.components.LogoRenderer;
import net.minecraft.resources.Identifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** Under the title stands which Minecraft this is. */
@Mixin(LogoRenderer.class)
public class LogoRendererMixin {
	@ModifyArg(method = "renderLogo(Lnet/minecraft/client/gui/GuiGraphics;IFI)V", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/gui/GuiGraphics;blit(Lcom/mojang/blaze3d/pipeline/RenderPipeline;Lnet/minecraft/resources/Identifier;IIFFIIIII)V", ordinal = 1), index = 1)
	private Identifier macondo$edition(Identifier vanilla) { return Macondo.id(Tongue.now().file("textures/gui/title/edition", ".png")); }
}
