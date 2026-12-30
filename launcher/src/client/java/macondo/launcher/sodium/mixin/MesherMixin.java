package macondo.launcher.sodium.mixin;

import macondo.client.mesh.Models;
import macondo.launcher.sodium.Through;
import net.fabricmc.loader.api.FabricLoader;
import net.irisshaders.iris.api.v0.IrisApi;
import net.minecraft.core.BlockPos;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Pseudo
@Mixin(targets = "macondo.client.mesh.Mesher", remap = false)
public class MesherMixin {
	@Unique private static final boolean IRIS = FabricLoader.getInstance().isModLoaded("iris");

	/** The town leaves its painted light out as soon as the shaders of Iris make the real one, as it does with OptiFine's. */
	@Inject(method = "shading", at = @At("HEAD"), cancellable = true)
	private static void launcher$shaders(CallbackInfoReturnable<Boolean> ci) { ci.setReturnValue(IRIS && IrisApi.getInstance().isShaderPackInUse()); }

	@Shadow private int ring; @Unique private int launcher$ring = -1;

	/** A piece longer than a section is drawn by all sections it crosses, always in strips; Through keeps those that belong here. */
	@ModifyVariable(method = "draw", at = @At("HEAD"), argsOnly = true, ordinal = 1)
	private boolean launcher$long(boolean shared, Models.Model m, float[] a, int light, BlockPos p, boolean glass, boolean same) {
		if (!shared) return false; float s = 0; for (int i = 0; i < 3; i++) s = Math.max(s, (float) Math.sqrt(a[i] * a[i] + a[4 + i] * a[4 + i] + a[8 + i] * a[8 + i])); if (m.size() * s <= 16) return true;
		launcher$ring = ring; ring = 0; Through.cut(true); return false;
	}

	@Inject(method = "draw", at = @At("RETURN"))
	private void launcher$short(CallbackInfo ci) { if (launcher$ring >= 0) { ring = launcher$ring; launcher$ring = -1; Through.cut(false); } }
}
