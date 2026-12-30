package macondo.film.mixin;

import macondo.film.Film;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(Minecraft.class)
public class MinecraftMixin {
	@Inject(method = "runTick", at = @At("HEAD"))
	private void film$next(boolean ticks, CallbackInfo ci) { Film.next((Minecraft) (Object) this); }

	@ModifyArg(method = "runTick", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/DeltaTracker$Timer;advanceTime(JZ)I"), index = 0)
	private long film$clock(long now) { return Film.clock(now); }

	@Inject(method = "runTick", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/pipeline/RenderTarget;blitToScreen()V"))
	private void film$take(boolean ticks, CallbackInfo ci) { Film.take((Minecraft) (Object) this); }

	/** The server is slowed down together with the pictures; the game's own tick stays a twentieth of a second of the film. */
	@Inject(method = "getTickTargetMillis", at = @At("HEAD"), cancellable = true)
	private void film$tick(float f, CallbackInfoReturnable<Float> ci) { if (Film.on()) ci.setReturnValue(f); }
}
