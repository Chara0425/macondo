package macondo.film.mixin;

import macondo.film.Film;
import net.minecraft.client.player.LocalPlayer;
import macondo.map.Gale;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(EntityRenderDispatcher.class)
public class EntityRenderDispatcherMixin {
	@Inject(method = "shouldRender", at = @At("HEAD"), cancellable = true)
	private void film$nobody(Entity e, Frustum f, double x, double y, double z, CallbackInfoReturnable<Boolean> ci) { if (Film.gone(e.getX(), e.getZ()) && e.getType() != EntityType.MANNEQUIN && !(e instanceof Gale) || Film.on() && e instanceof LocalPlayer p && p.isSpectator()) ci.setReturnValue(false); }
}
