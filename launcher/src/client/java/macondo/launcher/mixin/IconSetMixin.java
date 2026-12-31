package macondo.launcher.mixin;

import com.mojang.blaze3d.platform.IconSet;
import java.io.InputStream;
import java.util.List;
import java.util.stream.Stream;
import macondo.launcher.Road;
import net.minecraft.server.packs.resources.IoSupplier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The picture of the window: the colonel's little gold fish. */
@Mixin(IconSet.class)
public class IconSetMixin {
	@Inject(method = "getStandardIcons", at = @At("HEAD"), cancellable = true)
	private void launcher$fish(CallbackInfoReturnable<List<IoSupplier<InputStream>>> ci) {
		ci.setReturnValue(Stream.of(16, 32, 48, 128, 256).<IoSupplier<InputStream>>map(n -> () -> Road.class.getResourceAsStream("/assets/macondo_launcher/icon/" + n + ".png")).toList());
	}
}
