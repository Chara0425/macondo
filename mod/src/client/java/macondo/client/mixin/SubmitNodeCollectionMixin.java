package macondo.client.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import java.util.function.Function;
import net.minecraft.client.renderer.ItemBlockRenderTypes;
import net.minecraft.client.renderer.SubmitNodeCollection;
import net.minecraft.client.renderer.block.model.BlockStateModel;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** With OptiFine the list in which Fabric puts the boards of item frames, the mushrooms on mooshrooms and the heads of snow golems is never drawn. They go the game's own way again. */
@Mixin(value = SubmitNodeCollection.class, priority = 1500)
public abstract class SubmitNodeCollectionMixin {
	@Shadow public abstract void submitBlockModel(PoseStack p, RenderType t, BlockStateModel m, float r, float g, float b, int light, int overlay, int outline);

	@Inject(method = "submitBlockStateModel", at = @At("HEAD"), cancellable = true, remap = false)
	private void macondo$plain(PoseStack p, Function<ChunkSectionLayer, RenderType> t, BlockStateModel m, float r, float g, float b, int light, int overlay, int outline, BlockAndTintGetter l, BlockPos pos, BlockState s, CallbackInfo ci) {
		submitBlockModel(p, t.apply(ItemBlockRenderTypes.getChunkRenderType(s)), m, r, g, b, light, overlay, outline); ci.cancel();
	}
}
