package macondo.launcher;

import java.util.function.Predicate;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.model.loading.v1.ModelLoadingPlugin;
import net.fabricmc.fabric.api.client.model.loading.v1.wrapper.WrapperBlockStateModel;
import net.fabricmc.fabric.api.renderer.v1.mesh.MutableQuadView;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.minecraft.client.renderer.block.model.BlockStateModel;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.Material;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import net.minecraft.util.ARGB;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SnowyDirtBlock;
import net.minecraft.world.level.block.state.BlockState;

/** Two things the map was built with and that OptiFine does by itself: a step in the grass is green down to the grass below it, and trodden earth lies a little darker than what stands beside it. */
public final class Meadow implements ClientModInitializer {
	/** How bright trodden earth is there, measured in the same pictures of both. */
	private static final int TRODDEN = 0xFFA8A8A8;

	@Override public void onInitializeClient() {
		Zoom.init();
		ModelLoadingPlugin.register(p -> p.modifyBlockModelAfterBake().register((m, c) -> {
			BlockState s = c.state();
			if (s.is(Blocks.DIRT_PATH)) return new Path(m);
			return s.is(Blocks.GRASS_BLOCK) && !s.getValue(SnowyDirtBlock.SNOWY) ? new Grass(m, c.baker().sprites().get(new Material(TextureAtlas.LOCATION_BLOCKS, Identifier.withDefaultNamespace("block/grass_block_top")), () -> "macondo_launcher:meadow")) : m;
		}));
	}

	private static final class Grass extends WrapperBlockStateModel {
		private final TextureAtlasSprite top;
		Grass(BlockStateModel m, TextureAtlasSprite t) { super(m); top = t; }

		@Override public void emitQuads(QuadEmitter e, BlockAndTintGetter l, BlockPos p, BlockState s, RandomSource r, Predicate<Direction> hidden) {
			e.pushTransform(q -> {
				Direction d = q.lightFace(); if (d.getAxis().isVertical() || !l.getBlockState(p.relative(d).below()).is(Blocks.GRASS_BLOCK)) return true;
				if (q.tintIndex() >= 0) return false;                                       // the fringe over the earth
				q.spriteBake(top, MutableQuadView.BAKE_LOCK_UV); q.tintIndex(0); return true;
			});
			super.emitQuads(e, l, p, s, r, hidden); e.popTransform();
		}
		@Override public Object createGeometryKey(BlockAndTintGetter l, BlockPos p, BlockState s, RandomSource r) { return null; }
	}

	private static final class Path extends WrapperBlockStateModel {
		Path(BlockStateModel m) { super(m); }

		@Override public void emitQuads(QuadEmitter e, BlockAndTintGetter l, BlockPos p, BlockState s, RandomSource r, Predicate<Direction> hidden) {
			e.pushTransform(q -> { if (q.lightFace() == Direction.UP) for (int i = 0; i < 4; i++) q.color(i, ARGB.multiply(q.color(i), TRODDEN)); return true; });
			super.emitQuads(e, l, p, s, r, hidden); e.popTransform();
		}
		@Override public Object createGeometryKey(BlockAndTintGetter l, BlockPos p, BlockState s, RandomSource r) { return null; }
	}
}
