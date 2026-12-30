package macondo.film;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/** With -Dfilm.han=true every text with a Chinese sign in it that the game puts on the screen is written to the log once: in another language there must be none but the names of languages. */
public final class Han {
	public static final boolean ON = Boolean.getBoolean("film.han"); private static final Set<String> SEEN = ConcurrentHashMap.newKeySet();
	public static void look(String s) { if (ON && s.codePoints().anyMatch(p -> Character.UnicodeScript.of(p) == Character.UnicodeScript.HAN) && SEEN.add(s)) System.out.println("[han] " + s); }
	private Han() {}
}
