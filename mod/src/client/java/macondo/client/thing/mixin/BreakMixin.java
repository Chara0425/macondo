package macondo.client.thing.mixin;

import macondo.thing.ThingItem;
import macondo.thing.Things;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.MultiPlayerGameMode;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.GameType;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Out of a cell with several things only the one looked at goes, on the player's own screen too. */
@Mixin(MultiPlayerGameMode.class)
public class BreakMixin {
	@Shadow @Final private Minecraft minecraft;
	@Shadow private GameType localPlayerMode;

	@Inject(method = "destroyBlock", at = @At("HEAD"), cancellable = true)
	private void macondo$take(BlockPos p, CallbackInfoReturnable<Boolean> ci) {
		if (minecraft.level == null || minecraft.player == null || !minecraft.level.getBlockState(p).is(Things.BLOCK) || minecraft.player.blockActionRestricted(minecraft.level, p, localPlayerMode)) return;
		if (ThingItem.take(minecraft.level, minecraft.player, p)) ci.setReturnValue(true);
	}
}
