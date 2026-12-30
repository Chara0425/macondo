package macondo.client.people.mixin;

import macondo.map.MapInit;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The town's animals, which stand still, are not drawn beyond 48 blocks. */
@Mixin(EntityRenderDispatcher.class)
public class EntityRenderDispatcherMixin {
	@Inject(method = "shouldRender", at = @At("HEAD"), cancellable = true)
	private void macondo$near(Entity e, Frustum f, double x, double y, double z, CallbackInfoReturnable<Boolean> ci) { if (MapInit.seen != null && e instanceof Mob m && m.isNoAi() && e.distanceToSqr(x, y, z) > 48 * 48) ci.setReturnValue(false); }
}
