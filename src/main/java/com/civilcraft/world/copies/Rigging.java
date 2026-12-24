package com.civilcraft.world.copies;

import com.civilcraft.core.Ids;
import com.civilcraft.vfx.Viewers;
import com.mojang.authlib.GameProfile;
import eu.pb4.polymer.blocks.api.BlockModelType;
import eu.pb4.polymer.blocks.api.PolymerBlockModel;
import eu.pb4.polymer.blocks.api.PolymerBlockResourceUtils;
import eu.pb4.polymer.blocks.api.PolymerTexturedBlock;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.Map;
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
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.sounds.BlockSoundSets;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jspecify.annotations.Nullable;

/**
 * The blocks of F12, The First Flight, that are no cube: wire and rope drawn tight from corner to corner of a block, cloth and sand in half
 * steps, the bar people hold on to and the blades of the propellers for those who cannot be shown them turning. Each borrows a state of a
 * vanilla block and the pack paints it. Bedrock is shown a vanilla block that comes near.
 */
public final class Rigging {
	public static final String WIRE = "flight_wire", ROPE = "flight_rope", GRIP = "flight_grip", BLADE = "flight_blade", WISP = "flight_wisp";
	/** What comes in half steps: the whole block of each is one of the copy's own. */
	public static final String VANE = "flight_vane", COVERT = "flight_covert", TIP = "flight_tip", SAND = "flight_sand", SHAFT = "flight_shaft";

	/** Which way a line runs through a block. Those that climb are named for the side they climb to. */
	public enum Way implements StringRepresentable {
		X, Y, Z, EAST, SOUTH, WEST, NORTH, SOUTH_EAST, SOUTH_WEST, NORTH_WEST, NORTH_EAST;

		/** The way of a step of -1, 0 or 1 along each axis. */
		public static Way of(int dx, int dy, int dz) {
			if (dy == 0) {
				return dx != 0 ? X : Z;
			}
			int x = dx * dy, z = dz * dy;
			if (x == 0 && z == 0) {
				return Y;
			}
			return x == 0 ? z > 0 ? SOUTH : NORTH : z == 0 ? x > 0 ? EAST : WEST : x > 0 ? z > 0 ? SOUTH_EAST : NORTH_EAST : z > 0 ? SOUTH_WEST : NORTH_WEST;
		}

		/** Where it goes as it climbs: along x and along z. */
		public int dx() {
			return switch (this) {
				case X, EAST, SOUTH_EAST, NORTH_EAST -> 1;
				case WEST, SOUTH_WEST, NORTH_WEST -> -1;
				default -> 0;
			};
		}

		public int dz() {
			return switch (this) {
				case Z, SOUTH, SOUTH_EAST, SOUTH_WEST -> 1;
				case NORTH, NORTH_WEST, NORTH_EAST -> -1;
				default -> 0;
			};
		}

		public boolean climbs() {
			return this != X && this != Z;
		}

		/** The way it runs once everything is turned a quarter to the left, seen from above. */
		public Way left() {
			return of(dz(), climbs() ? 1 : 0, -dx());
		}

		/** How many quarters clockwise it is turned from the one its model is drawn for. */
		private int turn() {
			return switch (this) {
				case Z, SOUTH, SOUTH_WEST -> 1;
				case WEST, NORTH_WEST -> 2;
				case NORTH, NORTH_EAST -> 3;
				default -> 0;
			};
		}

		private String model() {
			return switch (this) {
				case X, Z -> "_level";
				case Y -> "_up";
				case EAST, SOUTH, WEST, NORTH -> "";
				default -> "_corner";
			};
		}

		@Override
		public String getSerializedName() {
			return name().toLowerCase(java.util.Locale.ROOT);
		}
	}

	private static final EnumProperty<Way> WAY = EnumProperty.create("way", Way.class);
	private static final Map<String, Block> SLABS = new HashMap<>();
	private static @Nullable Block wire;
	private static @Nullable Block rope;
	private static @Nullable Block grip;
	private static @Nullable Block blade;
	private static @Nullable Block wisp;

	private Rigging() {
	}

	/** Registers the blocks once. */
	public static synchronized void register() {
		if (wire != null) {
			return;
		}
		wire = register(WIRE, properties -> new Line(properties.mapColor(MapColor.METAL).strength(0.6f).sound(BlockSoundSets.CHAIN), WIRE, 1, true, Blocks.IRON_BARS.defaultBlockState()));
		rope = register(ROPE, properties -> new Line(properties.mapColor(MapColor.WOOD).strength(0.6f).sound(BlockSoundSets.WOOL), ROPE, 3, false, Blocks.OAK_FENCE.defaultBlockState()));
		grip = register(GRIP, properties -> new Grip(properties.mapColor(MapColor.WOOD).strength(-1, 3600000).sound(BlockSoundSets.WOOD).noOcclusion().pushReaction(PushReaction.IMMOVEABLE)));
		blade = register(BLADE, properties -> new Blade(properties.mapColor(MapColor.NONE).strength(-1, 3600000).noCollision().noOcclusion().pushReaction(PushReaction.IMMOVEABLE)));
		wisp = register(WISP, properties -> new Wisp(properties.mapColor(MapColor.NONE).strength(0).noCollision().noOcclusion().replaceable().pushReaction(PushReaction.POPPED).sound(BlockSoundSets.SAND)));
		slab(VANE, 0.6f, BlockSoundSets.WOOL, MapColor.QUARTZ, true, Blocks.SMOOTH_QUARTZ_SLAB);
		slab(COVERT, 0.6f, BlockSoundSets.WOOL, MapColor.QUARTZ, true, Blocks.BIRCH_SLAB);
		slab(TIP, 0.6f, BlockSoundSets.WOOL, MapColor.COLOR_GRAY, true, Blocks.ANDESITE_SLAB);
		slab(SAND, 0.5f, BlockSoundSets.SAND, MapColor.SAND, false, Blocks.SMOOTH_STONE_SLAB);
		slab(SHAFT, 0.5f, BlockSoundSets.SAND, MapColor.QUARTZ, false, Blocks.POLISHED_DIORITE_SLAB);
	}

	private static void slab(String whole, float hard, ResourceKey<net.minecraft.world.level.block.sounds.BlockSoundSet> sound, MapColor colour, boolean top, Block plain) {
		SLABS.put(whole, register(whole + "_slab", properties -> new Half(properties.mapColor(colour).strength(hard).sound(sound), whole, top, plain)));
	}

	private static Block register(String name, Function<BlockBehaviour.Properties, Block> make) {
		Identifier id = Ids.of(name);
		if (BuiltInRegistries.BLOCK.containsKey(id)) {
			return BuiltInRegistries.BLOCK.getValue(id);
		}
		return Registry.register(BuiltInRegistries.BLOCK, id, make.apply(BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, id)).noLootTable()));
	}

	/** Thin wire that runs one way through a block. */
	public static BlockState wire(Way way) {
		return wire.defaultBlockState().setValue(WAY, way);
	}

	/** Rope as thick as a wrist, tight. */
	public static BlockState rope(Way way) {
		return rope.defaultBlockState().setValue(WAY, way);
	}

	public static boolean isRope(BlockState state) {
		return rope != null && state.is(rope);
	}

	public static boolean isWire(BlockState state) {
		return wire != null && state.is(wire);
	}

	/** The bar people hold on to while the machine pulls. */
	public static BlockState grip(Direction.Axis axis) {
		return grip.defaultBlockState().setValue(RotatedPillarBlock.AXIS, axis);
	}

	public static boolean isGrip(BlockState state) {
		return grip != null && state.is(grip);
	}

	/** A block of a propeller that stands still. Whoever sees it turning is shown nothing here. */
	public static BlockState blade() {
		return blade.defaultBlockState();
	}

	/** Sand in the air behind the edge of a dune: lines of it that run down the wind, close together or few. */
	public static BlockState wisp(boolean thin) {
		return wisp.defaultBlockState().setValue(Wisp.THIN, thin);
	}

	/** The lower half of a block of {@link #VANE}, {@link #SAND} or another that comes in half steps, or the upper. */
	public static BlockState half(String whole, boolean top) {
		return SLABS.get(whole).defaultBlockState().setValue(SlabBlock.TYPE, top ? SlabType.TOP : SlabType.BOTTOM);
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

	/** A line from one corner of a block to the one across from it, or straight through. Nobody bumps into it. */
	private static final class Line extends Block implements PolymerTexturedBlock {
		private final Map<Way, BlockState> seen = new EnumMap<>(Way.class);
		private final Map<Way, VoxelShape> shapes = new EnumMap<>(Way.class);
		private final BlockState plain;

		Line(Properties properties, String model, int thick, boolean flat, BlockState plain) {
			super(properties.noCollision().noOcclusion().pushReaction(PushReaction.POPPED));
			this.plain = plain;
			registerDefaultState(defaultBlockState().setValue(WAY, Way.EAST));
			for (Way way : Way.values()) {
				seen.put(way, shown(flat ? BlockModelType.TRIPWIRE_FLAT : BlockModelType.TRIPWIRE, model + way.model(), way.turn(), false));
				VoxelShape shape = Shapes.empty();
				for (int i = 0; i < 4; i++) {
					double t = i * 4 + 2, x = way.dx() == 0 ? 8 : way.dx() > 0 ? t : 16 - t, y = way.climbs() ? t : 8, z = way.dz() == 0 ? 8 : way.dz() > 0 ? t : 16 - t, r = 2 + thick / 2.0;
					shape = Shapes.or(shape, Block.box(Math.max(0, x - r), Math.max(0, y - r), Math.max(0, z - r), Math.min(16, x + r), Math.min(16, y + r), Math.min(16, z + r)));
				}
				shapes.put(way, shape);
			}
		}

		@Override
		protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
			builder.add(WAY);
		}

		@Override
		protected BlockState rotate(BlockState state, Rotation rotation) {
			Way way = state.getValue(WAY);
			for (int i = Math.floorMod(4 - rotation.ordinal(), 4); i > 0; i--) {
				way = way.left();
			}
			return state.setValue(WAY, way);
		}

		@Override
		protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
			return shapes.get(state.getValue(WAY));
		}

		@Override
		protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
			return Shapes.empty();
		}

		@Override
		protected boolean propagatesSkylightDown(BlockState state) {
			return true;
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			return plain(context) ? plain : seen.get(state.getValue(WAY));
		}

		@Override
		public BlockState getPolymerBreakEventBlockState(BlockState state, PacketContext context) {
			return plain;
		}
	}

	/** Half a block of cloth or sand. */
	private static final class Half extends SlabBlock implements PolymerTexturedBlock {
		private final BlockState low, whole;
		private final @Nullable BlockState high;
		private final Block plain;

		Half(Properties properties, String name, boolean top, Block plain) {
			super(properties);
			this.plain = plain;
			// Half the sand of a whole beach is this one, so it takes the roomier of the two kinds that are half a block high.
			this.low = shown(top ? BlockModelType.SLAB_BOTTOM : BlockModelType.SCULK_SENSOR, name + "_slab", 0, false);
			this.high = top ? shown(BlockModelType.SLAB_TOP, name + "_slab_top", 0, false) : null;
			this.whole = shown(BlockModelType.FULL_BLOCK, name, 0, false);
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			SlabType type = state.getValue(TYPE);
			if (plain(context) || type == SlabType.TOP && high == null) {
				return plain.withPropertiesOf(state);
			}
			return type == SlabType.BOTTOM ? low : type == SlabType.TOP ? high : whole;
		}

		@Override
		public BlockState getPolymerBreakEventBlockState(BlockState state, PacketContext context) {
			return plain(context) ? plain.defaultBlockState() : whole;
		}
	}

	/** A round bar with rope wound on it. */
	private static final class Grip extends RotatedPillarBlock implements PolymerTexturedBlock {
		private static final VoxelShape X = Block.box(0, 6, 6, 16, 10, 10), Z = Block.box(6, 6, 0, 10, 10, 16), Y = Block.box(6, 0, 6, 10, 16, 10);
		private final BlockState x = shown(BlockModelType.LIGHTNING_ROD_X, GRIP, 0, false), z = shown(BlockModelType.LIGHTNING_ROD_Z, GRIP, 1, false), y = shown(BlockModelType.LIGHTNING_ROD_Y, GRIP + "_up", 0, false);

		Grip(Properties properties) {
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
		protected boolean propagatesSkylightDown(BlockState state) {
			return true;
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			if (plain(context)) {
				return Blocks.STRIPPED_SPRUCE_LOG.defaultBlockState().setValue(AXIS, state.getValue(AXIS));
			}
			return switch (state.getValue(AXIS)) {
				case X -> x;
				case Z -> z;
				default -> y;
			};
		}

		@Override
		public BlockState getPolymerBreakEventBlockState(BlockState state, PacketContext context) {
			return Blocks.STRIPPED_SPRUCE_LOG.defaultBlockState();
		}
	}

	/** Lines of sand that hang in the air. There is nothing to them. */
	private static final class Wisp extends Block implements PolymerTexturedBlock {
		private static final BooleanProperty THIN = BooleanProperty.create("thin");
		private static final VoxelShape SHAPE = Block.box(0, 4, 0, 16, 12, 16);
		private final BlockState close = shown(BlockModelType.TRIPWIRE, WISP, 0, false), few = shown(BlockModelType.TRIPWIRE, WISP + "_thin", 0, false);

		Wisp(Properties properties) {
			super(properties);
			registerDefaultState(defaultBlockState().setValue(THIN, false));
		}

		@Override
		protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
			builder.add(THIN);
		}

		@Override
		protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
			return SHAPE;
		}

		@Override
		protected boolean propagatesSkylightDown(BlockState state) {
			return true;
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			return plain(context) ? Blocks.AIR.defaultBlockState() : state.getValue(THIN) ? few : close;
		}

		@Override
		public BlockState getPolymerBreakEventBlockState(BlockState state, PacketContext context) {
			return Blocks.SANDSTONE.defaultBlockState();
		}
	}

	private static final class Blade extends Block implements PolymerTexturedBlock {
		Blade(Properties properties) {
			super(properties);
		}

		@Override
		protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
			return Shapes.empty();
		}

		@Override
		protected boolean propagatesSkylightDown(BlockState state) {
			return true;
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			return plain(context) ? Blocks.SPRUCE_PLANKS.defaultBlockState() : Blocks.AIR.defaultBlockState();
		}

		@Override
		public BlockState getPolymerBreakEventBlockState(BlockState state, PacketContext context) {
			return Blocks.SPRUCE_PLANKS.defaultBlockState();
		}
	}
}
