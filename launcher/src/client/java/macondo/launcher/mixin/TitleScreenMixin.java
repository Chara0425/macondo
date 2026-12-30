package macondo.launcher.mixin;

import java.util.List;
import macondo.launcher.Road;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.SpriteIconButton;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The game's own title screen without single player, multiplayer and Realms. In their three places: the way to Macondo, the settings, the way out; the two small buttons stand beside the last. */
@Mixin(value = TitleScreen.class, priority = 1100)
public abstract class TitleScreenMixin extends Screen {
	private TitleScreenMixin(Component title) { super(title); }

	@Inject(method = "init", at = @At("TAIL"))
	private void launcher$only(CallbackInfo ci) {
		int x = width / 2 - 100, y = height / 4 + 48;
		for (var w : List.copyOf(children())) if (w instanceof Button b) {
			if (b instanceof SpriteIconButton) b.setY(y + 48); else if (launcher$is(b, "menu.options")) launcher$put(b, x, y + 24); else if (launcher$is(b, "menu.quit")) launcher$put(b, x, y + 48); else if (b.getWidth() == 200) removeWidget(b);
		}
		addRenderableWidget(Button.builder(Component.literal("去马孔多"), q -> Road.go(this)).bounds(x, y, 200, 20).tooltip(Tooltip.create(Component.literal("往西走，天就会黑"))).build());
	}

	@Unique private static boolean launcher$is(Button b, String key) { return b.getMessage().getContents() instanceof TranslatableContents t && t.getKey().equals(key); }
	@Unique private static void launcher$put(AbstractWidget b, int x, int y) { b.setPosition(x, y); b.setWidth(200); }
}
