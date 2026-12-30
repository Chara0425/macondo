package macondo.film.mixin;

import macondo.film.Acted;
import macondo.film.Film;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.EntityType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Where the maker of the map stands at this moment of the film. */
@Mixin(AvatarRenderer.class)
public class AvatarRendererMixin {
	@Inject(method = "extractRenderState(Lnet/minecraft/world/entity/Avatar;Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;F)V", at = @At("TAIL"))
	private void film$act(Avatar a, AvatarRenderState s, float part, CallbackInfo ci) {
		double[] r = a.getType() == EntityType.MANNEQUIN ? Film.row() : null; ((Acted) s).macondo$row(r); if (r == null) return;
		s.x = r[0]; s.y = r[1]; s.z = r[2]; s.bodyRot = (float) r[3]; s.yRot = (float) r[4]; s.xRot = (float) r[5]; s.walkAnimationSpeed = 0; s.capeFlap = (float) r[19]; s.capeLean = (float) r[20]; s.capeLean2 = (float) r[21];
	}
}
