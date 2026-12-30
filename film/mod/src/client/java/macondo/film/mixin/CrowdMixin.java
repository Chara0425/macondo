package macondo.film.mixin;

import macondo.film.Film;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Pseudo
@Mixin(targets = "macondo.client.people.Crowd", remap = false)
public class CrowdMixin {
	/** People come alive from further off than when one plays: 48 blocks instead of 20. */
	@ModifyConstant(method = "tick", constant = {@Constant(doubleValue = 400), @Constant(doubleValue = 625)})
	private static double film$sooner(double d) { return Film.on() ? d == 400 ? 2304 : 2916 : d; }

	@Inject(method = "tick", at = @At("TAIL"), require = 1) private static void film$crowd(CallbackInfo ci) { Film.crowd(); }
}
