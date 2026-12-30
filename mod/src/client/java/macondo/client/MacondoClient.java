package macondo.client;

import macondo.client.map.MapClient;
import macondo.client.mesh.Mesher;
import macondo.client.mesh.Models;
import macondo.client.people.PeopleClient;
import macondo.client.thing.PackClient;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;

public class MacondoClient implements ClientModInitializer {
	@Override public void onInitializeClient() {
		Models.load(); PackClient.init(); PeopleClient.init(); MapClient.init();
		ClientTickEvents.END_CLIENT_TICK.register(Mesher::tick);
	}
}
