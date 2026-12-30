package macondo.client.mixin;

import macondo.client.Tongue;
import net.minecraft.client.gui.components.StringWidget;
import net.minecraft.client.gui.layouts.LinearLayout;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.options.LanguageSelectScreen;
import net.minecraft.client.gui.screens.options.OptionsSubScreen;
import net.minecraft.client.Options;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/** Under the list of languages stands which of them the town speaks. */
@Mixin(LanguageSelectScreen.class)
public abstract class LanguageSelectScreenMixin extends OptionsSubScreen {
	private LanguageSelectScreenMixin(Screen last, Options o, Component title) { super(last, o, title); }

	@ModifyVariable(method = "addFooter", at = @At("STORE"), ordinal = 0)
	private LinearLayout macondo$note(LinearLayout l) { layout.setFooterHeight(70); l.addChild(new StringWidget(Tongue.note(), font)); return l; }
}
