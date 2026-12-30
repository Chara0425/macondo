package macondo.client.thing;

import com.google.common.base.Suppliers;
import com.google.common.collect.MapMaker;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.textures.AddressMode;
import com.mojang.blaze3d.textures.FilterMode;
import com.mojang.blaze3d.textures.GpuSampler;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import java.util.Map;
import java.util.OptionalDouble;
import java.util.function.Consumer;
import java.util.function.Supplier;
import macondo.client.mesh.Models;
import macondo.client.thing.mixin.RenderTypeMaker;
import macondo.thing.Catalog;
import macondo.thing.Catalog.Mount;
import macondo.thing.Piece;
import macondo.thing.Thing;
import macondo.thing.Things;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.rendertype.OutputTarget;
import net.minecraft.client.renderer.rendertype.RenderSetup;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.special.SpecialModelRenderer;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.joml.Vector3fc;
import org.jspecify.annotations.Nullable;

/** Things as items: the same quads as in the world, fitted into the slot, the hand, the frame. */
public final class ThingRenderer implements SpecialModelRenderer<ThingRenderer.Shown> {
	/** One thing to draw. The very same thing counts as equal, so that the inventory keeps its picture. */
	public static final class Shown {
		final Thing thing; Shown(Thing t) { thing = t; }
		@Override public boolean equals(Object o) { return o instanceof Shown s && s.thing == thing; }
		@Override public int hashCode() { return System.identityHashCode(thing); }
	}

	public record Unbaked(String kind) implements SpecialModelRenderer.Unbaked {
		public static final MapCodec<Unbaked> CODEC = Codec.STRING.optionalFieldOf("kind", "").xmap(Unbaked::new, Unbaked::kind);
		@Override public SpecialModelRenderer<?> bake(SpecialModelRenderer.BakingContext c) { return new ThingRenderer(Catalog.ALL.get(kind.isEmpty() ? "house_bones_bag" : kind).thing()); }
		@Override public MapCodec<Unbaked> type() { return CODEC; }
	}

	/** How to turn, shift and shrink a thing so that it fills a unit cube round the origin: in the inventory, and elsewhere. picture: flat, to be shown without shadows; top: what lies higher is left out in the inventory. */
	private record Fit(Matrix4f slot, Matrix4f whole, Matrix4f hand, float wide, float high, float deep, boolean picture, float top, boolean sharp) {}

	/** The game's own for items take the full pictures, and fine things turn to grit in a slot; the copies at half size are a middle way (the even smaller ones run into each other). */
	private static final Supplier<GpuSampler> FINE = Suppliers.memoize(() -> RenderSystem.getDevice().createSampler(AddressMode.CLAMP_TO_EDGE, AddressMode.CLAMP_TO_EDGE, FilterMode.LINEAR, FilterMode.NEAREST, 1, OptionalDouble.of(1)));
	private static final RenderType SOLID = RenderTypeMaker.create("macondo_thing", RenderSetup.builder(RenderPipelines.ENTITY_CUTOUT).withTexture("Sampler0", TextureAtlas.LOCATION_BLOCKS, FINE).useLightmap().useOverlay().affectsCrumbling().setOutline(RenderSetup.OutlineProperty.AFFECTS_OUTLINE).createRenderSetup()),
		GLASS = RenderTypeMaker.create("macondo_thing_glass", RenderSetup.builder(RenderPipelines.ITEM_ENTITY_TRANSLUCENT_CULL).withTexture("Sampler0", TextureAtlas.LOCATION_BLOCKS, FINE).setOutputTarget(OutputTarget.ITEM_ENTITY_TARGET).useLightmap().useOverlay().affectsCrumbling().sortOnUpload().setOutline(RenderSetup.OutlineProperty.AFFECTS_OUTLINE).createRenderSetup());
	/** The side on which the lamps of the inventory shine brightest (Lighting, ITEMS_3D). */
	private static final Vector3f SLOT_LIGHT = new Matrix4f().scaling(1, -1, 1).rotateYXZ(1.0821041F, 3.2375858F, 0).rotateYXZ((float) (-Math.PI / 8), (float) (Math.PI * .75), 0).transformDirection(new Vector3f(0, 1, 0));
	private static final Map<Thing, Fit> FITS = new MapMaker().weakKeys().makeMap();
	private final Shown own;

	private ThingRenderer(Thing t) { own = new Shown(t); }

	@Override public Shown extractArgument(ItemStack s) { Thing t = s.get(Things.THING); return t == null ? own : new Shown(t); }

	@Override public void getExtents(Consumer<Vector3fc> out) {
		Fit f = fit(own.thing); for (int i = 0; i < 8; i++) out.accept(new Vector3f(.5F + ((i & 1) - .5F) * f.wide, .5F + ((i >> 1 & 1) - .5F) * f.high, .5F + ((i >> 2) - .5F) * f.deep));
	}

	@Override public void submit(@Nullable Shown s, ItemDisplayContext c, PoseStack p, SubmitNodeCollector out, int light, int overlay, boolean foil, int outline) {
		Thing t = s == null ? own.thing : s.thing; Fit f = fit(t); boolean slot = c == ItemDisplayContext.GUI, flat = slot && f.picture; float top = slot ? f.top : 1e9F; p.pushPose(); p.translate(.5F, .5F, .5F); if (c == ItemDisplayContext.FIXED) p.translate(0, 0, f.deep / 2 - .02F);      // in a frame it stands before the board, not in it
		p.mulPose(slot ? f.slot : c.firstPerson() || c == ItemDisplayContext.THIRD_PERSON_LEFT_HAND || c == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND || c == ItemDisplayContext.GROUND ? f.hand : f.whole);
		out.submitCustomGeometry(p, f.sharp ? Sheets.cutoutBlockSheet() : SOLID, (q, v) -> draw(t, q, v, light, overlay, false, slot, flat, top));
		for (Piece i : t.pieces()) if (Models.get(i.model()) instanceof Models.Model m && m.glass) { out.order(1).submitCustomGeometry(p, f.sharp ? Sheets.translucentBlockItemSheet() : GLASS, (q, v) -> draw(t, q, v, light, overlay, true, slot, flat, top)); break; }
		p.popPose();
	}

	private static Fit fit(Thing t) { return FITS.computeIfAbsent(t, ThingRenderer::measured); }

	/** lo and hi of all corners after a turn. */
	private static Vector3f[] bounds(Thing t, Matrix4f turn, float top) {
		Vector3f lo = new Vector3f(1e9F), hi = new Vector3f(-1e9F), v = new Vector3f();
		for (Piece i : t.pieces()) if (Models.get(i.model()) instanceof Models.Model m) { Matrix4f a = new Matrix4f(turn).mul(i.matrix()); Matrix4f p = i.matrix(); for (int q = 0; q < m.n; q++) { if (middle(m, q, p) > top) continue; for (int k = q * 12; k < q * 12 + 12; k += 3) { a.transformPosition(m.pos[k], m.pos[k + 1], m.pos[k + 2], v); lo.min(v); hi.max(v); } } }
		return new Vector3f[] {lo, hi};
	}

	/** Height of the middle of a quad. */
	private static float middle(Models.Model m, int q, Matrix4f p) { float x = 0, y = 0, z = 0; for (int k = q * 12; k < q * 12 + 12; k += 3) { x += m.pos[k]; y += m.pos[k + 1]; z += m.pos[k + 2]; } return (p.m01() * x + p.m11() * y + p.m21() * z) / 4 + p.m31(); }

	private static Matrix4f into(Vector3f[] b, float k) { return new Matrix4f().scale(k).translate(-(b[0].x + b[1].x) / 2, -(b[0].y + b[1].y) / 2, -(b[0].z + b[1].z) / 2); }

	private static Fit measured(Thing t) {
		Vector3f[] b = bounds(t, new Matrix4f(), 1e9F); float w = b[1].x - b[0].x, h = b[1].y - b[0].y, d = b[1].z - b[0].z, l = Math.max(w, Math.max(h, d)); if (!(l > 0) || l > 1e8F) return new Fit(new Matrix4f(), new Matrix4f(), new Matrix4f(), 1, 1, 1, false, 0, false);
		Catalog.Entry e = Catalog.ALL.get(t.kind()); boolean picture = d < .3F * Math.max(w, h) && (e == null || e.mount() == Mount.WALL), lying = h < .12F * Math.max(w, d), own = e != null && !e.look().isEmpty(); float top = e == null || e.cut() == 0 ? 1e9F : b[0].y + h * e.cut();
		Matrix4f turn = new Matrix4f().rotateX((float) Math.toRadians(own ? e.look().get(0) : lying ? 52 : picture ? 12 : 26)).rotateY((float) Math.toRadians(own ? e.look().get(1) : picture ? -24 : -36)); Vector3f[] s = bounds(t, turn, top);
		return new Fit(into(s, .96F / Math.max(s[1].x - s[0].x, s[1].y - s[0].y)).mul(turn), into(b, 1 / l), into(b, Math.min(1 / l, (float) Math.pow(l, -.45))), w / l, h / l, d / l, picture && d < .12F * Math.max(w, h), top, e != null && e.sharp());
	}

	private static void draw(Thing t, PoseStack.Pose pose, VertexConsumer out, int light, int overlay, boolean glass, boolean slot, boolean bright, float top) {
		float[] sp = Models.sprites; if (sp.length == 0) return; Vector3f v = new Vector3f(), n = new Vector3f(), up = slot ? SLOT_LIGHT : pose.normal().transform(new Vector3f(0, 1, 0)); int full = LightTexture.pack(15, LightTexture.sky(light));
		for (Piece i : t.pieces()) {
			Models.Model m = Models.get(i.model()); if (m == null || !(glass ? m.glass : m.solid)) continue;
			Matrix4f p = i.matrix(), a = new Matrix4f(pose.pose()).mul(p); Matrix3f r = new Matrix3f(pose.normal()).mul(p.normal(new Matrix3f())); boolean mirror = p.determinant3x3() < 0;
			for (int q = 0; q < m.n; q++) {
				if ((m.flags[q] & Models.GLASS) != 0 != glass || top < 1e8F && middle(m, q, p) > top) continue; boolean lit = i.light() > 7 || m.glow[q] > 7, flat = bright || lit || (m.flags[q] & Models.SHADELESS) != 0; if (flat) n.set(up); else r.transform(m.normal[q * 3], m.normal[q * 3 + 1], m.normal[q * 3 + 2], n).normalize(); if (slot && !flat) n.add(SLOT_LIGHT.x * .35F, SLOT_LIGHT.y * .35F, SLOT_LIGHT.z * .35F).normalize();
				int k = m.sprite[q] * 4, tint = m.tint[q], rgb = tint == 0 ? 0xFFFFFF : tint >= 16 ? tint - 16 : tint == 1 ? 0x7CBD6B : 0x48B518;
				for (int j = 0; j < 4; j++) { int c = mirror ? 3 - j : j, o = q * 12 + c * 3; a.transformPosition(m.pos[o], m.pos[o + 1], m.pos[o + 2], v); out.addVertex(v.x, v.y, v.z, 0xFF000000 | rgb, sp[k] + sp[k + 2] * m.uv[q * 8 + c * 2], sp[k + 1] + sp[k + 3] * m.uv[q * 8 + c * 2 + 1], overlay, lit ? full : light, n.x, n.y, n.z); }
			}
		}
	}
}
