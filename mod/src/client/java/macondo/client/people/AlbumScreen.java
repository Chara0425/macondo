package macondo.client.people;

import com.mojang.blaze3d.platform.cursor.CursorTypes;
import java.util.ArrayList;
import java.util.List;
import macondo.Macondo;
import macondo.client.Tongue;
import macondo.people.Cast;
import macondo.people.Look;
import macondo.people.PeopleInit;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.util.Util;
import net.minecraft.world.InteractionHand;

/** The daguerreotype album: thick pages with six portraits each, a letter at the side for every chapter. A click takes a picture out. */
final class AlbumScreen extends Screen {
	private static final Identifier BOOK = Macondo.id("textures/gui/album.png"); static final Identifier PHOTOS = Macondo.id("textures/gui/album_photos.png");
	private static final int W = 360, H = 230, INK = 0xFF4A321E, PALE = 0xFF8A6A44; private static final float TURN = 380;
	/** A page: its chapter (null: the title page) and the first of its pictures. */
	private record Page(Cast.Chapter chapter, int from) {}
	private static final List<Page> PAGES = new ArrayList<>();
	static { PAGES.add(new Page(null, 0)); for (Cast.Chapter c : Cast.ALBUM) for (int i = 0; i < c.people().size(); i += 6) PAGES.add(new Page(c, i)); }
	/** The spread the album was last open at. */
	private static int spread;

	private final InteractionHand hand; private int x0, y0, before; private long turned = -10000;

	AlbumScreen(InteractionHand h) { super(Component.translatableWithFallback("item.macondo.album", "银版相册")); hand = h; before = spread; }

	@Override protected void init() { x0 = (width - W) / 2 - 6; y0 = (height - H) / 2; }
	@Override public boolean isPauseScreen() { return false; }
	@Override public boolean isInGameUi() { return true; }

	private String out() { Look l = minecraft.player.getItemInHand(hand).get(PeopleInit.PICTURE); return l == null ? "" : l.who(); }

	private void turn(int to) { to = Mth.clamp(to, 0, (PAGES.size() - 1) / 2); if (to == spread) return; before = spread; spread = to; turned = Util.getMillis(); minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1)); }

	private static int spreadOf(Cast.Chapter c) { for (int i = 0; i < PAGES.size(); i++) if (PAGES.get(i).chapter == c) return i / 2; return 0; }

	// ---------------------------------------------------------------- where things are
	private static int column(int i, boolean right) { return (right ? W / 2 + 14 : 20) + i % 2 * 74; }
	private static int row(int i) { return 25 + i / 2 * 61; }

	/** The picture under the pointer. */
	private Cast.Entry at(double mx, double my) {
		for (int k = 0; k < 2; k++) {
			int n = spread * 2 + k; if (n >= PAGES.size() || PAGES.get(n).chapter == null) continue; Page p = PAGES.get(n);
			for (int i = 0; i < 6 && p.from + i < p.chapter.people().size(); i++) { int x = x0 + column(i, k == 1) + 20, y = y0 + row(i); if (mx >= x && mx < x + 32 && my >= y && my < y + 40) return p.chapter.people().get(p.from + i); }
		}
		return null;
	}

	private Cast.Chapter tab(double mx, double my) { int i = (int) Math.floor((my - y0 - 16) / 14); return mx >= x0 + W - 3 && mx < x0 + W + 16 && i >= 0 && i < Cast.ALBUM.size() ? Cast.ALBUM.get(i) : null; }

	/** -1 or 1 on the lower outer corners, where one takes hold of a page. */
	private int corner(double mx, double my) { if (my < y0 + H - 26 || my > y0 + H - 6) return 0; return mx > x0 + 6 && mx < x0 + 30 && spread > 0 ? -1 : mx > x0 + W - 30 && mx < x0 + W - 6 && spread < (PAGES.size() - 1) / 2 ? 1 : 0; }

	// ---------------------------------------------------------------- hands
	@Override public boolean mouseClicked(MouseButtonEvent e, boolean twice) {
		Cast.Entry p = at(e.x(), e.y()); Cast.Chapter t = tab(e.x(), e.y()); int c = corner(e.x(), e.y());
		if (p != null) {
			boolean back = p.who().equals(out()); ClientPlayNetworking.send(new PeopleInit.Pick(back ? "" : p.who(), hand == InteractionHand.MAIN_HAND)); minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PUT, 1.2F));
			if (!back) { minecraft.gui.setOverlayMessage(Component.literal(String.format(Tongue.of("取下了%s的相片，对着地面用一下"), Tongue.of(p.name()))), false); onClose(); }
			return true;
		}
		if (t != null) turn(spreadOf(t)); else if (c != 0) turn(spread + c); else return super.mouseClicked(e, twice);
		return true;
	}

	@Override public boolean mouseScrolled(double x, double y, double dx, double dy) { turn(spread - (int) Math.signum(dy)); return true; }

	@Override public boolean keyPressed(KeyEvent e) {
		if (e.isRight() || e.key() == 267) turn(spread + 1); else if (e.isLeft() || e.key() == 266) turn(spread - 1); else if (minecraft.options.keyInventory.matches(e)) onClose(); else return super.keyPressed(e);
		return true;
	}

	// ---------------------------------------------------------------- drawing
	@Override public void render(GuiGraphics g, int mx, int my, float f) {
		super.render(g, mx, my, f); Cast.Chapter over = tab(mx, my); int n = spread * 2, i = 0; Cast.Chapter now = PAGES.get(Math.min(n + 1, PAGES.size() - 1)).chapter;
		for (Cast.Chapter c : Cast.ALBUM) { boolean on = c == now || c == PAGES.get(n).chapter; int x = x0 + W - 3, y = y0 + 16 + i++ * 14, w = on ? 18 : over == c ? 16 : 13; g.fill(x, y, x + w, y + 13, 0xFF6B4A2A); g.fill(x, y + 1, x + w - 1, y + 12, on ? 0xFFEBD6A6 : 0xFFCDB280); g.drawString(font, Tongue.of("tab:" + c.tab()).replace("tab:", ""), x + w - 11, y + 2, on ? INK : 0xFF6E5030, false); }
		g.blit(RenderPipelines.GUI_TEXTURED, BOOK, x0, y0, 0, 0, W, H, W * 2, H * 2, W * 2, H * 2); float p = Mth.clamp((Util.getMillis() - turned) / TURN, 0, 1); Cast.Entry at = p < 1 ? null : at(mx, my);
		if (p == 1) { page(g, n, at); page(g, n + 1, at); }
		else {                                                                                                    // one leaf swings over the spine
			boolean on = spread > before; int a = before * 2, u = on ? a : n, v = on ? n + 1 : a + 1; page(g, u, null); page(g, v, null); float s = Mth.cos(Mth.smoothstep(p) * Mth.PI); if (!on) s = -s; boolean right = s > 0; int leaf = on ? right ? a + 1 : n : right ? n + 1 : a, spine = x0 + W / 2;
			g.pose().pushMatrix(); g.pose().translate(spine, 0); g.pose().scale(Math.max(.02F, Math.abs(s)), 1); g.pose().translate(-spine, 0); int x = right ? W / 2 : 6; g.blit(RenderPipelines.GUI_TEXTURED, BOOK, x0 + x, y0 + 6, x * 2, 12, W / 2 - 6, H - 13, W - 12, H * 2 - 26, W * 2, H * 2); page(g, leaf, null); int dark = (int) (70 * (1 - Math.abs(s))) << 24; g.fill(x0 + x, y0 + 6, x0 + x + W / 2 - 6, y0 + H - 7, dark); g.pose().popMatrix();
		}
		int c = corner(mx, my); if (spread > 0) arrow(g, x0 + 12, false, c < 0); if (spread < (PAGES.size() - 1) / 2) arrow(g, x0 + W - 26, true, c > 0);
		if (at != null || c != 0 || over != null) g.requestCursor(CursorTypes.POINTING_HAND);
		if (over != null) g.setTooltipForNextFrame(font, Component.literal(over.title()), mx, my);
	}

	private void arrow(GuiGraphics g, int x, boolean on, boolean lit) { int y = y0 + H - 17, c = lit ? 0xFF8A2C1C : PALE; for (int i = 0; i < 5; i++) { int u = on ? x + 13 - i : x + i; g.fill(u, y - i, u + 1, y + i + 1, c); } g.fill(on ? x + 1 : x + 5, y - 1, on ? x + 9 : x + 13, y + 2, c); }

	private void middle(GuiGraphics g, FormattedCharSequence s, int x, int y, int c) { g.drawString(font, s, x - font.width(s) / 2, y, c, false); }
	private void middle(GuiGraphics g, String s, int x, int y, int c) { s = Tongue.of(s); g.drawString(font, s, x - font.width(s) / 2, y, c, false); }

	private void page(GuiGraphics g, int n, Cast.Entry at) {
		if (n >= PAGES.size()) return; Page p = PAGES.get(n); boolean right = n % 2 == 1; int mid = x0 + (right ? W / 2 + 14 : 20) + 73; Cast.Chapter c = p.chapter;
		if (c == null) {
			g.pose().pushMatrix(); g.pose().translate(mid, y0 + 44); g.pose().scale(2, 2); middle(g, "银版相册", 0, 0, INK); g.pose().popMatrix(); middle(g, "马孔多 · 百年合影", mid, y0 + 68, PALE); g.fill(mid - 30, y0 + 82, mid + 30, y0 + 83, 0x808A6A44); int y = y0 + 98;
			for (String s : new String[] {"点一张相片把它取下，", "再对着地面用一下相册，", "那个人就从相片里走出来。", "潜行着用，他就坐下。", "潜行着对人用，", "他又回到相册里。"}) { middle(g, s, mid, y, INK); y += 11; }
			middle(g, "请勿用磁铁靠近本册", mid, y0 + H - 32, PALE); return;
		}
		if (p.from == 0) middle(g, c.title(), mid, y0 + 12, INK); String out = out();
		for (int i = 0; i < 6 && p.from + i < c.people().size(); i++) {
			Cast.Entry e = c.people().get(p.from + i); int x = x0 + column(i, right) + 20, y = y0 + row(i), k = e.photo(); boolean lit = e == at, gone = e.who().equals(out); g.fill(x + 1, y + 2, x + 34, y + 42, 0x38301C0C);
			int grow = lit ? 1 : 0; g.blit(RenderPipelines.GUI_TEXTURED, PHOTOS, x - grow, y - grow, k % Cast.columns * 64, (k / Cast.columns + (lit ? Cast.rows : 0)) * 80, 32 + 2 * grow, 40 + 2 * grow, 64, 80, Cast.columns * 64, Cast.rows * 160); if (gone) { g.fill(x, y, x + 32, y + 40, 0xD0D8C08C); middle(g, "取下了", x + 16, y + 16, PALE); }
			List<FormattedCharSequence> l = font.split(FormattedText.of(Tongue.of(e.caption())), 66); for (int j = 0; j < Math.min(2, l.size()); j++) middle(g, l.get(j), x + 16, y + 41 + j * 9, lit ? 0xFF8A2C1C : INK);
		}
		if (p.from + 6 >= c.people().size()) { List<FormattedCharSequence> l = font.split(FormattedText.of(Tongue.of(c.note())), 146); middle(g, l.getFirst(), mid, y0 + H - 21, 0xFF7A5A38); }
	}
}
