package macondo.client.thing.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import macondo.client.thing.PackClient;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.state.BlockOutlineRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(LevelRenderer.class)
public class BlockOutlineMixin {
	@Inject(method = "renderHitOutline", at = @At("HEAD"), cancellable = true)
	private void macondo$outline(PoseStack p, VertexConsumer v, double x, double y, double z, BlockOutlineRenderState s, int color, float width, CallbackInfo ci) { if (PackClient.outline(p, v, x, y, z, s, color, width)) ci.cancel(); }
}
