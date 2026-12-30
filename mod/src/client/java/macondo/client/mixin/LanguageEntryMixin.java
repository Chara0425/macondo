package macondo.client.mixin;

import macondo.client.Tongue;
import net.minecraft.client.resources.language.LanguageInfo;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(targets = "net.minecraft.client.gui.screens.options.LanguageSelectScreen$LanguageSelectionList$Entry")
public class LanguageEntryMixin {
	@Redirect(method = "<init>", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/resources/language/LanguageInfo;toComponent()Lnet/minecraft/network/chat/Component;"))
	private Component macondo$mark(LanguageInfo i) { return Tongue.marked(i); }
}
