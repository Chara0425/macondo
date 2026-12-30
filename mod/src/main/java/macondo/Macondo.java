package macondo;

import macondo.map.MapInit;
import macondo.people.PeopleInit;
import macondo.thing.PackInit;
import macondo.thing.Things;
import net.fabricmc.api.ModInitializer;
import net.minecraft.resources.Identifier;

public class Macondo implements ModInitializer {
	public static Identifier id(String path) { return Identifier.fromNamespaceAndPath("macondo", path); }

	@Override public void onInitialize() { Things.init(); PackInit.init(); PeopleInit.init(); MapInit.init(); }
}
