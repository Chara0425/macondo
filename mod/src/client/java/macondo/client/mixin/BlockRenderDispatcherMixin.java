package macondo.client.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.List;
import macondo.client.mesh.Mesher;
import macondo.thing.ThingBlockEntity;
import macondo.thing.Things;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.block.model.BlockModelPart;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;
import org.joml.Matrix4f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(BlockRenderDispatcher.class)
public class BlockRenderDispatcherMixin {
	@Inject(method = "renderBatched", at = @At("HEAD"), cancellable = true)
	private void macondo$things(BlockState s, BlockPos p, BlockAndTintGetter l, PoseStack ps, VertexConsumer v, boolean sides, List<BlockModelPart> parts, CallbackInfo ci) {
		boolean guest = !Mesher.guests.isEmpty() && Mesher.guests.containsKey(p.asLong()), thing = s.is(Things.BLOCK); if (!guest && !thing) return;
		Matrix4f m = ps.last().pose(); Mesher t = Mesher.get(); t.enter(l, p, m.m30(), m.m31(), m.m32()); if (guest) t.visit(p); if (!thing) return;
		if (l.getBlockEntity(p) instanceof ThingBlockEntity e) t.things(e);
		ci.cancel();
	}
}
