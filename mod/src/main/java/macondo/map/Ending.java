package macondo.map;

import net.minecraft.network.protocol.game.ClientboundStopSoundPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.Heightmap;

/** The last page. While it is read the sun races and the wind takes the town apart (that part is drawn by the reader's game); then he stands where the town has not been built yet. */
final class Ending {
	/** Ticks: the sun begins to race, the town is gone, the reader may go. */
	private static final int RACE = 60, GONE = 862, OVER = 1965;
	private final MapRules rules; private final MapState state;

	Ending(MapRules r) { rules = r; state = r.state; }

	void begin(ServerPlayer p) {
		if (state.end > 0 || p.level() != rules.level() || p.getX() > rules.file.far() - 600) return;
		state.end = 1; state.reader = p.getUUID(); p.connection.send(new ClientboundStopSoundPacket(null, null)); MapRules.sound(p, "macondo:event.page", 1, 1);
	}

	/** True while the ending rules the sky. It only goes on while its reader is here. */
	boolean tick() {
		if (state.end == 0) return false;
		ServerPlayer p = rules.server.getPlayerList().getPlayer(state.reader); if (p == null || p.level() != rules.level() || !p.connection.hasClientLoaded()) return p != null;
		int t = ++state.end; ServerLevel l = rules.level(); int far = rules.file.far(); double[] e = rules.file.empty();
		for (MapFile.Line s : t < GONE ? rules.file.ending() : rules.file.after()) if (s.at() == t) MapRules.title(p, " ", s.line(), t < GONE ? 6 : 40, t < GONE ? 70 : 110, t < GONE ? 12 : 60);
		if (t >= RACE && t < GONE) rules.time(state.time + (t <= 300 ? 6 : t <= 520 ? 6 + (t - 300) * .16 : t <= 700 ? 40 + (t - 520) * .7 : 166 + (t - 700) * 1.6));                 // faster and faster
		if (t == 560 || t == 800) l.getChunkSource().addTicketWithRadius(TicketType.PORTAL, new ChunkPos((int) (e[0] + far) >> 4, (int) Math.floor(e[1]) >> 4), 9);                                            // the empty land is there before he is
		if (t == GONE) {
			int x = (int) Math.floor(e[0] + far), z = (int) Math.floor(e[1]); l.getChunk(x >> 4, z >> 4); MapRules.go(p, e[0] + far, l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), e[1], (float) e[2], (float) e[3]); rules.time(-650);
		}
		if (t > GONE) rules.time(Math.min(250, state.time + 1.2));
		if (t >= OVER) state.end = 0;
		return true;
	}
}
