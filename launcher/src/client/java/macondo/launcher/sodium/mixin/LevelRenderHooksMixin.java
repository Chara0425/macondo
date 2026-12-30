package macondo.launcher.sodium.mixin;

import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import macondo.client.people.Crowd;
import macondo.launcher.sodium.Through;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Pseudo
@Mixin(targets = "net.caffeinemc.mods.sodium.fabric.level.FabricLevelRenderHooks", remap = false)
public class LevelRenderHooksMixin {
	@Inject(method = "retrieveChunkMeshAppenders", at = @At("RETURN"), cancellable = true)
	private void launcher$ask(Level l, BlockPos at, CallbackInfoReturnable<List<?>> ci) { List<Object> all = new ArrayList<>(ci.getReturnValue()); all.add(new Through.Section(at.immutable(), Crowd.version)); ci.setReturnValue(all); }

	@Inject(method = "runChunkMeshAppenders", at = @At("HEAD"))
	private void launcher$bake(List<?> sections, Function<ChunkSectionLayer, VertexConsumer> layers, @Coerce BlockAndTintGetter level, CallbackInfo ci) { Through.bake(sections, layers, level); }

	/** The rest is for whoever else has something to add. */
	@ModifyVariable(method = "runChunkMeshAppenders", at = @At("HEAD"), argsOnly = true)
	private List<?> launcher$others(List<?> sections) { return sections.stream().filter(s -> !(s instanceof Through.Section)).toList(); }
}
