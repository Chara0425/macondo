package macondo.client.thing;

import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import macondo.Macondo;
import macondo.client.Tongue;
import macondo.client.people.Speech;
import macondo.thing.Piece;
import macondo.thing.Thing;
import macondo.thing.ThingBlockEntity;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import net.minecraft.util.Mth;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** The town writes Spanish: whoever points at something with letters on it reads above the hotbar what they mean. */
final class Reading {
	/** Pictures with letters in them: model -> meaning. */
	private static final Map<String, String> PICTURES = new HashMap<>();
	private static final int WIDE = 236;

	private static String seen = "", shown = ""; private static int since, sight, before;

	static void init() {
		try (InputStreamReader r = new InputStreamReader(Reading.class.getResourceAsStream("/data/macondo/pictures.json"), StandardCharsets.UTF_8)) {
			JsonParser.parseReader(r).getAsJsonObject().entrySet().forEach(e -> PICTURES.put(e.getKey(), e.getValue().getAsString()));
		} catch (IOException e) { throw new IllegalStateException(e); }
		ClientTickEvents.END_CLIENT_TICK.register(Reading::look); HudElementRegistry.attachElementAfter(VanillaHudElements.HELD_ITEM_TOOLTIP, Macondo.id("reading"), Reading::draw);
	}

	private static String words(Thing t) {
		if (!t.words().isEmpty()) return Tongue.of(plain(t.words()));
		for (Piece p : t.pieces()) { String s = PICTURES.get(p.model()); if (s != null) return Tongue.of(s); }
		return "";
	}

	/** Letters set apart on a wide board are one word here. */
	private static String plain(String s) { return s.matches("\\S( +\\S)+") ? s.replace(" ", "") : s; }

	private static void look(Minecraft mc) {
		String now = mc.player == null || mc.level == null || mc.screen != null ? "" : met(mc);
		if (now.equals(seen)) since++; else { seen = now; since = 0; }
		if (!seen.isEmpty() && since >= 3) shown = seen;                                        // not at every sign one's look only brushes
		before = sight; sight = Mth.clamp(sight + (!seen.isEmpty() && seen.equals(shown) && !Speech.heard(mc.level.getGameTime()) ? 1 : -1), 0, 5); if (sight == 0) shown = "";
	}

	/** The nearest letters the look meets before a wall; big ones from further away than small ones. */
	private static String met(Minecraft mc) {
		Vec3 a = mc.player.getEyePosition(), b = a.add(mc.player.getViewVector(1).scale(16)); b = mc.level.clip(new ClipContext(a, b, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, mc.player)).getLocation(); double way = a.distanceTo(b) + .3, best = 1e9; b = a.add(b.subtract(a).normalize().scale(way));
		String found = ""; AABB near = new AABB(a, b).inflate(1.6);
		for (BlockPos p : BlockPos.betweenClosed(near)) if (mc.level.getBlockEntity(p) instanceof ThingBlockEntity e) for (Thing t : e.things()) {
			String s = words(t); if (s.isEmpty()) continue; AABB q = t.bounds().move(p); double size = Math.max(q.getXsize(), Math.max(q.getYsize(), q.getZsize())); Optional<Vec3> h = q.inflate(.06).clip(a, b); if (h.isEmpty()) continue;
			double d = a.distanceTo(h.get()); if (d < Math.min(16, 2.5 + size * 6) && d < best) { best = d; found = s; }
		}
		return found;
	}

	private static void draw(GuiGraphics g, DeltaTracker d) {
		if (shown.isEmpty() || Minecraft.getInstance().screen != null) return; float s = Mth.lerp(d.getGameTimeDeltaPartialTick(false), before, sight) / 5; int a = (int) (255 * s); if (a < 8) return;
		Font f = Minecraft.getInstance().font; List<FormattedText> l = new ArrayList<>(); for (String q : shown.split("\n")) l.addAll(f.getSplitter().splitLines(q, WIDE, Style.EMPTY)); int w = 0; for (FormattedText q : l) w = Math.max(w, f.width(q));
		int h = 7 + l.size() * 10, x = (g.guiWidth() - w) / 2 - 7, y = g.guiHeight() - 80 - h, r = x + w + 14, b = y + h, back = a * 170 / 255 << 24 | 0x20150E, rim = a * 90 / 255 << 24 | 0xB48C50;
		g.fill(x + 1, y, r - 1, b, back); g.fill(x, y + 1, x + 1, b - 1, back); g.fill(r - 1, y + 1, r, b - 1, back); g.hLine(x + 2, r - 3, y + 1, rim); g.hLine(x + 2, r - 3, b - 2, rim);
		for (int i = 0; i < l.size(); i++) { String q = l.get(i).getString(); g.drawString(f, q, (g.guiWidth() - f.width(q)) / 2, y + 5 + i * 10, a << 24 | 0xF3E7CF, false); }
	}

	private Reading() {}
}
