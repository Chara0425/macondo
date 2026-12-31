package macondo.launcher.mixin;

import java.util.List;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.PauseScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The pause menu says no more than the title screen does: back to the town, the settings, the way out. */
@Mixin(PauseScreen.class)
public abstract class PauseScreenMixin extends Screen {
	private PauseScreenMixin(Component title) { super(title); }

	@Shadow private Button disconnectButton;

	@Inject(method = "init", at = @At("TAIL"))
	private void launcher$only(CallbackInfo ci) {
		int y = 0;
		for (var w : List.copyOf(children())) if (w instanceof Button b) {
			if (launcher$is(b, "menu.returnToGame")) y = b.getY(); else if (launcher$is(b, "menu.options")) launcher$put(b, y + 24); else if (b == disconnectButton) launcher$put(b, y + 48); else removeWidget(b);
		}
	}

	@Unique private static boolean launcher$is(Button b, String key) { return b.getMessage().getContents() instanceof TranslatableContents t && t.getKey().equals(key); }
	@Unique private void launcher$put(Button b, int y) { b.setWidth(204); b.setPosition(width / 2 - 102, y); }
}
