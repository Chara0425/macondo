package macondo.client.thing;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import macondo.Macondo;
import macondo.thing.Body;
import macondo.thing.ThingBlockEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShapeRenderer;
import net.minecraft.client.renderer.special.SpecialModelRenderers;
import net.minecraft.client.renderer.state.BlockOutlineRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** The furniture pack on the player's screen: how the things look as items, and the thin line round the one looked at. */
public final class PackClient {
	public static void init() { SpecialModelRenderers.ID_MAPPER.put(Macondo.id("thing"), ThingRenderer.Unbaked.CODEC); Reading.init(); }

	private static Body last; private static VoxelShape lines;

	/** Draws the line round the thing itself, turned as it stands, instead of round the block. */
	public static boolean outline(PoseStack p, VertexConsumer v, double x, double y, double z, BlockOutlineRenderState s, int color, float width) {
		Minecraft mc = Minecraft.getInstance(); if (mc.level == null || !(mc.hitResult instanceof BlockHitResult hit) || !hit.getBlockPos().equals(s.pos()) || !(mc.level.getBlockEntity(s.pos()) instanceof ThingBlockEntity e)) return false;
		ThingBlockEntity.Here h = e.at(hit.getLocation(), mc.player != null && !mc.player.getAbilities().mayBuild); if (h == null) return true; Body b = h.body(); BlockPos o = h.host().getBlockPos();
		if (b != last) { VoxelShape q = Shapes.empty(); for (AABB a : b.boxes) q = Shapes.joinUnoptimized(q, Shapes.create(a.move(-b.middleX(), 0, -b.middleZ())), BooleanOp.OR); lines = q.optimize(); last = b; }
		p.pushPose(); p.translate(o.getX() + b.middleX() - x, o.getY() - y, o.getZ() + b.middleZ() - z); p.mulPose(Axis.YP.rotationDegrees(-b.thing.yaw())); ShapeRenderer.renderShape(p, v, lines, 0, 0, 0, color, width); p.popPose(); return true;
	}

	private PackClient() {}
}
