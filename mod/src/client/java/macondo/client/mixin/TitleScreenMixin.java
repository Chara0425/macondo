package macondo.client.mixin;

import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The way to Macondo takes the place of the Realms button, as long as the map is among the saves. */
@Mixin(TitleScreen.class)
public abstract class TitleScreenMixin extends Screen {
	private static final String[] SAVES = {"马孔多", "Macondo"};

	private TitleScreenMixin(Component title) { super(title); }

	@Inject(method = "init", at = @At("TAIL"))
	private void macondo$way(CallbackInfo ci) {
		String save = null; for (String s : SAVES) if (save == null && minecraft.getLevelSource().levelExists(s)) save = s; if (save == null) return; String town = save;
		for (GuiEventListener w : children()) if (w instanceof Button b && b.getMessage().getContents() instanceof TranslatableContents t && t.getKey().equals("menu.online")) {
			removeWidget(b);
			addRenderableWidget(Button.builder(Component.literal("去马孔多"), q -> minecraft.createWorldOpenFlows().openWorld(town, () -> minecraft.setScreen(this))).bounds(b.getX(), b.getY(), b.getWidth(), b.getHeight()).tooltip(Tooltip.create(Component.literal("往西走，天就会黑"))).build());
			return;
		}
	}
}
