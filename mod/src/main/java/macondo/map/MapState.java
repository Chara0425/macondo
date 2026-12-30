package macondo.map;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.UUIDUtil;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

/** What a town remembers between two visits; saved with the world. */
public class MapState extends SavedData {
	/** What it remembers of one visitor. */
	public static class Visitor {
		static final Codec<Visitor> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.BOOL.fieldOf("arrived").forGetter(v -> v.arrived), Codec.BOOL.fieldOf("flies").forGetter(v -> v.flies), Codec.STRING.listOf().fieldOf("seen").forGetter(v -> List.copyOf(v.seen)))
			.apply(i, (a, f, s) -> { Visitor v = new Visitor(); v.arrived = a; v.flies = f; v.seen.addAll(s); return v; }));
		boolean arrived, flies; final Set<String> seen = new HashSet<>();
	}

	public static final Codec<MapState> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.DOUBLE.fieldOf("time").forGetter(s -> s.time), Codec.BOOL.fieldOf("still").forGetter(s -> s.still), Codec.INT.fieldOf("fish").forGetter(s -> s.fish), Codec.INT.fieldOf("melted").forGetter(s -> s.melted),
		Codec.INT.fieldOf("end").forGetter(s -> s.end), UUIDUtil.CODEC.fieldOf("reader").forGetter(s -> s.reader), Codec.unboundedMap(UUIDUtil.STRING_CODEC, Visitor.CODEC).fieldOf("visitors").forGetter(s -> s.visitors))
		.apply(i, (t, st, f, m, e, r, v) -> { MapState s = new MapState(); s.time = t; s.still = st; s.fish = f; s.melted = m; s.end = e; s.reader = r; s.visitors.putAll(v); return s; }));
	public static final SavedDataType<MapState> TYPE = new SavedDataType<>("macondo", MapState::new, CODEC, DataFixTypes.SAVED_DATA_COMMAND_STORAGE);

	/** The sun: time of day now, and whether it has been stopped. */
	double time = 200; boolean still;
	/** Gold fishes in the hand; how often the tin has melted them. */
	int fish, melted;
	/** Ticks since somebody began to read the parchments, 0 when nobody does. */
	int end; UUID reader = new UUID(0, 0);
	final Map<UUID, Visitor> visitors = new HashMap<>();

	Visitor of(UUID id) { return visitors.computeIfAbsent(id, k -> new Visitor()); }
}
