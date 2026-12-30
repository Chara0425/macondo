package macondo.client;

import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.SortedMap;
import java.util.TreeMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.language.LanguageInfo;
import net.minecraft.client.resources.language.LanguageManager;
import net.minecraft.network.chat.Component;

/** The town's own words are kept in Chinese everywhere and put into the player's where they are shown. It speaks three languages: Chinese (also for the traditional and the classical form), Spanish (for all kinds of it), and English for everybody else. The game's own words follow the language chosen. */
public enum Tongue {
	CHINESE, ENGLISH, SPANISH;

	/** Chinese -> this language, written by the generator (tongues.py). */
	private final Map<String, String> words = new HashMap<>();
	static { ENGLISH.read("english"); SPANISH.read("spanish"); }

	private void read(String name) {
		try (InputStreamReader r = new InputStreamReader(Tongue.class.getResourceAsStream("/assets/macondo/texts/" + name + ".json"), StandardCharsets.UTF_8)) { JsonParser.parseReader(r).getAsJsonObject().entrySet().forEach(e -> words.put(e.getKey(), e.getValue().getAsString())); }
		catch (IOException e) { throw new IllegalStateException(e); }
	}

	public static Tongue now() { String c = Minecraft.getInstance().getLanguageManager().getSelected(); return c.startsWith("zh_") || c.equals("lzh") ? CHINESE : c.startsWith("es_") || c.equals("esan") ? SPANISH : ENGLISH; }

	/** What is shown for one of the town's texts. Anything else comes back as it is. */
	public static String of(String s) { return ENGLISH.words.containsKey(s) ? now().words.getOrDefault(s, s) : s; }

	/** The Spanish of one of García Márquez's own sentences (they have a star), for those who read a translation of it; nothing for anything else. */
	public static String original(String s) { return s.startsWith("* ") && now() != SPANISH ? SPANISH.words.getOrDefault(s, "  ").substring(2) : ""; }

	/** In Spanish for everybody. */
	public static String spanish(String s) { return SPANISH.words.getOrDefault(s, s); }

	/** A file there is one of for every language: name, name_en, name_es. */
	public String file(String name, String end) { return name + switch (this) { case CHINESE -> ""; case ENGLISH -> "_en"; case SPANISH -> "_es"; } + end; }

	// ---------------------------------------------------------------- the list of languages
	private static final List<String> SPOKEN = List.of("en_us", "es_es", "zh_cn");

	public static SortedMap<String, LanguageInfo> first(SortedMap<String, LanguageInfo> all) { SortedMap<String, LanguageInfo> m = new TreeMap<>(Comparator.comparing((String c) -> SPOKEN.contains(c) ? SPOKEN.indexOf(c) : 3).thenComparing(Comparator.naturalOrder())); m.putAll(all); return m; }

	/** The three have a star, and say what for. */
	public static Component marked(LanguageInfo i) {
		LanguageManager m = Minecraft.getInstance().getLanguageManager(); if (SPOKEN.stream().noneMatch(c -> i.equals(m.getLanguage(c)))) return i.toComponent();
		return Component.empty().append(Component.literal("★ ").append(i.toComponent()).withColor(0xFFCF4A)).append(Component.literal(switch (now()) { case CHINESE -> "  马孔多的界面和对话"; case ENGLISH -> "  Macondo's menus and dialogue"; case SPANISH -> "  Menús y diálogos de Macondo"; }).withColor(0xB9A67E));
	}

	/** What the stars mean, and what all others get. */
	public static Component note() { return Component.literal(switch (now()) { case CHINESE -> "★ 镇上说英文、西班牙文和中文，选其他语言时说英文"; case ENGLISH -> "★ Macondo speaks English, Spanish and Chinese. In other languages: English."; case SPANISH -> "★ Macondo habla inglés, español y chino. En otros idiomas: inglés."; }).withColor(0xFFCF4A); }
}
