package macondo.thing;

import com.mojang.serialization.MapCodec;
import java.util.ArrayList;
import java.util.List;
import macondo.Clicks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SimpleWaterloggedBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.level.redstone.Orientation;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.EntityCollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jspecify.annotations.Nullable;

/** A cell with things in it. All furniture of the mod is this one block; what stands in it is written in its block entity and drawn into the terrain. */
public class ThingBlock extends BaseEntityBlock implements SimpleWaterloggedBlock {
	public static final MapCodec<ThingBlock> CODEC = simpleCodec(ThingBlock::new);
	public static final IntegerProperty LIGHT = BlockStateProperties.LEVEL;
	public static final BooleanProperty WATERLOGGED = BlockStateProperties.WATERLOGGED;
	/** The whole cell stops a walker, whatever is drawn in it. */
	public static final BooleanProperty SOLID = BooleanProperty.create("solid");

	public ThingBlock(BlockBehaviour.Properties p) { super(p); registerDefaultState(stateDefinition.any().setValue(LIGHT, 0).setValue(WATERLOGGED, false).setValue(SOLID, false)); }

	@Override protected MapCodec<ThingBlock> codec() { return CODEC; }
	@Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(LIGHT, WATERLOGGED, SOLID); }
	@Override public BlockEntity newBlockEntity(BlockPos pos, BlockState s) { return new ThingBlockEntity(pos, s); }
	@Override protected RenderShape getRenderShape(BlockState s) { return RenderShape.MODEL; }
	@Override protected boolean propagatesSkylightDown(BlockState s) { return s.getFluidState().isEmpty(); }
	@Override protected float getShadeBrightness(BlockState s, BlockGetter g, BlockPos pos) { return 1; }
	@Override protected FluidState getFluidState(BlockState s) { return s.getValue(WATERLOGGED) ? Fluids.WATER.getSource(false) : super.getFluidState(s); }

	@Override protected BlockState updateShape(BlockState s, LevelReader l, ScheduledTickAccess t, BlockPos pos, Direction d, BlockPos pos2, BlockState s2, RandomSource r) {
		if (s.getValue(WATERLOGGED)) t.scheduleTick(pos, Fluids.WATER, Fluids.WATER.getTickDelay(l));
		return super.updateShape(s, l, t, pos, d, pos2, s2, r);
	}

	@Override protected void neighborChanged(BlockState s, Level l, BlockPos pos, Block b, @Nullable Orientation o, boolean moved) { super.neighborChanged(s, l, pos, b, o, moved); if (!l.isClientSide() && l.getBlockEntity(pos) instanceof ThingBlockEntity e) e.check(); }

	/** Visitors who may not build see only what answers. */
	@Override protected VoxelShape getShape(BlockState s, BlockGetter g, BlockPos pos, CollisionContext c) {
		if (!(g.getBlockEntity(pos) instanceof ThingBlockEntity e)) return Shapes.block();
		return c instanceof EntityCollisionContext k && k.getEntity() instanceof Player p ? e.pointed(!p.getAbilities().mayBuild) : e.outline();
	}

	@Override protected VoxelShape getCollisionShape(BlockState s, BlockGetter g, BlockPos pos, CollisionContext c) {
		return s.getValue(SOLID) ? Shapes.block() : g.getBlockEntity(pos) instanceof ThingBlockEntity e ? e.hard() : Shapes.empty();
	}

	@Override protected VoxelShape getVisualShape(BlockState s, BlockGetter g, BlockPos pos, CollisionContext c) { return Shapes.empty(); }
	@Override protected VoxelShape getOcclusionShape(BlockState s) { return Shapes.empty(); }

	/** With something to put down in the hand one puts it down, on whatever it may be. */
	@Override protected InteractionResult useItemOn(ItemStack i, BlockState s, Level l, BlockPos pos, Player p, InteractionHand hand, BlockHitResult hit) {
		return i.getItem() instanceof ThingItem ? InteractionResult.PASS : super.useItemOn(i, s, l, pos, p, hand, hit);
	}

	@Override protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos pos, Player p, BlockHitResult hit) {
		if (!(l.getBlockEntity(pos) instanceof ThingBlockEntity e)) return InteractionResult.PASS;
		if (p.isSecondaryUseActive() && p.getAbilities().mayBuild && p.getMainHandItem().isEmpty()) {            // bare hand, sneaking: turn it a little
			ThingBlockEntity.Here h = e.at(hit.getLocation(), false); if (h == null || h.thing().is(Thing.FIXED) || h.thing().pieces().isEmpty()) return InteractionResult.PASS; Thing n = ThingItem.turned(l, h.host().getBlockPos(), h.thing());
			if (n == null) { if (l.isClientSide()) p.displayClientMessage(Component.translatable("macondo.hint.room"), true); return InteractionResult.FAIL; } if (n == h.thing()) return InteractionResult.PASS;
			if (!l.isClientSide()) { h.host().replace(h.thing(), n); l.playSound(null, pos, ThingItem.sound(h.thing()).getHitSound(), SoundSource.BLOCKS, .5F, 1.4F); }
			return InteractionResult.SUCCESS;
		}
		ThingBlockEntity.Here h = e.at(hit.getLocation(), true); if (h == null) return InteractionResult.PASS;
		if ((!h.thing().pieces().isEmpty() || Clicks.after(h.thing().click(), p, hit.getLocation())) && p instanceof ServerPlayer q) Clicks.run(h.thing().click(), q, hit.getLocation());
		return InteractionResult.SUCCESS;
	}

	@Override protected List<ItemStack> getDrops(BlockState s, LootParams.Builder b) {
		List<ItemStack> l = new ArrayList<>();
		if (b.getOptionalParameter(LootContextParams.BLOCK_ENTITY) instanceof ThingBlockEntity e) for (Thing t : e.things()) if (!t.is(Thing.FIXED)) l.add(ThingItem.stackOf(t));
		return l;
	}

	@Override protected ItemStack getCloneItemStack(LevelReader l, BlockPos pos, BlockState s, boolean data) {
		if (!(l.getBlockEntity(pos) instanceof ThingBlockEntity e)) return ItemStack.EMPTY;
		List<ThingBlockEntity.Here> h = e.here().stream().filter(q -> !q.thing().pieces().isEmpty()).toList(); return h.isEmpty() ? ItemStack.EMPTY : ThingItem.stackOf(h.getLast().thing());
	}
}
