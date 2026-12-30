package macondo.launcher;

import com.mojang.logging.LogUtils;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.stream.Stream;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.toasts.SystemToast;
import net.minecraft.client.gui.screens.GenericMessageScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Util;

/** The way to Macondo. The town lies in this mod; whoever has no copy among his saves gets one first, so a broken town is mended by throwing its folder away. */
public final class Road {
	private static final String SAVE = "Macondo";

	public static void go(Screen from) {
		Minecraft mc = Minecraft.getInstance(); if (mc.getLevelSource().levelExists(SAVE)) { open(from); return; }
		mc.setScreen(new GenericMessageScreen(Component.literal("正在盖镇子……")));
		CompletableFuture.runAsync(() -> build(mc.getLevelSource().getBaseDir()), Util.ioPool()).whenCompleteAsync((v, e) -> {
			if (e == null) open(from); else { LogUtils.getLogger().error("The town could not be built", e); SystemToast.onWorldAccessFailure(mc, SAVE); mc.setScreen(from); }
		}, mc);
	}

	private static void open(Screen from) { Minecraft mc = Minecraft.getInstance(); mc.createWorldOpenFlows().openWorld(SAVE, () -> mc.setScreen(from)); }

	private static void build(Path saves) {
		Path town = FabricLoader.getInstance().getModContainer("macondo_launcher").orElseThrow().findPath("map").orElseThrow(), site = saves.resolve("macondo.part");
		try (Stream<Path> s = Files.walk(town)) {
			clear(site); List<Path> all = s.toList();
			for (Path p : all) { Path to = site.resolve(town.relativize(p).toString()); if (Files.isDirectory(p)) Files.createDirectories(to); else Files.copy(p, to); }
			Files.move(site, saves.resolve(SAVE));
		} catch (IOException e) { throw new UncheckedIOException(e); }
	}

	/** What an interrupted visit left behind. */
	private static void clear(Path site) throws IOException { if (Files.exists(site)) try (Stream<Path> s = Files.walk(site)) { for (Path p : s.toList().reversed()) Files.delete(p); } }

	private Road() {}
}
