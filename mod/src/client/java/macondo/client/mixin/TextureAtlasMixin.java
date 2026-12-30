package macondo.client.mixin;

import macondo.client.mesh.Models;
import net.minecraft.client.renderer.texture.SpriteLoader;
import net.minecraft.client.renderer.texture.TextureAtlas;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(TextureAtlas.class)
public class TextureAtlasMixin {
	@Inject(method = "upload", at = @At("RETURN"))
	private void macondo$stitched(SpriteLoader.Preparations p, CallbackInfo ci) { TextureAtlas a = (TextureAtlas) (Object) this; if (a.location().equals(TextureAtlas.LOCATION_BLOCKS)) Models.stitched(a); }
}
