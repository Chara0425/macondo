package macondo.client.people;

import com.google.gson.JsonElement;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import macondo.Macondo;
import macondo.client.Tongue;
import macondo.people.Cast;
import macondo.people.Look;
import macondo.people.Person;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;

/** What people say when spoken to (voices.json): one line above the hotbar, with the speaker's picture beside it. */
public final class Speech {
	private static final Map<String, List<String>> LINES = new HashMap<>();
	private static final Map<UUID, Integer> SAID = new HashMap<>();
	private static final int WIDE = 236;

	private static Person last; private static Cast.Entry who; private static String name = "", text = "", origin = ""; private static long since = -1000; private static int length; private static boolean slow;

	static void init() {
		try (InputStreamReader r = new InputStreamReader(Speech.class.getResourceAsStream("/data/macondo/voices.json"), StandardCharsets.UTF_8)) {
			for (Map.Entry<String, JsonElement> e : JsonParser.parseReader(r).getAsJsonObject().entrySet()) { List<String> l = new ArrayList<>(); for (JsonElement s : e.getValue().getAsJsonArray()) l.add(s.getAsString()); LINES.put(e.getKey(), l); }
		} catch (IOException e) { throw new IllegalStateException(e); }
		HudElementRegistry.attachElementAfter(VanillaHudElements.HELD_ITEM_TOOLTIP, Macondo.id("speech"), Speech::draw);
	}

	/** Another world: nobody has said anything there yet. */
	static void forget() { last = null; who = null; SAID.clear(); }

	/** Everybody goes through all he has to say, his own lines first, the common ones in an order of his own. */
	static void answer(Person p, Player q) {
		Look k = p.look(); Cast.Entry e = Cast.ALL.get(k.who()); Body b = Crowd.of(p); long now = p.level().getGameTime(); if (e == null || b == null || p == last && now >= since && now < since + 8) return;
		List<String> l = new ArrayList<>(); int own = 0; for (String s : (k.says().isEmpty() ? k.who() : k.says()).split(",")) { if (s.equals(k.who()) || s.startsWith(k.who() + "!")) own = l.size(); l.addAll(LINES.getOrDefault(s, List.of())); }
		int i = (SAID.merge(p.getUUID(), 1, Integer::sum) - 1) % l.size(); String s = l.get(i < own ? i : own + (i - own + Math.floorMod(p.getUUID().hashCode(), l.size() - own)) % (l.size() - own)); text = Tongue.of(s); origin = Tongue.original(s); last = p; who = e; name = Tongue.of(k.called()); since = now; slow = Tongue.now() == Tongue.CHINESE; length = slow ? 50 + text.length() * 4 : 60 + text.length() * 3 / 2; length += origin.length();                  // other languages have more letters, not more to read
		b.answer(q, now, length); p.level().playLocalSound(p.getX(), p.getY() + p.eyes(), p.getZ(), SoundEvents.BOOK_PAGE_TURN, SoundSource.NEUTRAL, .22F, .95F + p.getRandom().nextFloat() * .2F, false);
	}

	private static void draw(GuiGraphics g, DeltaTracker d) {
		Minecraft mc = Minecraft.getInstance(); if (who == null || mc.level == null || mc.screen != null) return; float t = mc.level.getGameTime() - since + d.getGameTimeDeltaPartialTick(false); if (t < 0 || t > length) return;
		int a = (int) (255 * Mth.clamp(Math.min(t / 4, (length - t) / 10), 0, 1)); if (a < 8) return; Font f = mc.font; List<FormattedText> l = new ArrayList<>(f.getSplitter().splitLines(text, WIDE, Style.EMPTY)); int ours = l.size(); if (!origin.isEmpty()) l.addAll(f.getSplitter().splitLines(origin, WIDE, Style.EMPTY)); boolean photo = who.photo() >= 0; int w = f.width(name); for (FormattedText s : l) w = Math.max(w, f.width(s));
		int left = photo ? 29 : 6, h = Math.max(photo ? 34 : 0, 15 + l.size() * 10), x = (g.guiWidth() - w - left - 7) / 2, y = g.guiHeight() - 80 - h, r = x + w + left + 7, b = y + h, back = a * 185 / 255 << 24 | 0x20150E, rim = a * 130 / 255 << 24 | 0xB48C50;
		g.fill(x + 1, y, r - 1, b, back); g.fill(x, y + 1, x + 1, b - 1, back); g.fill(r - 1, y + 1, r, b - 1, back); g.hLine(x + 2, r - 3, y + 1, rim); g.hLine(x + 2, r - 3, b - 2, rim);
		if (photo) { int p = who.photo(); g.blit(RenderPipelines.GUI_TEXTURED, AlbumScreen.PHOTOS, x + 4, y + (h - 28) / 2, p % Cast.columns * 64, (p / Cast.columns + Cast.rows) * 80, 22, 28, 64, 80, Cast.columns * 64, Cast.rows * 160, a << 24 | 0xFFFFFF); }
		g.drawString(f, name, x + left, y + 4, a << 24 | 0xE2B86C, false); int left2 = (int) (t * (slow ? 1.7F : 3.6F));
		for (int i = 0; i < l.size() && left2 > 0; i++) { String s = l.get(i).getString(); g.drawString(f, s.substring(0, Math.min(left2, s.length())), x + left, y + 15 + i * 10, a << 24 | (i < ours ? 0xF3E7CF : 0xA8946C), false); left2 -= s.length(); }
	}

	/** Is somebody's answer on the screen? */
	public static boolean heard(long now) { return who != null && now >= since && now <= since + length; }

	private Speech() {}
}
