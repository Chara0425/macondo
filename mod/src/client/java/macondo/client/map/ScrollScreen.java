package macondo.client.map;

import com.mojang.blaze3d.platform.InputConstants;
import java.util.ArrayList;
import java.util.List;
import macondo.Macondo;
import macondo.client.Tongue;
import macondo.map.MapFile;
import macondo.map.MapInit;
import macondo.map.Net;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.util.Util;
import net.minecraft.world.entity.player.Player;

/** The parchment unrolled: all places in two columns from the east to the west, and the switches for the sun and for flying. Without a town it is only a parchment. */
class ScrollScreen extends Screen {
	private static final Identifier SHEET = Macondo.id("textures/gui/scroll.png");
	private static final int INK = 0xFF38230F, FAINT = 0xFF86673A, RED = 0xFF96301E, ROD = 24;
	private static final String[][] JOKES = {{"这张羊皮卷离了马孔多，", "就只是一张羊皮。", "", "羊表示同意。"}, {"你翻来覆去看了三遍。上面写的是：", "“请先去马孔多。”", "", "底下还有一行小字：别走错门。"},
		{"上面写着你的名字，墨水还没干。", "你碰了一下。", "", "现在写着一个指印。"}, {"此卷须按顺序阅读。", "第一页：你打开了羊皮卷。", "第二页：空的。等你呢。"}};

	/** A line one can point at: a place, or (stop = -1) the name of a region. */
	private record Row(int stop, String title, String line, int column, int y, int h) {}
	private record Switch(int ask, int x, int w) {}

	private final MapFile town; private final String[] joke; private final long born = Util.getMillis(); private final List<Row> rows = new ArrayList<>(); private final List<Switch> switches = new ArrayList<>();
	private int x0, y0, w, h, listTop, listBottom, columnW, titleW, tall, here = -1, picked = -1; private boolean oneLine; private double scroll, shown;

	ScrollScreen(MapFile town) { super(Component.literal("羊皮卷")); this.town = town; joke = JOKES[(int) (born / 7 % JOKES.length)]; }

	@Override public boolean isPauseScreen() { return false; }

	@Override public void added() { super.added(); minecraft.getSoundManager().play(SimpleSoundInstance.forUI(MapInit.SOUNDS.get("event.page"), 1, .7F)); }

	// ---------------------------------------------------------------- where everything stands
	@Override protected void init() {
		rows.clear(); switches.clear(); w = Math.min(width - 12, town == null ? 300 : 740); h = Math.min(height - 8, town == null ? 176 : 474); x0 = (width - w) / 2; y0 = (height - h) / 2; if (town == null) return;
		listTop = y0 + ROD + 34; listBottom = y0 + h - ROD - 26; columnW = (w - 2 * 34 - 20) / 2; titleW = 0; int lineW = 0;
		for (MapFile.Stop s : town.stops()) { titleW = Math.max(titleW, font.width(Tongue.of(s.title()))); lineW = Math.max(lineW, font.width(Tongue.of(s.line()))); }
		oneLine = 8 + titleW + 10 + lineW <= columnW; int i = 0, column = 0, y = 0, row = oneLine ? 12 : 23, head = oneLine ? 16 : 20, split = 0, best = 1 << 20, room = listBottom - listTop; tall = 0; List<MapFile.Region> all = town.regions();
		for (int k = 1; k < all.size(); k++) { int a = 0, b = 0; for (int q = 0; q < all.size(); q++) { int s = head + row * all.get(q).stops().size(); if (q < k) a += s; else b += s; } if (Math.max(a, b) < best) { best = Math.max(a, b); split = k; } }
		if (oneLine && best < room) { head += Math.min(5, (room - best) / 12); row += Mth.clamp((room - best - 20) / 22, 0, 3); }
		for (int k = 0; k < all.size(); k++) {
			if (k == split) { column = 1; y = 0; }
			rows.add(new Row(-1, Tongue.of(all.get(k).title()), "", column, y, head)); y += head;
			for (MapFile.Stop s : all.get(k).stops()) { rows.add(new Row(i++, Tongue.of(s.title()), Tongue.of(s.line()), column, y, row)); y += row; }
			tall = Math.max(tall, y);
		}
		scroll = Mth.clamp(scroll, 0, most()); shown = scroll;
		int each = Math.min(190, (w - 100) / 2); switches.add(new Switch(Net.Ask.SUN, x0 + w / 2 - each - 8, each)); switches.add(new Switch(Net.Ask.FLY, x0 + w / 2 + 8, each));
		Player p = minecraft.player; double most = 30 * 30; for (int k = 0; k < i; k++) { double[] a = town.stops().get(k).pos(); double d = p.distanceToSqr(a[0], a[1], a[2]); if (d < most) { most = d; here = k; } }
	}

	private int most() { return Math.max(0, tall - (listBottom - listTop)); }
	private int columnX(int c) { return x0 + 34 + c * (columnW + 20); }

	private Row at(double mx, double my) {
		if (my < listTop || my >= listBottom) return null;
		for (Row r : rows) { int x = columnX(r.column), y = listTop + r.y - (int) shown; if (r.stop >= 0 && mx >= x - 2 && mx < x + columnW && my >= y && my < y + r.h) return r; }
		return null;
	}

	private Switch switchAt(double mx, double my) { int y = y0 + h - ROD - 19; for (Switch s : switches) if (mx >= s.x && mx < s.x + s.w && my >= y && my < y + 15) return s; return null; }

	// ---------------------------------------------------------------- drawing
	@Override public void renderBackground(GuiGraphics g, int mx, int my, float t) { g.fillGradient(0, 0, width, height, 0x80140C04, 0xA8140C04); }

	@Override public void render(GuiGraphics g, int mx, int my, float t) {
		super.render(g, mx, my, t); shown += (scroll - shown) * Math.min(1, .45F * minecraft.getDeltaTracker().getRealtimeDeltaTicks()); if (Math.abs(scroll - shown) < .4) shown = scroll;
		float o = Mth.clamp((Util.getMillis() - born) / 280F, 0, 1); o = 1 - (1 - o) * (1 - o) * (1 - o); int half = (int) Mth.lerp(o, ROD, h / 2F), cy = y0 + h / 2, top = cy - half, bottom = cy + half;
		g.fill(x0 + 22, top + 14, x0 + w - 16, bottom - 6, 0x50000000); g.enableScissor(x0, top + 10, x0 + w, bottom - 10); sheet(g, x0 + 16, y0 + 10, w - 32, h - 20);
		if (town == null) letter(g); else page(g, mx, my);
		g.fillGradient(x0 + 20, top + ROD - 3, x0 + w - 20, top + ROD + 9, 0x60281606, 0x00281606); g.fillGradient(x0 + 20, bottom - ROD - 9, x0 + w - 20, bottom - ROD + 3, 0x00281606, 0x50281606); g.disableScissor();
		rod(g, top); rod(g, bottom - ROD);
	}

	private void part(GuiGraphics g, int x, int y, int u, int v, int w, int h) { g.blit(RenderPipelines.GUI_TEXTURED, SHEET, x, y, u, v, w, h, 256, 256); }

	private void sheet(GuiGraphics g, int x, int y, int w, int h) {
		for (int b = 0; b < h; b += 128) {
			int k = Math.min(128, h - b); part(g, x, y + b, 128, 0, 12, k); part(g, x + w - 12, y + b, 144, 0, 12, k);
			for (int a = 12; a < w - 12; a += 128) part(g, x + a, y + b, 0, 0, Math.min(128, w - 12 - a), k);
		}
	}

	private void rod(GuiGraphics g, int y) { for (int a = 16; a < w - 16; a += 64) part(g, x0 + a, y + 3, 16, 139, Math.min(64, w - 16 - a), 18); part(g, x0, y, 0, 136, 16, 24); part(g, x0 + w - 16, y, 80, 136, 16, 24); }

	private void middle(GuiGraphics g, String s, int x, int y, int c) { s = Tongue.of(s); g.drawString(font, s, x - font.width(s) / 2, y, c, false); }

	private void letter(GuiGraphics g) {
		int y = y0 + (h - joke.length * 14) / 2 + 2; for (String s : joke) { middle(g, s, x0 + w / 2, y, INK); y += 14; }
		part(g, x0 + w - 74, y0 + h - 62, 160, 0, 32, 32);
	}

	private void page(GuiGraphics g, int mx, int my) {
		int c = x0 + w / 2, y = y0 + ROD + 6; g.pose().pushMatrix(); g.pose().translate(c, y); g.pose().scale(2, 2); middle(g, "羊皮卷", 0, 0, INK); g.pose().popMatrix(); middle(g, "一百年都在这一刻。想先看哪一页？", c, y + 18, FAINT);
		part(g, x0 + 30, y0 + ROD - 1, 160, 0, 32, 32); int n = town.fish(); for (int i = 0; i < n; i++) part(g, x0 + w - 36 - 15 * (n - i), y + 4, 200, i < MapClient.state.fish() ? 0 : 8, 12, 7);
		Row over = at(mx, my); if (over != null) picked = over.stop;
		g.enableScissor(x0 + 16, listTop, x0 + w - 16, listBottom);
		for (Row r : rows) {
			int x = columnX(r.column), ry = listTop + r.y - (int) shown; if (ry + r.h < listTop || ry > listBottom) continue;
			if (r.stop < 0) { g.drawString(font, r.title, x, ry + r.h - 12, RED, false); int e = x + font.width(r.title) + 5; g.fill(e, ry + r.h - 8, x + columnW, ry + r.h - 7, 0x5096301E); continue; }
			boolean on = r.stop == picked; if (on) g.fill(x - 2, ry, x + columnW, ry + r.h, 0x2C7A4A16);
			if (r.stop == here) g.fill(x, ry + 4, x + 3, ry + 7, RED);
			int ty = ry + (oneLine ? (r.h - 8) / 2 : 2); g.drawString(font, r.title, x + 8, ty, on ? RED : INK, false); g.drawString(font, oneLine ? r.line : fit(r.line, columnW - 12), oneLine ? x + 8 + titleW + 10 : x + 8, oneLine ? ty : ty + 10, on ? 0xFF6B4A20 : FAINT, false);
		}
		g.disableScissor(); int m = most(); if (m > 0) { int s = listBottom - listTop, k = Math.max(16, s * s / tall), a = listTop + (int) ((s - k) * shown / m); g.fill(x0 + w - 25, listTop, x0 + w - 24, listBottom, 0x5086673A); g.fill(x0 + w - 26, a, x0 + w - 23, a + k, 0xC086673A); }
		Switch q = switchAt(mx, my); int sy = y0 + h - ROD - 19;
		for (Switch s : switches) {
			boolean sun = s.ask == Net.Ask.SUN; String l = sun ? MapClient.state.still() ? "太阳：停在这一刻" : "太阳：跟着我走" : MapClient.state.flies() ? "我：会飞" : "我：走路"; g.renderOutline(s.x, sy, s.w, 15, s == q ? RED : FAINT); if (s == q) g.fill(s.x + 1, sy + 1, s.x + s.w - 1, sy + 14, 0x2C7A4A16); middle(g, l, s.x + s.w / 2, sy + 4, s == q ? RED : INK);
		}
		if (over != null && !oneLine && font.width(over.line) > columnW - 12) g.setTooltipForNextFrame(font, Component.literal(over.line), mx, my);
	}

	private String fit(String s, int w) { return font.width(s) <= w ? s : font.plainSubstrByWidth(s, w - font.width("…")) + "…"; }

	// ---------------------------------------------------------------- hands
	private void ask(int what) { ClientPlayNetworking.send(new Net.Ask(what)); }
	private void go(int stop) { ask(stop); onClose(); }

	@Override public boolean mouseClicked(MouseButtonEvent e, boolean twice) {
		if (e.button() != 0) return super.mouseClicked(e, twice);
		if (e.x() < x0 || e.x() >= x0 + w || e.y() < y0 || e.y() >= y0 + h) { onClose(); return true; }
		Row r = at(e.x(), e.y()); if (r != null) { go(r.stop); return true; }
		Switch s = switchAt(e.x(), e.y()); if (s != null) { minecraft.getSoundManager().play(SimpleSoundInstance.forUI(MapInit.SOUNDS.get("event.page"), 1.4F, .5F)); ask(s.ask); return true; }
		return super.mouseClicked(e, twice);
	}

	@Override public boolean mouseScrolled(double mx, double my, double dx, double dy) { if (town == null) return false; scroll = Mth.clamp(scroll - dy * 40, 0, most()); return true; }

	@Override public boolean keyPressed(KeyEvent e) {
		if (minecraft.options.keyInventory.matches(e)) { onClose(); return true; }
		if (town == null) return super.keyPressed(e);
		int k = e.key(), n = town.stops().size();
		if (k == InputConstants.KEY_DOWN || k == InputConstants.KEY_UP) { picked = Mth.clamp(picked + (k == InputConstants.KEY_DOWN ? 1 : -1), 0, n - 1); for (Row r : rows) if (r.stop == picked) scroll = Mth.clamp(Mth.clamp(scroll, r.y + r.h - (listBottom - listTop), r.y), 0, most()); return true; }
		if (k == InputConstants.KEY_PAGEDOWN || k == InputConstants.KEY_PAGEUP) return mouseScrolled(0, 0, 0, k == InputConstants.KEY_PAGEDOWN ? -5 : 5);
		if (k == InputConstants.KEY_RETURN && picked >= 0) { go(picked); return true; }
		return super.keyPressed(e);
	}
}
