package macondo.client.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.VertexSorting;
import java.util.Map;
import macondo.client.mesh.Mesher;
import macondo.thing.ThingBlockEntity;
import net.minecraft.client.renderer.SectionBufferBuilderPack;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.chunk.RenderSectionRegion;
import net.minecraft.client.renderer.chunk.SectionCompiler;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Without OptiFine, Fabric's own renderer draws the blocks and BlockRenderDispatcher is never asked: things and people go into the terrain here. */
@Mixin(SectionCompiler.class)
public abstract class IndigoMixin {
	@Shadow private BufferBuilder getOrBeginLayer(Map<ChunkSectionLayer, BufferBuilder> map, SectionBufferBuilderPack pack, ChunkSectionLayer layer) { throw new AssertionError(); }

	@Inject(method = "compile", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;getRenderShape()Lnet/minecraft/world/level/block/RenderShape;"))
	private void macondo$things(SectionPos s, RenderSectionRegion l, VertexSorting v, SectionBufferBuilderPack pack, CallbackInfoReturnable<SectionCompiler.Results> ci, @Local(ordinal = 2) BlockPos p, @Local BlockState b, @Local Map<ChunkSectionLayer, BufferBuilder> map) {
		boolean guest = Mesher.guests.containsKey(p.asLong()); ThingBlockEntity e = b.hasBlockEntity() && l.getBlockEntity(p) instanceof ThingBlockEntity q ? q : null; if (!guest && e == null) return;
		Mesher t = Mesher.get(); t.begin(map, k -> getOrBeginLayer(map, pack, k)); t.enter(l, p, p.getX() & 15, p.getY() & 15, p.getZ() & 15); if (guest) t.visit(p); if (e != null) t.things(e);
	}
}
