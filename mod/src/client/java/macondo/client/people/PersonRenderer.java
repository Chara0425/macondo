package macondo.client.people;

import com.mojang.blaze3d.vertex.PoseStack;
import macondo.people.Person;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.CameraRenderState;

/** People close by. All of them use the block atlas and the look of blocks, so that a crowd is a single drawing call and nobody can be told from the ones in the terrain. */
final class PersonRenderer extends EntityRenderer<Person, PersonRenderer.State> {
	static final class State extends EntityRenderState { Body body; long time; float scale; }

	PersonRenderer(EntityRendererProvider.Context c) { super(c); shadowRadius = .5F; }

	@Override public State createRenderState() { return new State(); }
	@Override public boolean shouldRender(Person p, Frustum f, double x, double y, double z) { Body b = Crowd.of(p); return b != null && b.shown && super.shouldRender(p, f, x, y, z); }
	@Override protected float getShadowRadius(State s) { return shadowRadius * s.scale; }
	@Override protected boolean shouldShowName(Person p, double d) { return false; }

	@Override public void extractRenderState(Person p, State s, float part) { s.scale = p.look().scale(); super.extractRenderState(p, s, part); s.body = Crowd.of(p); s.time = p.level().getGameTime(); s.body.pose(part, s.time); }

	@Override public void submit(State s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) { c.submitCustomGeometry(ps, RenderTypes.cutoutMovingBlock(), (pose, out) -> s.body.emit(pose, out, s.time)); super.submit(s, ps, c, cam); }
}
