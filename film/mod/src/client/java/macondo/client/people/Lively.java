package macondo.client.people;

import java.lang.reflect.Field;
import macondo.film.Bent;
import macondo.film.Film;
import macondo.people.Look;
import macondo.people.Look.Stance;
import net.minecraft.util.Mth;

/** For the trailer the people of the town do more than when one plays: they turn their heads after the camera, wave, clap and hop, and those of the famous scenes do what they are known for. In the package of the mod's own people, whose postures it changes. */
public final class Lively {
	private static final float PI = Mth.PI; private static final Field POSTURE;
	static { try { POSTURE = Body.class.getDeclaredField("posture"); POSTURE.setAccessible(true); } catch (NoSuchFieldException e) { throw new IllegalStateException(e); } }

	private static float sin(double a) { return (float) Math.sin(a); }
	private static float step(double from, double to, double v) { float t = (float) Math.clamp((v - from) / (to - from), 0, 1); return t * t * (3 - 2 * t); }
	private static void to(float[] a, int i, float v, float k) { a[i] += (v - a[i]) * k; }

	/** Called when the posture of a person is known, before it is worked out. */
	public static void play(Object body) {
		if (!Film.on()) return;
		Body b = (Body) body; Look l = b.person.look(); Stance s = l.stance(); if (s == Stance.LYING || s == Stance.SWIMMING || Film.gone(b.person.getX(), b.person.getZ())) return;
		Posture q; try { q = (Posture) POSTURE.get(b); } catch (IllegalAccessException e) { throw new IllegalStateException(e); }
		float[] g = ((Bent) (Object) q).macondo$bend(); double t = Film.since(); int id = b.person.getUUID().hashCode(); double f = (id & 1023) / 163.; boolean sit = s == Stance.SITTING, small = l.scale() < .8F, free = l.hand().isEmpty(); int arm = free ? 2 : 3; float out = arm == 2 ? 1 : -1;
		if (part(l, q, g, t, f, b.person.getY(), b.person.getX())) return;
		double dx = Crowd.eye.x - b.person.getX(), dy = Crowd.eye.y - b.person.getY() - b.person.eyes(), dz = Crowd.eye.z - b.person.getZ(), d = Math.sqrt(dx * dx + dy * dy + dz * dz);
		float rel = Mth.wrapDegrees((float) Math.toDegrees(Math.atan2(-dx, dz)) - b.person.getYRot()) * Mth.DEG_TO_RAD, see = step(36, 18, d) * step(2.4, 1.7, Math.abs(rel)), w = step(38, 22, d);
		// everybody: weight from one leg to the other, and the eyes on whoever flies by
		q.shoulders += .08F * sin(t * 1.7 + f); q.rz[0] += .05F * sin(t * 1.3 + f * 2); q.rx[2] += .12F * sin(t * 1.9 + f); q.rx[3] -= .12F * sin(t * 1.9 + f);
		float turn = Mth.clamp(rel, -1.5F, 1.5F) * see; q.shoulders += .3F * turn; q.ry[0] += .7F * turn; q.rx[0] += Mth.clamp((float) -Math.atan2(dy, Math.sqrt(dx * dx + dz * dz)), -.8F, .6F) * see;
		int role = small ? (id >> 10 & 1) * 3 : Math.floorMod(id >> 10, 8);
		switch (role) {
			case 0, 1, 2 -> { to(q.rx, arm, 0, w); to(q.ry, arm, out * PI / 2, w); to(q.rz, arm, out * (2.45F + .12F * sin(t * 11 + f)), w); to(g, arm - 2, .55F + .5F * sin(t * 11 + f), w); }                      // waves from the elbow
			case 3 -> {                                                                         // hops, arms in the air
				float up = Math.abs(sin(t * 7 + f)), low = (1 - up) * (1 - up) * w; if (!sit) { for (int i = 0; i < 6; i++) q.y[i] -= 4.5F * w * up - 2.2F * low; for (int i = 4; i < 6; i++) { q.rx[i] -= .62F * low; g[i - 2] += 1.24F * low; } }
				for (int i = free ? 2 : 3; i < 4; i++) { to(q.rx, i, 0, w); to(q.ry, i, (i == 2 ? 1 : -1) * PI / 2, w); to(q.rz, i, (i == 2 ? 1 : -1) * 2.6F, w); to(g, i - 2, .35F + .3F * sin(t * 14 + f), w); }
			}
			case 4 -> { if (free) for (int i = 2; i < 4; i++) { to(q.rx, i, -.75F, w); to(q.ry, i, (i == 2 ? -1 : 1) * (.42F + .16F * sin(t * 15 + f)), w); to(g, i - 2, 1.15F + .12F * sin(t * 15 + f), w); } }      // claps
			case 5 -> { q.rx[arm] -= (.5F + .15F * sin(t * 6 + f)) * w; q.ry[arm] += .35F * sin(t * 4.3 + f) * w; to(g, arm - 2, 1.05F + .4F * sin(t * 6 + f + 1), w); q.rx[0] += .1F * sin(t * 6 + f) * w; }          // tells somebody something
			case 6 -> {                                                                         // dances on the spot
				q.shoulders += .3F * sin(t * 5.2 + f) * w; for (int i = 2; i < 4; i++) { q.rx[i] -= (.35F + .4F * sin(t * 5.2 + f + i * PI)) * w; to(g, i - 2, 1.3F, w); }
				if (!sit) for (int i = 4; i < 6; i++) { float k = Math.max(0, sin(t * 5.2 + f + i * PI)) * w; q.rx[i] -= .6F * k; g[i - 2] += 1.1F * k; }
			}
			default -> { q.rx[0] += .08F * sin(t * 3 + f); }
		}
	}

	/** The scenes of the book. */
	private static boolean part(Look l, Posture q, float[] g, double t, double f, double y, double x) {
		switch (l.who()) {
			case "fat_matron", "aureliano_segundo" -> {                                              // the eating match: she with both hands, he with one
				if (l.stance() != Stance.SITTING) return false;
				boolean she = l.who().equals("fat_matron"); double v = t * (she ? 8.5 : 6.5);
				for (int i = 2; i < 4; i++) { if (i == 3 && !she) { to(q.rx, 3, -.5F, .8F); g[1] = 1; continue; } float up = .5F + .5F * sin(v + (i == 3 ? PI : 0)); q.rx[i] = -.45F - .5F * up; q.ry[i] = (i == 2 ? -1 : 1) * (.1F + .4F * up); g[i - 2] = .9F + 1.25F * up; }
				q.rx[0] += .16F + .12F * sin(v * 2); q.shoulders += .12F * sin(v); return true;
			}
			case "father_nicanor" -> {                                                               // in the air: he treads it
				if (y < 73) return false;
				float bob = 1.6F * sin(t * 2.4); for (int i = 0; i < 6; i++) q.y[i] += bob; for (int i = 4; i < 6; i++) { float k = sin(t * 7 + i * PI); q.rx[i] += .35F * k; g[i - 2] = .8F - .7F * k; } g[0] = .5F + .4F * sin(t * 9 - 1); g[1] = g[0]; q.rx[2] = -.5F; q.rx[3] = -.5F; q.rz[2] = 1.15F + .5F * sin(t * 9); q.rz[3] = -1.15F - .5F * sin(t * 9); q.rx[0] += .25F + .1F * sin(t * 3); q.ry[0] += .35F * sin(t * 2); return true;
			}
			case "aureliano_old" -> {                                                                // the hammer on a little gold fish
				if (l.stance() != Stance.SITTING) return false;
				double v = (t * 1.667) % 1; float hit = (float) (v < .3 ? 1 - v / .3 : Math.pow((v - .3) / .7, .6)); q.rx[2] = -.5F - .35F * hit; q.ry[2] = -.25F; g[0] = .75F + .95F * hit; q.rx[3] = -.6F; q.ry[3] = .3F; g[1] = .9F; q.rx[0] += .1F * (1 - hit); return true;
			}
			case "ursula" -> { if (l.scale() > .93F || y > 71 || x < 0) return false; q.rx[2] = -.55F + .2F * sin(t * 7); q.rx[3] = -.55F - .2F * sin(t * 7); g[0] = .95F - .25F * sin(t * 7); g[1] = .95F + .25F * sin(t * 7); q.ry[2] = -.25F; q.ry[3] = .25F; q.shoulders += .1F * sin(t * 7); q.rx[0] += .06F * sin(t * 14); return true; }      // little animals of sugar
			case "jose_arcadio_old" -> { q.shoulders += .22F * sin(t * 5.3) * (.6F + .4F * sin(t * 1.1)); q.ry[0] += .5F * sin(t * 2.3); q.rx[0] += .14F * sin(t * 3.7); g[0] = .3F + .3F * sin(t * 5.3); g[1] = .3F - .3F * sin(t * 5.3); q.rz[0] += .1F * sin(t * 2.9); return true; }      // pulls at the ropes
			case "gypsy_giant" -> { for (int i = 2; i < 4; i++) { q.rx[i] = -1.2F + .12F * sin(t * 3 + i); q.rz[i] = (i == 2 ? 1 : -1) * (.75F + .2F * sin(t * 2.2)); g[i - 2] = .45F + .3F * sin(t * 2.2 + i); } q.rx[0] += .1F * sin(t * 4); q.ry[0] += .3F * sin(t * 1.4); return true; }      // shows the ice
			case "jose_arcadio_young" -> { if (x < 140) return false; q.rx[2] = -1.35F + .06F * sin(t * 5); q.ry[2] = -.1F; q.rx[0] += .05F; q.shoulders += .06F * sin(t * 1.6); return true; }                      // a hand on the ice
			default -> { return false; }
		}
	}

	private Lively() {}
}
