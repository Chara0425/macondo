package macondo.people;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Everybody the mod knows, read once from the mod itself (written by the generator, crowd.py). */
public final class Cast {
	/** caption: what stands under the picture; like: whose face this one has; photo: place on the album's sheet, -1 if there is no picture. */
	public record Entry(String who, String name, String caption, String like, int photo, Look look) {}
	/** One part of the album. tab: a single letter; note: a line at the foot of its last page. */
	public record Chapter(String tab, String title, String note, List<Entry> people) {}

	public static final Map<String, Entry> ALL = new LinkedHashMap<>();
	public static final List<Chapter> ALBUM = new ArrayList<>();
	/** The sheet of photographs: so many beside each other, so many rows; the same rows again below in colour. */
	public static int columns, rows;

	static {
		try (InputStreamReader r = new InputStreamReader(Cast.class.getResourceAsStream("/data/macondo/people.json"), StandardCharsets.UTF_8)) {
			JsonObject j = JsonParser.parseReader(r).getAsJsonObject(); columns = j.get("columns").getAsInt(); rows = j.get("rows").getAsInt();
			for (Map.Entry<String, JsonElement> e : j.getAsJsonObject("people").entrySet()) {
				JsonObject p = e.getValue().getAsJsonObject(); String who = e.getKey();
				ALL.put(who, new Entry(who, p.get("name").getAsString(), p.get("caption").getAsString(), p.get("like").getAsString(), p.get("photo").getAsInt(), new Look(who, p.get("skin").getAsString(), p.get("slim").getAsBoolean(), p.get("scale").getAsFloat(), p.get("sit").getAsBoolean() ? Look.Stance.SITTING : Look.Stance.STANDING,
					p.get("hat").getAsString(), p.get("hand").getAsString(), p.get("cape").getAsString(), "", "", "")));
			}
			for (JsonElement e : j.getAsJsonArray("album")) { JsonObject c = e.getAsJsonObject(); List<Entry> l = new ArrayList<>(); JsonArray a = c.getAsJsonArray("who"); for (JsonElement w : a) l.add(ALL.get(w.getAsString())); ALBUM.add(new Chapter(c.get("tab").getAsString(), c.get("title").getAsString(), c.get("note").getAsString(), l)); }
		} catch (IOException e) { throw new IllegalStateException(e); }
	}

	public static String name(String who) { Entry e = ALL.get(who); return e == null ? who : e.name; }

	private Cast() {}
}
