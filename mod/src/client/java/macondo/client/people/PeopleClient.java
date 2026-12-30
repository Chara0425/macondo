package macondo.client.people;

import macondo.people.AlbumItem;
import macondo.people.PeopleInit;
import macondo.people.Person;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientEntityEvents;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.entity.EntityRenderers;

public final class PeopleClient {
	public static void init() {
		EntityRenderers.register(PeopleInit.PERSON, PersonRenderer::new);
		ClientEntityEvents.ENTITY_LOAD.register((e, l) -> { if (e instanceof Person p) Crowd.enter(p); }); ClientEntityEvents.ENTITY_UNLOAD.register((e, l) -> { if (e instanceof Person p) Crowd.leave(p); });
		ClientTickEvents.END_CLIENT_TICK.register(Crowd::tick); Speech.init(); Person.spoken = Speech::answer; AlbumItem.opened = h -> Minecraft.getInstance().setScreen(new AlbumScreen(h));
	}

	private PeopleClient() {}
}
