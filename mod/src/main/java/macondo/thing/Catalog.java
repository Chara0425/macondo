package macondo.thing;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.JsonOps;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.world.level.block.SoundType;

/** The furniture one can hold in hand, read once from the mod itself (written by catalog.py). Pieces look south: what stands is on y = 0 round (0, 0), what hangs on a wall has its back at z = 0 and its middle at (0, 0), what hangs from above ends at y = 0. */
public final class Catalog {
	public enum Mount { FLOOR, WALL, CEILING }

	/** cells: how many blocks wide and deep (on a wall: wide and high) it is laid out for, empty for small things that stand anywhere; of: the kind of which this is a variant; shown: how many of its pieces are there when the map's builder puts it down (the rest are blocks); stuff: what it sounds like; look: tilt and turn of its picture in the inventory, if not the usual ones; cut: share of its height which that picture shows, from below, 0 = all; sharp: that picture is drawn without smoothing. */
	public record Entry(String id, String group, Mount mount, int light, List<Integer> cells, String of, int shown, String stuff, List<Integer> look, float cut, boolean sharp, Thing thing) {
		static final Codec<Entry> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.STRING.fieldOf("id").forGetter(Entry::id), Codec.STRING.fieldOf("group").forGetter(Entry::group),
			Codec.STRING.optionalFieldOf("mount", "floor").xmap(s -> Mount.valueOf(s.toUpperCase()), m -> m.name().toLowerCase()).forGetter(Entry::mount), Codec.INT.optionalFieldOf("light", 0).forGetter(Entry::light),
			Codec.INT.listOf().optionalFieldOf("cells", List.of()).forGetter(Entry::cells), Codec.STRING.optionalFieldOf("of", "").forGetter(Entry::of), Codec.INT.optionalFieldOf("shown", 0).forGetter(Entry::shown), Codec.STRING.optionalFieldOf("stuff", "wood").forGetter(Entry::stuff),
			Codec.INT.listOf().optionalFieldOf("look", List.of()).forGetter(Entry::look), Codec.FLOAT.optionalFieldOf("cut", 0F).forGetter(Entry::cut), Codec.BOOL.optionalFieldOf("sharp", false).forGetter(Entry::sharp),
			Thing.CODEC.fieldOf("thing").forGetter(Entry::thing)).apply(i, Entry::new));

		public SoundType sound() { return switch (stuff) { case "metal" -> SoundType.COPPER; case "glass" -> SoundType.GLASS; case "cloth" -> SoundType.WOOL; case "stone" -> SoundType.STONE; case "clay" -> SoundType.DECORATED_POT; case "plant" -> SoundType.AZALEA; case "paper" -> SoundType.CHISELED_BOOKSHELF; default -> SoundType.WOOD; }; }
	}

	/** A tab of the creative inventory. */
	public record Group(String id, String icon) {
		static final Codec<Group> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.STRING.fieldOf("id").forGetter(Group::id), Codec.STRING.fieldOf("icon").forGetter(Group::icon)).apply(i, Group::new));
	}

	public static final Map<String, Entry> ALL = new LinkedHashMap<>();
	public static final List<Group> GROUPS;
	private static final Map<String, List<Entry>> FAMILIES = new HashMap<>();

	static {
		try (InputStreamReader r = new InputStreamReader(Catalog.class.getResourceAsStream("/data/macondo/catalog.json"), StandardCharsets.UTF_8)) {
			JsonObject o = JsonParser.parseReader(r).getAsJsonObject(); GROUPS = Group.CODEC.listOf().parse(JsonOps.INSTANCE, o.get("groups")).getOrThrow();
			for (Entry e : Entry.CODEC.listOf().parse(JsonOps.INSTANCE, o.get("things")).getOrThrow()) { ALL.put(e.id, e); FAMILIES.computeIfAbsent(e.of.isEmpty() ? e.id : e.of, k -> new ArrayList<>()).add(e); }
		} catch (IOException e) { throw new IllegalStateException(e); }
	}

	/** An entry and its variants in other colours and sizes. */
	public static List<Entry> family(String kind) { Entry e = ALL.get(kind); return FAMILIES.getOrDefault(e == null || e.of.isEmpty() ? kind : e.of, List.of()); }

	private Catalog() {}
}
