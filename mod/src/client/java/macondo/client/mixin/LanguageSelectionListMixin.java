package macondo.client.mixin;

import java.util.SortedMap;
import macondo.client.Tongue;
import net.minecraft.client.resources.language.LanguageInfo;
import net.minecraft.client.resources.language.LanguageManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** The three languages the town speaks stand at the head of the list. */
@Mixin(targets = "net.minecraft.client.gui.screens.options.LanguageSelectScreen$LanguageSelectionList")
public class LanguageSelectionListMixin {
	@Redirect(method = {"<init>", "filterEntries"}, at = @At(value = "INVOKE", target = "Lnet/minecraft/client/resources/language/LanguageManager;getLanguages()Ljava/util/SortedMap;"))
	private SortedMap<String, LanguageInfo> macondo$first(LanguageManager m) { return Tongue.first(m.getLanguages()); }
}
