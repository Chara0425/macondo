package macondo.launcher;

import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import org.lwjgl.glfw.GLFW;

/** Nearer while a key is held, as OptiFine has it: a quarter of the angle, and the head turns softly meanwhile. */
public final class Zoom {
	private static final KeyMapping KEY = new KeyMapping("key.macondo_launcher.zoom", InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_C, KeyMapping.Category.MISC);
	private static boolean near, soft;

	static void init() {
		KeyBindingHelper.registerKeyBinding(KEY);
		ClientTickEvents.END_CLIENT_TICK.register(mc -> { boolean now = near(mc); if (now == near) return; if (now) { soft = mc.options.smoothCamera; mc.options.smoothCamera = true; } else mc.options.smoothCamera = soft; near = now; });
	}

	private static boolean near(Minecraft mc) { return mc.player != null && mc.screen == null && KEY.isDown(); }
	public static float of(float angle) { return near(Minecraft.getInstance()) ? angle / 4 : angle; }
	private Zoom() {}
}
