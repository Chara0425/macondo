package macondo.client.map;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.zip.GZIPInputStream;
import macondo.Macondo;
import macondo.map.MapFile;
import macondo.map.MapInit;
import macondo.map.Net;
import macondo.map.Parchment;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.minecraft.client.Minecraft;

/** The player's side of the town's rules. */
public final class MapClient {
	static Net.State state = new Net.State(false, false, 0, 0);
	private static Surroundings around;

	public static void init() {
		EntityRendererRegistry.register(MapInit.BUTTERFLIES, ButterfliesRenderer::new); EntityRendererRegistry.register(MapInit.SHOAL, ShoalRenderer::new); EntityRendererRegistry.register(MapInit.ASCENT, AscentRenderer::new);
		EntityRendererRegistry.register(MapInit.GOLDFISH, GoldfishRenderer::new); EntityRendererRegistry.register(MapInit.GALE, GaleRenderer::new); Flying.init();
		ClientPlayNetworking.registerGlobalReceiver(Net.Town.TYPE, (m, c) -> { MapInit.seen = read(m.file()); around = null; });
		ClientPlayNetworking.registerGlobalReceiver(Net.State.TYPE, (m, c) -> { state = m; EndScene.get().set(m.end()); });
		ClientPlayConnectionEvents.DISCONNECT.register((h, mc) -> mc.execute(() -> { MapInit.seen = null; around = null; state = new Net.State(false, false, 0, 0); EndScene.get().set(0); }));
		Parchment.open = () -> { Minecraft mc = Minecraft.getInstance(); if (state.end() == 0) mc.setScreen(new ScrollScreen(MapInit.seen)); };
		ClientTickEvents.END_CLIENT_TICK.register(MapClient::tick);
		HudElementRegistry.attachElementBefore(VanillaHudElements.TITLE_AND_SUBTITLE, Macondo.id("veil"), (g, d) -> EndScene.get().veil(g, d));
	}

	private static MapFile read(byte[] b) {
		try (GZIPInputStream z = new GZIPInputStream(new ByteArrayInputStream(b))) { return MapFile.read(new String(z.readAllBytes(), StandardCharsets.UTF_8)); } catch (IOException e) { throw new IllegalStateException(e); }
	}

	private static void tick(Minecraft mc) {
		if (MapInit.seen == null || mc.level == null || mc.player == null || mc.isPaused()) return;
		if (around == null) around = new Surroundings(MapInit.seen, mc.level);
		around.tick(mc.level, mc.player, state.end() > 0); EndScene.get().tick(mc.level, mc.player);
	}

	private MapClient() {}
}
