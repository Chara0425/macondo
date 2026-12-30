package macondo.film.mixin;

import macondo.film.Acted;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

@Mixin(AvatarRenderState.class)
public class AvatarRenderStateMixin implements Acted {
	@Unique private double[] macondo$row;
	@Override public void macondo$row(double[] row) { macondo$row = row; }
	@Override public double[] macondo$row() { return macondo$row; }
}
