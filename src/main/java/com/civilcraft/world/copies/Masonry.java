package com.civilcraft.world.copies;

import com.civilcraft.core.Ids;
import com.civilcraft.vfx.Viewers;
import com.mojang.authlib.GameProfile;
import eu.pb4.polymer.blocks.api.BlockModelType;
import eu.pb4.polymer.blocks.api.PolymerBlockModel;
import eu.pb4.polymer.blocks.api.PolymerBlockResourceUtils;
import eu.pb4.polymer.blocks.api.PolymerTexturedBlock;
import java.util.function.Function;
import net.fabricmc.fabric.api.networking.v1.context.PacketContext;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.sounds.BlockSoundSets;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.block.state.properties.StairsShape;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jspecify.annotations.Nullable;

/**
 * The blocks of F11, The Great Pyramid, that are no cube: the casing cut to a slope, rope laid out on the ground and the level that the
 * whole copy was made from. Each borrows a state of a vanilla block of the same shape and the pack paints it. Bedrock is shown a vanilla
 * block that comes near.
 */
public final class Masonry {
	public static final String STAIR = "pyramid_casing_stairs", ROPE = "pyramid_rope", LEVEL = "pyramid_level";

	private static @Nullable Block stair;
	private static @Nullable Block rope;
	private static @Nullable Block level;

	private Masonry() {
	}

	/** Registers the blocks once. */
	public static synchronized void register() {
		if (stair != null) {
			return;
		}
		stair = register(STAIR, properties -> new CasingStairs(properties.mapColor(MapColor.QUARTZ).strength(1.8f, 6).sound(BlockSoundSets.CALCITE)));
		rope = register(ROPE, properties -> new Rope(properties.mapColor(MapColor.WOOD).strength(0.3f).sound(BlockSoundSets.WOOL).noCollision().noOcclusion().pushReaction(PushReaction.POPPED)));
		level = register(LEVEL, properties -> new Level(properties.mapColor(MapColor.WOOD).strength(-1, 3600000).sound(BlockSoundSets.WOOD).noOcclusion().pushReaction(PushReaction.IMMOVEABLE)));
	}

	private static Block register(String name, Function<BlockBehaviour.Properties, Block> make) {
		Identifier id = Ids.of(name);
		if (BuiltInRegistries.BLOCK.containsKey(id)) {
			return BuiltInRegistries.BLOCK.getValue(id);
		}
		return Registry.register(BuiltInRegistries.BLOCK, id, make.apply(BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, id)).noLootTable()));
	}

	public static BlockState stair() {
		return stair.defaultBlockState();
	}

	/** Rope along an axis, lying on the ground. */
	public static BlockState rope(Direction.Axis axis) {
		return rope.defaultBlockState().setValue(RotatedPillarBlock.AXIS, axis);
	}

	public static boolean isRope(BlockState state) {
		return rope != null && state.is(rope);
	}

	/** The one level. Its line and its bob are no part of it, since they never keep still. */
	public static BlockState level() {
		return level.defaultBlockState();
	}

	public static boolean isLevel(BlockState state) {
		return level != null && state.is(level);
	}

	private static BlockState shown(BlockModelType type, String model, int turn, boolean lock) {
		BlockState state = PolymerBlockResourceUtils.requestBlock(type, PolymerBlockModel.of(Ids.of("block/" + model), 0, Math.floorMod(turn, 4) * 90, lock));
		if (state == null) {
			throw new IllegalStateException("No block state is left to show " + model);
		}
		return state;
	}

	/** Whether a packet is for somebody on Bedrock. */
	private static boolean plain(@Nullable PacketContext context) {
		if (context == null) {
			return false;
		}
		GameProfile profile = context.get(PacketContext.GAME_PROFILE);
		MinecraftServer server = context.get(PacketContext.SERVER_INSTANCE);
		ServerPlayer viewer = profile == null || server == null ? null : server.getPlayerList().getPlayer(profile.id());
		return viewer != null && Viewers.bedrock(viewer);
	}

	/** Casing stone with the slope of the pyramid on it. Only the way up it is painted, since nobody ever laid one upside down. */
	private static final class CasingStairs extends StairBlock implements PolymerTexturedBlock {
		private final BlockState[][] seen = new BlockState[4][StairsShape.values().length];

		CasingStairs(Properties properties) {
			super(Blocks.QUARTZ_BLOCK.defaultBlockState(), properties);
			for (Direction way : Direction.Plane.HORIZONTAL) {
				// The drawn model goes up to the east, and each quarter turn clockwise is one more.
				int turn = way.get2DDataValue() + 1;
				for (StairsShape shape : StairsShape.values()) {
					boolean left = shape == StairsShape.OUTER_LEFT || shape == StairsShape.INNER_LEFT;
					String model = STAIR + (shape == StairsShape.STRAIGHT ? "" : shape == StairsShape.OUTER_LEFT || shape == StairsShape.OUTER_RIGHT ? "_outer" : "_inner");
					seen[way.get2DDataValue()][shape.ordinal()] = shown(BlockModelType.valueOf("STAIRS_" + way.name() + "_BOTTOM_" + shape.name()), model, left ? turn - 1 : turn, true);
				}
			}
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			return state.getValue(HALF) == Half.TOP || plain(context) ? Blocks.SMOOTH_QUARTZ_STAIRS.withPropertiesOf(state) : seen[state.getValue(FACING).get2DDataValue()][state.getValue(SHAPE).ordinal()];
		}

		@Override
		public BlockState getPolymerBreakEventBlockState(BlockState state, PacketContext context) {
			return Blocks.SMOOTH_QUARTZ.defaultBlockState();
		}
	}

	/** Three strands of flax as thick as an arm. It lies where it was laid out and nobody trips over it. */
	private static final class Rope extends RotatedPillarBlock implements PolymerTexturedBlock {
		private static final VoxelShape X = Block.box(0, 0, 6, 16, 3, 10), Z = Block.box(6, 0, 0, 10, 3, 16), Y = Block.box(6, 0, 6, 10, 16, 10);
		private final BlockState x = shown(BlockModelType.TRIPWIRE_FLAT, ROPE, 0, false), z = shown(BlockModelType.TRIPWIRE_FLAT, ROPE, 1, false), y = shown(BlockModelType.TRIPWIRE, ROPE + "_up", 0, false);

		Rope(Properties properties) {
			super(properties);
		}

		@Override
		protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
			return switch (state.getValue(AXIS)) {
				case X -> X;
				case Z -> Z;
				default -> Y;
			};
		}

		@Override
		protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
			return Shapes.empty();
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			if (plain(context)) {
				return Blocks.IRON_CHAIN.defaultBlockState().setValue(AXIS, state.getValue(AXIS));
			}
			return switch (state.getValue(AXIS)) {
				case X -> x;
				case Z -> z;
				default -> y;
			};
		}

		@Override
		public BlockState getPolymerBreakEventBlockState(BlockState state, PacketContext context) {
			return Blocks.WOOL.brown().defaultBlockState();
		}
	}

	private static final class Level extends Block implements PolymerTexturedBlock {
		private final BlockState seen = shown(BlockModelType.LEAVES, LEVEL, 0, false);

		Level(Properties properties) {
			super(properties);
		}

		@Override
		protected boolean propagatesSkylightDown(BlockState state) {
			return true;
		}

		@Override
		protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) {
			return 1;
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			return plain(context) ? Blocks.OAK_FENCE.defaultBlockState() : seen;
		}

		@Override
		public BlockState getPolymerBreakEventBlockState(BlockState state, PacketContext context) {
			return Blocks.STRIPPED_OAK_LOG.defaultBlockState();
		}
	}
}
