package macondo.client.map;

import com.mojang.brigadier.StringReader;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.List;
import macondo.map.MapFile;
import macondo.map.MapInit;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.commands.arguments.ParticleArgument;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;

/** The sounds, the smoke, the drops and petals of the town round the player. */
final class Surroundings {
	private final List<MapFile.Sound> sounds; private final List<MapFile.Emit> emits; private final ParticleOptions[] kinds;
	/** When a sound may be heard again, and whether the player stands within its reach. */
	private final long[] due; private final boolean[] near; private long tick;

	Surroundings(MapFile f, ClientLevel l) {
		sounds = f.sounds(); emits = f.emits(); due = new long[sounds.size()]; near = new boolean[due.length]; kinds = new ParticleOptions[emits.size()];
		try { for (int i = 0; i < kinds.length; i++) kinds[i] = ParticleArgument.readParticle(new StringReader(emits.get(i).particle()), l.registryAccess()); } catch (CommandSyntaxException e) { throw new IllegalStateException(e); }
	}

	private static boolean within(LocalPlayer p, double[] at, double r) { return p.distanceToSqr(at[0], at[1], at[2]) < r * r; }

	void tick(ClientLevel l, LocalPlayer p, boolean quiet) {
		tick++; RandomSource r = l.random;
		for (int i = 0; i < due.length; i++) {
			MapFile.Sound s = sounds.get(i); boolean in = !quiet && within(p, s.pos(), s.radius());
			if (in && !near[i] && tick >= due[i]) due[i] = tick + r.nextInt(30);
			else if (in && tick >= due[i]) { l.playLocalSound(s.pos()[0], s.pos()[1], s.pos()[2], MapInit.SOUNDS.get(s.event().substring(8)), SoundSource.AMBIENT, s.volume(), 1, false); due[i] = tick + s.period(); }
			near[i] = in;
		}
		for (int i = 0; i < kinds.length; i++) {
			MapFile.Emit e = emits.get(i); if ((tick + i * 7) % e.every() != 0 || !within(p, e.pos(), e.radius())) continue;
			double[] d = e.spread(); double v = e.speed();
			for (int k = 0; k < e.count(); k++) l.addParticle(kinds[i], true, false, e.pos()[0] + r.nextGaussian() * d[0], e.pos()[1] + r.nextGaussian() * d[1], e.pos()[2] + r.nextGaussian() * d[2], r.nextGaussian() * v, r.nextGaussian() * v, r.nextGaussian() * v);
		}
	}
}
