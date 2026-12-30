package macondo.film;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import it.unimi.dsi.fastutil.floats.FloatArrayList;
import it.unimi.dsi.fastutil.longs.Long2DoubleOpenHashMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongIterator;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.DataLayer;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.PalettedContainer;

/** Takes the town away in this game only and lets it rise again, block after block. File: count, names; then for every block, in the order of its return: x y z (short), index of the block that stands there before (short), the moment it returns (float, 0 to 1). */
final class Growth {
	final int n; final short[] x, y, z; private final BlockState[] before; private final int[] was; private final float[] when; private final BlockState[] state; private final BlockEntity[] entity; private int done; private final ClientLevel level;
	/** People who stand about are part of the terrain (the mod's Mesher.guests, which its Crowd writes anew now and then): each comes when most of what stands round him has come, and so do smoke and the light of the lamps. */
	private static final Field GUESTS = guests(); private Object all, shown; private double now = -1;
	/** By chunk: when nine tenths of it are there; the light it had. */
	private final Long2DoubleOpenHashMap comes = new Long2DoubleOpenHashMap(); private final Long2ObjectOpenHashMap<List<Light>> dark = new Long2ObjectOpenHashMap<>(); private record Light(LightLayer kind, SectionPos at, DataLayer was) {}
	private static final double ELSEWHERE = .8;
	private static Field guests() { try { return Class.forName("macondo.client.mesh.Mesher").getField("guests"); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); } }

	Growth(Minecraft mc, Path file) { this(mc, file, false); }

	/** standing: nothing is taken away yet, Whirl.java does it. */
	Growth(Minecraft mc, Path file, boolean standing) {
		level = mc.level;
		try {
			ByteBuffer b = ByteBuffer.wrap(Files.readAllBytes(file)).order(ByteOrder.LITTLE_ENDIAN); n = b.getInt(); byte[] t = new byte[b.getInt()]; b.get(t); String[] names = new String(t, StandardCharsets.UTF_8).split("\n"); before = new BlockState[names.length];
			for (int i = 0; i < names.length; i++) before[i] = BlockStateParser.parseForBlock(level.registryAccess().lookupOrThrow(Registries.BLOCK), names[i], false).blockState();
			x = new short[n]; y = new short[n]; z = new short[n]; when = new float[n]; state = new BlockState[n]; entity = new BlockEntity[n]; was = new int[n];
			for (int i = 0; i < n; i++) { x[i] = b.getShort(); y[i] = b.getShort(); z[i] = b.getShort(); was[i] = b.getShort(); when[i] = b.getFloat(); }
			Long2ObjectOpenHashMap<FloatArrayList> times = new Long2ObjectOpenHashMap<>(); for (int i = 0; i < n; i++) times.computeIfAbsent(ChunkPos.asLong(x[i] >> 4, z[i] >> 4), k -> new FloatArrayList()).add(when[i]);          // they are in order
			comes.defaultReturnValue(ELSEWHERE); times.long2ObjectEntrySet().forEach(e -> comes.put(e.getLongKey(), e.getValue().getFloat(e.getValue().size() * 9 / 10)));
			for (long c : comes.keySet()) {
				List<Light> l = new ArrayList<>(); for (int s = 3; s <= 8; s++) for (LightLayer k : LightLayer.values()) { SectionPos q = SectionPos.of(ChunkPos.getX(c), s, ChunkPos.getZ(c)); DataLayer d = level.getLightEngine().getLayerListener(k).getDataLayerData(q); if (d != null) l.add(new Light(k, q, d.copy())); }
				dark.put(c, l);
			}
			meadow(); if (standing) { now = 2; return; }
			LongOpenHashSet dirty = new LongOpenHashSet(); BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
			for (int i = 0; i < n; i++) {
				LevelChunk c = level.getChunk(x[i] >> 4, z[i] >> 4); p.set(x[i], y[i], z[i]); entity[i] = c.getBlockEntities().get(p); if (entity[i] != null) c.removeBlockEntity(p.immutable());
				state[i] = put(c, i, before[was[i]], dirty);
			}
			for (List<Light> l : dark.values()) for (Light q : l) { DataLayer d = new DataLayer(new byte[2048]); if (q.kind == LightLayer.SKY) daylight(d, q); level.getLightEngine().queueSectionData(q.kind, q.at, d); dirty.add(q.at.asLong()); }
			for (long c : ((Long2ObjectMap<?>) GUESTS.get(null)).keySet()) dirty.add(SectionPos.blockToSection(c)); crowd(); mc.particleEngine.clearParticles();
			level.getLightEngine().runLightUpdates(); redraw(mc, dirty);
		} catch (IOException | CommandSyntaxException | IllegalAccessException e) { throw new IllegalStateException(e); }
	}

	/** Under the tent in which it rains the grass has the colour of the rainy country: here it is a meadow like the rest. */
	@SuppressWarnings("unchecked")
	private void meadow() {
		Holder<Biome> town = level.getBiome(new BlockPos(150, 66, -30));
		for (int a = 40; a <= 48; a++) for (int b = -15; b <= -7; b++) { LevelChunk c = level.getChunk(a >> 2, b >> 2); for (int h = 12; h < 28; h++) ((PalettedContainer<Holder<Biome>>) c.getSection(c.getSectionIndex(h << 2)).getBiomes()).set(a & 3, h & 3, b & 3, town); }
		level.clearTintCaches();
	}

	/** The light of the open sky as it falls on the empty land: full down to the first solid thing, one less for every block of water; below that as it was. */
	private void daylight(DataLayer d, Light q) {
		LevelChunk c = level.getChunk(q.at.x(), q.at.z());
		for (int a = 0; a < 16; a++) for (int b = 0; b < 16; b++) {
			int light = 15; BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(q.at.minBlockX() + a, 0, q.at.minBlockZ() + b);
			for (int h = 143; h >= q.at.minBlockY(); h--) { BlockState s = c.getBlockState(p.setY(h)); if (light > 0) light = s.canOcclude() ? 0 : s.getFluidState().isEmpty() ? light : light - 1; if (h <= q.at.maxBlockY()) d.set(a, h & 15, b, light > 0 ? light : q.was.get(a, h & 15, b)); }
		}
	}

	private BlockState put(LevelChunk c, int i, BlockState s, LongOpenHashSet dirty) {
		int a = x[i] & 15, b = y[i] & 15, d = z[i] & 15; dirty.add(SectionPos.asLong(x[i] >> 4, y[i] >> 4, z[i] >> 4));
		if (a == 0 || a == 15) dirty.add(SectionPos.asLong((x[i] >> 4) + (a == 0 ? -1 : 1), y[i] >> 4, z[i] >> 4)); if (b == 0 || b == 15) dirty.add(SectionPos.asLong(x[i] >> 4, (y[i] >> 4) + (b == 0 ? -1 : 1), z[i] >> 4)); if (d == 0 || d == 15) dirty.add(SectionPos.asLong(x[i] >> 4, y[i] >> 4, (z[i] >> 4) + (d == 0 ? -1 : 1)));
		return c.getSection(c.getSectionIndex(y[i])).setBlockState(a, b, d, s, false);
	}

	BlockState before(int i) { return before[was[i]]; }
	/** Takes one block away for good. */
	void away(int i, LongOpenHashSet dirty) { LevelChunk c = level.getChunk(x[i] >> 4, z[i] >> 4); BlockPos p = new BlockPos(x[i], y[i], z[i]); if (c.getBlockEntities().containsKey(p)) c.removeBlockEntity(p); put(c, i, before[was[i]], dirty); }
	/** The light of the open land for a chunk where little is left. */
	void bare(long c, LongOpenHashSet dirty) { for (Light q : dark.getOrDefault(c, List.of())) { DataLayer d = new DataLayer(new byte[2048]); if (q.kind == LightLayer.SKY) daylight(d, q); level.getLightEngine().queueSectionData(q.kind, q.at, d); dirty.add(q.at.asLong()); } }

	/** Has what stands here come yet? */
	boolean gone(double px, double pz) { return now < comes.get(ChunkPos.asLong((int) Math.floor(px) >> 4, (int) Math.floor(pz) >> 4)); }

	/** Leaves only those people in the terrain whose turn has come. Called again whenever the mod has made a new list. */
	void crowd() { crowd(this::gone); }
	interface Gone { boolean test(double x, double z); }
	void crowd(Gone gone) {
		try {
			Object m = GUESTS.get(null); if (m != shown) all = m; Long2ObjectOpenHashMap<Object> l = new Long2ObjectOpenHashMap<>(); for (Long2ObjectMap.Entry<?> e : ((Long2ObjectMap<?>) all).long2ObjectEntrySet()) if (!gone.test(BlockPos.getX(e.getLongKey()), BlockPos.getZ(e.getLongKey()))) l.put(e.getLongKey(), e.getValue());
			GUESTS.set(null, shown = l);
		} catch (IllegalAccessException e) { throw new IllegalStateException(e); }
	}

	void redraw(Minecraft mc, LongOpenHashSet dirty) { for (LongIterator i = dirty.iterator(); i.hasNext();) { long s = i.nextLong(); mc.levelRenderer.setSectionDirty(SectionPos.x(s), SectionPos.y(s), SectionPos.z(s)); } }

	/** She who goes up to heaven would hang over the empty land: she is not in this picture. */
	private void alone() { for (Entity e : level.entitiesForRendering()) if (BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath().equals("ascent")) { level.removeEntity(e.getId(), Entity.RemovalReason.DISCARDED); return; } }

	/** Everything that has returned by now. */
	boolean to(Minecraft mc, double t) {
		int from = done; LongOpenHashSet dirty = new LongOpenHashSet(); alone();
		for (; done < n && when[done] <= t; done++) { LevelChunk c = level.getChunk(x[done] >> 4, z[done] >> 4); put(c, done, state[done], dirty); if (entity[done] != null) c.setBlockEntity(entity[done]); }
		now = t; boolean came = false;
		for (LongIterator i = dark.keySet().iterator(); i.hasNext();) { long c = i.nextLong(); if (comes.get(c) > t) continue; came = true; for (Light q : dark.get(c)) { level.getLightEngine().queueSectionData(q.kind, q.at, q.was); dirty.add(q.at.asLong()); } i.remove(); }
		if (came) { level.getLightEngine().runLightUpdates(); crowd(); }
		redraw(mc, dirty); return done > from;
	}
}
