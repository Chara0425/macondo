package macondo.client.people;

import macondo.people.Look;
import macondo.people.Look.Stance;
import org.joml.Matrix4f;

/** The stance of a figure at one moment, reckoned as the game does for its own human figures. Angles in radians, pivots in pixels; the parts are those of Figure. */
final class Posture {
	private static final float PI = (float) Math.PI;
	final float[] x = new float[6], y = new float[6], z = new float[6], rx = new float[6], ry = new float[6], rz = new float[6];
	/** Turn of the shoulders, height the chest is lifted by a breath (pixels), swing of the cape. */
	float shoulders, breath, cape;
	/** Twelve numbers a part (3x4, by rows): from the space of the part to blocks round the person's position. */
	final float[] m = new float[Figure.PARTS * 12];
	private final Matrix4f base = new Matrix4f(), t = new Matrix4f();

	/** As the generator's mannequins stood. pitch: of the head, degrees. */
	Posture rest(Look l, float pitch) {
		boolean sit = l.stance() == Stance.SITTING, duck = l.stance() == Stance.CROUCHING, hold = !l.hand().isEmpty() && !l.hand().equals("aim"); float lift = duck ? 3.2F : 0, lean = duck ? .4F : 0, arm = sit ? -PI / 5 : 0, head = pitch * PI / 180; shoulders = breath = cape = 0;
		set(0, 0, duck ? 4.2F : 0, 0, head, 0, 0); set(1, 0, lift, 0, duck ? .5F : 0, 0, 0); set(2, -5, 2 + lift, 0, (hold ? arm / 2 - PI / 10 : arm) + lean, 0, .05F); set(3, 5, 2 + lift, 0, arm + lean, 0, -.05F);
		if (sit) { set(4, -1.9F, 12, 0, -1.4137167F, PI / 10, .07853982F); set(5, 1.9F, 12, 0, -1.4137167F, -PI / 10, -.07853982F); }
		else { float d = duck ? 4 : 0; set(4, -1.9F, 12, d, 0, .005F, .005F); set(5, 1.9F, 12, d, 0, -.005F, -.005F); }
		if (l.hand().equals("aim")) { ry[2] = -.3F; rx[2] = -PI / 2 + .1F + head; ry[3] = .6F; rx[3] = -1.5F + head; }
		if (l.stance() == Stance.SWIMMING) { rx[0] = -PI / 4; for (int i = 2; i < 4; i++) { rx[i] = 0; ry[i] = rz[i] = PI; } rx[4] = .3F; rx[5] = -.3F; }
		return this;
	}

	private void set(int i, float a, float b, float c, float d, float e, float f) { x[i] = a; y[i] = b; z[i] = c; rx[i] = d; ry[i] = e; rz[i] = f; }

	/** Works the matrices out. yaw: of the body, degrees. */
	Posture place(Look l, float yaw) {
		float k = l.scale(), a = yaw * PI / 180; base.identity(); if (l.stance() == Stance.CROUCHING) base.translate(0, -.125F * k, 0);
		base.scale(k);
		switch (l.stance()) {
			case LYING -> base.rotateY(a).rotateZ(PI / 2).rotateY(PI * 1.5F);
			case SWIMMING -> base.rotateY(PI - a).rotateX(-PI / 2).translate(0, -1, .3F);
			default -> base.rotateY(PI - a);
		}
		base.scale(-1, -1, 1).scale(.9375F).translate(0, -1.501F, 0);
		for (int i = 0; i < 6; i++) {
			t.set(base); if (i < 4) t.rotateY(shoulders);
			t.translate(x[i] / 16, (y[i] - (i < 4 ? breath : 0)) / 16, z[i] / 16).rotateZYX(rz[i], ry[i], rx[i]); if (i == 1) { t.scale(1, 1 + breath / 12, 1); write(i); t.translate(0, 0, 2 / 16F).rotateX(PI / 30 + cape).rotateY(PI); write(Figure.CAPE); } else write(i);
		}
		return this;
	}

	private void write(int i) { int o = i * 12; m[o] = t.m00(); m[o + 1] = t.m10(); m[o + 2] = t.m20(); m[o + 3] = t.m30(); m[o + 4] = t.m01(); m[o + 5] = t.m11(); m[o + 6] = t.m21(); m[o + 7] = t.m31(); m[o + 8] = t.m02(); m[o + 9] = t.m12(); m[o + 10] = t.m22(); m[o + 11] = t.m32(); }
}
