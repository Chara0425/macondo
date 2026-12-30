package macondo.client.mixin;

import com.mojang.blaze3d.vertex.BufferBuilder;
import java.util.Map;
import macondo.client.mesh.Mesher;
import net.minecraft.client.renderer.SectionBufferBuilderPack;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.chunk.SectionCompiler;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Lets the mesher reach every layer of the section being built, with OptiFine and without. */
@Mixin(SectionCompiler.class)
public abstract class SectionCompilerMixin {
	@Shadow private BufferBuilder getOrBeginLayer(Map<ChunkSectionLayer, BufferBuilder> map, SectionBufferBuilderPack pack, ChunkSectionLayer layer) { throw new AssertionError(); }

	@Inject(method = "getOrBeginLayer", at = @At("HEAD"))
	private void macondo$remember(Map<ChunkSectionLayer, BufferBuilder> map, SectionBufferBuilderPack pack, ChunkSectionLayer layer, CallbackInfoReturnable<BufferBuilder> ci) { Mesher.get().begin(map, l -> getOrBeginLayer(map, pack, l)); }
}
