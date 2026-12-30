package macondo.client.map;

import com.mojang.math.Axis;
import macondo.map.MapInit;
import net.fabricmc.fabric.api.client.particle.v1.ParticleFactoryRegistry;
import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.FallingLeavesParticle;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.renderer.state.QuadParticleRenderState;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.util.Mth;
import net.minecraft.world.level.levelgen.Heightmap;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** The particles of the mod: petals of the yellow flowers, torn pages, dust in the wind, the glint of the gold fishes. */
final class Flying {
	static void init() {
		ParticleFactoryRegistry r = ParticleFactoryRegistry.getInstance();
		// none falls under a roof, except where one is asked for (a = 1)
		r.register(MapInit.PETAL, s -> (o, l, x, y, z, a, b, c, q) -> { if (a == 0 && l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.floor(x), Mth.floor(z)) > y + .5) return null; Petal p = new Petal(l, x, y, z, s.get(q)); p.setColor(o.getRed(), o.getGreen(), o.getBlue()); return p; });
		r.register(MapInit.PAGE, s -> (o, l, x, y, z, a, b, c, q) -> new Page(l, x, y, z, a, b, c, s.get(q)));
		r.register(MapInit.DUST, s -> (o, l, x, y, z, a, b, c, q) -> new Dust(l, x, y, z, a, b, c, s.get(q)));
		r.register(MapInit.GLINT, s -> (o, l, x, y, z, a, b, c, q) -> new Glint(l, x, y, z, a, b, c, s));
	}

	private static class Petal extends FallingLeavesParticle { Petal(ClientLevel l, double x, double y, double z, TextureAtlasSprite s) { super(l, x, y, z, s, .07F, 10, true, false, 2, .021F); } }

	/** Tumbles through the air; both sides are written on. */
	private static class Page extends SingleQuadParticle {
		private final float ax = random.nextFloat() * 2 - 1, ay = random.nextFloat() * 2 - 1, spin = .12F + random.nextFloat() * .3F;

		Page(ClientLevel l, double x, double y, double z, double a, double b, double c, TextureAtlasSprite s) { super(l, x, y, z, s); xd = a; yd = b; zd = c; lifetime = 50 + random.nextInt(60); quadSize = .1F + random.nextFloat() * .09F; hasPhysics = false; roll = oRoll = random.nextFloat() * 6; }

		@Override public void tick() {
			super.tick(); oRoll = roll; roll += spin; xd += Mth.sin(roll * .7F + ax * 9) * .02 - .004; yd += Mth.cos(roll * .9F) * .02 + .001; zd += Mth.cos(roll * .6F + ay * 9) * .02; xd *= .98; yd *= .96; zd *= .98;
		}

		@Override public void extract(QuadParticleRenderState st, Camera cam, float t) {
			Quaternionf q = new Quaternionf().rotateAxis(Mth.lerp(t, oRoll, roll), new Vector3f(ax, ay, .6F).normalize()); extractRotatedQuad(st, cam, q, t); extractRotatedQuad(st, cam, new Quaternionf(q).mul(Axis.YP.rotationDegrees(180)), t);
		}

		@Override protected Layer getLayer() { return Layer.OPAQUE; }
	}

	private static class Dust extends SingleQuadParticle {
		private final float full = .25F + random.nextFloat() * .45F;

		Dust(ClientLevel l, double x, double y, double z, double a, double b, double c, TextureAtlasSprite s) {
			super(l, x, y, z, s); xd = a; yd = b; zd = c; lifetime = 18 + random.nextInt(24); quadSize = .05F + random.nextFloat() * random.nextFloat() * .2F; hasPhysics = false; friction = .99F; float k = .85F + random.nextFloat() * .15F; setColor(.86F * k, .75F * k, .55F * k); alpha = 0;
		}

		@Override public void tick() { super.tick(); alpha = full * Mth.clamp(Math.min(age / 6F, (lifetime - age) / 9F), 0, 1); }
		@Override protected Layer getLayer() { return Layer.TRANSLUCENT; }
	}

	private static class Glint extends SingleQuadParticle {
		private final SpriteSet all;

		Glint(ClientLevel l, double x, double y, double z, double a, double b, double c, SpriteSet s) { super(l, x, y, z, s.get(0, 14)); all = s; xd = a; yd = b; zd = c; lifetime = 14; quadSize = .06F + random.nextFloat() * .03F; hasPhysics = false; }

		@Override public void tick() { super.tick(); setSpriteFromAge(all); }
		@Override protected int getLightColor(float t) { return 0xF000F0; }
		@Override protected Layer getLayer() { return Layer.OPAQUE; }
	}

	private Flying() {}
}
