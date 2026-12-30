package macondo.client.mixin;

import macondo.Macondo;
import macondo.client.Tongue;
import net.minecraft.client.resources.SplashManager;
import net.minecraft.resources.Identifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** The yellow lines beside the title are the town's own, whatever pack is on. */
@Mixin(SplashManager.class)
public class SplashManagerMixin {
	@ModifyArg(method = "prepare(Lnet/minecraft/server/packs/resources/ResourceManager;Lnet/minecraft/util/profiling/ProfilerFiller;)Ljava/util/List;", at = @At(value = "INVOKE", target = "Lnet/minecraft/server/packs/resources/ResourceManager;openAsReader(Lnet/minecraft/resources/Identifier;)Ljava/io/BufferedReader;"))
	private Identifier macondo$lines(Identifier vanilla) { return Macondo.id(Tongue.now().file("texts/splashes", ".txt")); }
}
