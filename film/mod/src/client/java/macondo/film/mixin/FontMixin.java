package macondo.film.mixin;

import macondo.film.Han;
import net.minecraft.client.gui.Font;
import net.minecraft.util.FormattedCharSequence;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(Font.class)
public class FontMixin {
	@Inject(method = "prepareText(Ljava/lang/String;FFIZI)Lnet/minecraft/client/gui/Font$PreparedText;", at = @At("HEAD"))
	private void film$string(String s, float x, float y, int c, boolean shadow, int back, CallbackInfoReturnable<?> ci) { Han.look(s); }

	@Inject(method = "prepareText(Lnet/minecraft/util/FormattedCharSequence;FFIZZI)Lnet/minecraft/client/gui/Font$PreparedText;", at = @At("HEAD"))
	private void film$sequence(FormattedCharSequence s, float x, float y, int c, boolean shadow, boolean b, int back, CallbackInfoReturnable<?> ci) { if (Han.ON) { StringBuilder t = new StringBuilder(); s.accept((i, style, p) -> { t.appendCodePoint(p); return true; }); Han.look(t.toString()); } }
}
