package macondo.client.mixin;

import java.util.Optional;
import macondo.client.Tongue;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Books, names of things, titles, messages: whatever the map or the server wrote in the town's words is read in the player's. What is saved stays as it was written. */
@Mixin(targets = "net.minecraft.network.chat.contents.PlainTextContents$LiteralContents")
public class LiteralContentsMixin {
	@Shadow @Final private String text;

	@Inject(method = "visit(Lnet/minecraft/network/chat/FormattedText$ContentConsumer;)Ljava/util/Optional;", at = @At("HEAD"), cancellable = true)
	private <T> void macondo$said(FormattedText.ContentConsumer<T> c, CallbackInfoReturnable<Optional<T>> ci) { String s = Tongue.of(text); if (s != text) ci.setReturnValue(c.accept(s)); }

	@Inject(method = "visit(Lnet/minecraft/network/chat/FormattedText$StyledContentConsumer;Lnet/minecraft/network/chat/Style;)Ljava/util/Optional;", at = @At("HEAD"), cancellable = true)
	private <T> void macondo$written(FormattedText.StyledContentConsumer<T> c, Style style, CallbackInfoReturnable<Optional<T>> ci) { String s = Tongue.of(text); if (s != text) ci.setReturnValue(c.accept(style, s)); }
}
