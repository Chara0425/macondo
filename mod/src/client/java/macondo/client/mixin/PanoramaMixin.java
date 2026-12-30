package macondo.client.mixin;

import macondo.Macondo;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.resources.Identifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** Behind the title one sees the town. */
@Mixin(GameRenderer.class)
public class PanoramaMixin {
	@ModifyArg(method = "<init>", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/CubeMap;<init>(Lnet/minecraft/resources/Identifier;)V"))
	private static Identifier macondo$town(Identifier vanilla) { return Macondo.id("textures/gui/title/panorama"); }
}
