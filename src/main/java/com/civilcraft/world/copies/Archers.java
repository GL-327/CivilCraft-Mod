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
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.sounds.BlockSoundSets;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import org.jspecify.annotations.Nullable;

/**
 * The clay archers of E11, The Terracotta Army. Nothing of them is an entity. A figure is a few dozen solid blocks that never tick,
 * three wide, three deep and six high. A client is shown a drawn model for three of them, the legs, the body and the head, and a
 * barrier for the rest, so ten thousand of them cost what ten thousand rocks do. The models borrow the states of leaves, because
 * light passes those and they never hide what is behind them. Bedrock has no such models, so there he is stacked out of terracotta.
 *
 * <p>Directions are counted in sixteenths of a circle, clockwise from west, which is the way the whole army faces.
 */
public final class Archers {
	public static final String FIGURE = "ranks_archer";
	public static final String HEAD = "ranks_archer_head";
	public static final String BOOKEND = "ranks_bookend";
	/** How high a figure is in blocks, without the knot of hair, and the layer its head is in. */
	public static final int HEIGHT = 6;
	public static final int HEAD_LAYER = 5;
	/** How many ways a head can look. */
	public static final int WAYS = 16;
	public static final IntegerProperty TURN = IntegerProperty.create("turn", 0, WAYS - 1);
	private static final IntegerProperty QUARTER = IntegerProperty.create("quarter", 0, 3);
	private static final IntegerProperty LAYER = IntegerProperty.create("layer", 0, HEIGHT - 1);
	private static final EnumProperty<Part> PART = EnumProperty.create("part", Part.class);
	/** What of each layer he fills, from the ground up: his front row, his middle and his back, each from his right to his left. */
	private static final String[] FILLS = {"#########", ".########", "##.###.#.", "######...", "...###...", "....#...."};

	private static @Nullable Block figure;
	private static @Nullable Block head;
	private static @Nullable Block bookend;

	private enum Part implements StringRepresentable {
		SOLID, LEGS, BODY;

		@Override
		public String getSerializedName() {
			return name().toLowerCase(java.util.Locale.ROOT);
		}
	}

	private Archers() {
	}

	/** Registers the blocks once. */
	public static synchronized void register() {
		if (figure != null) {
			return;
		}
		figure = register(FIGURE, Figure::new);
		head = register(HEAD, Head::new);
		bookend = register(BOOKEND, Bookend::new);
	}

	private static Block register(String name, Function<BlockBehaviour.Properties, Block> make) {
		Identifier id = Ids.of(name);
		if (BuiltInRegistries.BLOCK.containsKey(id)) {
			return BuiltInRegistries.BLOCK.getValue(id);
		}
		return Registry.register(BuiltInRegistries.BLOCK, id, make.apply(BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, id))
			.mapColor(MapColor.TERRACOTTA_RED).strength(1.2f, 3600000).sound(BlockSoundSets.DECORATED_POT).noOcclusion().pushReaction(PushReaction.IMMOVEABLE).noLootTable()));
	}

	// a figure

	/**
	 * The block of a figure in the column {@code dx, dz} from its middle, {@code layer} blocks over the ground, or null where there is
	 * none of him. {@code quarter} is how many quarters he is turned clockwise from west.
	 */
	public static @Nullable BlockState cell(int dx, int layer, int dz, int quarter) {
		if (layer < 0 || layer >= HEIGHT || Math.abs(dx) > 1 || Math.abs(dz) > 1) {
			return null;
		}
		// Turned back to where the column would be if he faced west: x runs from his front to his back, z from his right to his left.
		int x = dx, z = dz;
		for (int i = 0; i < (quarter & 3); i++) {
			int old = x;
			x = z;
			z = -old;
		}
		if (FILLS[layer].charAt((x + 1) * 3 + z + 1) != '#') {
			return null;
		}
		if (dx == 0 && dz == 0) {
			if (layer == HEAD_LAYER) {
				return head(quarter * WAYS / 4);
			}
			if (layer == 1 || layer == 3) {
				return figure.defaultBlockState().setValue(PART, layer == 1 ? Part.LEGS : Part.BODY).setValue(QUARTER, quarter & 3).setValue(LAYER, layer);
			}
		}
		return figure.defaultBlockState().setValue(PART, Part.SOLID).setValue(LAYER, layer);
	}

	/** A block of him with nothing drawn on it: a client sees nothing there and cannot walk through it. */
	public static BlockState solid(int layer) {
		return figure.defaultBlockState().setValue(LAYER, Math.clamp(layer, 0, HEIGHT - 1));
	}

	/** A head looking one of {@link #WAYS} ways. */
	public static BlockState head(int way) {
		return head.defaultBlockState().setValue(TURN, Math.floorMod(way, WAYS));
	}

	/** Which of the {@link #WAYS} ways a head was made to look. */
	public static int turn(BlockState state) {
		return isHead(state) ? state.getValue(TURN) : 0;
	}

	/** The one figure that is the right size for a shelf. */
	public static BlockState bookend(int quarter) {
		return bookend.defaultBlockState().setValue(QUARTER, quarter & 3);
	}

	public static boolean isHead(BlockState state) {
		return head != null && state.is(head);
	}

	/** Whether a block is part of a figure as big as a house, and not the small one. */
	public static boolean is(BlockState state) {
		return figure != null && (state.is(figure) || state.is(head));
	}

	public static boolean isBookend(BlockState state) {
		return bookend != null && state.is(bookend);
	}

	/** Whether a block has the legs of a figure, which every whole one has once. */
	public static boolean isLegs(BlockState state) {
		return figure != null && state.is(figure) && state.getValue(PART) == Part.LEGS;
	}

	/**
	 * Where the figure a block belongs to kneels: the middle of its lowest layer. {@code state} is what stood at {@code at}, which may
	 * be gone by now. Null when his legs are gone too.
	 */
	public static @Nullable BlockPos foot(BlockGetter level, BlockPos at, BlockState state) {
		if (!is(state)) {
			return null;
		}
		if (state.is(figure) && state.getValue(PART) == Part.LEGS) {
			return at.below();
		}
		int layer = state.is(figure) ? state.getValue(LAYER) : HEAD_LAYER;
		for (int dx = -1; dx <= 1; dx++) {
			for (int dz = -1; dz <= 1; dz++) {
				BlockState legs = level.getBlockState(at.offset(dx, 1 - layer, dz));
				if (legs.is(figure) && legs.getValue(PART) == Part.LEGS) {
					return at.offset(dx, -layer, dz);
				}
			}
		}
		return null;
	}

	/** How many quarters the figure kneeling at {@code foot} is turned from west. */
	public static int quarter(BlockGetter level, BlockPos foot) {
		BlockState legs = level.getBlockState(foot.above());
		return legs.is(figure) && legs.hasProperty(QUARTER) ? legs.getValue(QUARTER) : 0;
	}

	/** The way from one place to another, in sixteenths of a circle clockwise from west. */
	public static int way(double fromX, double fromZ, double toX, double toZ) {
		return Math.floorMod((int) Math.round(degrees(fromX, fromZ, toX, toZ) / 360.0 * WAYS), WAYS);
	}

	/** The same in degrees, from 0 to 360. */
	public static double degrees(double fromX, double fromZ, double toX, double toZ) {
		double angle = Math.toDegrees(Math.atan2(fromZ - toZ, fromX - toX));
		return angle < 0 ? angle + 360 : angle;
	}

	// what a client is shown

	private static BlockState shown(String model, int quarter) {
		BlockState state = PolymerBlockResourceUtils.requestBlock(BlockModelType.LEAVES, PolymerBlockModel.of(Ids.of("block/" + model), 0, (quarter & 3) * 90));
		if (state == null) {
			throw new IllegalStateException("No block state is left to show " + model);
		}
		return state;
	}

	private static BlockState[] quarters(String model) {
		BlockState[] out = new BlockState[4];
		for (int i = 0; i < 4; i++) {
			out[i] = shown(model, i);
		}
		return out;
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

	/** His colours from the ground up, for clients without the models and for the dust when he breaks. */
	public static BlockState clay(int layer) {
		return switch (layer) {
			case 0 -> Blocks.DYED_TERRACOTTA.purple().defaultBlockState();
			case 1 -> Blocks.DYED_TERRACOTTA.green().defaultBlockState();
			case 2, 3 -> Blocks.DYED_TERRACOTTA.black().defaultBlockState();
			case 4 -> Blocks.DYED_TERRACOTTA.red().defaultBlockState();
			default -> Blocks.TERRACOTTA.defaultBlockState();
		};
	}

	/** Everything the three blocks have in common: light goes through them and Polymer decides what is seen. */
	private abstract static class Clay extends Block implements PolymerTexturedBlock {
		Clay(Properties properties) {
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

		abstract int layer(BlockState state);

		@Override
		public BlockState getPolymerBreakEventBlockState(BlockState state, PacketContext context) {
			return clay(layer(state));
		}
	}

	private static final class Figure extends Clay {
		private final BlockState[] legs = quarters(FIGURE);
		private final BlockState[] body = quarters(FIGURE + "_body");

		Figure(Properties properties) {
			super(properties);
			registerDefaultState(stateDefinition.any().setValue(PART, Part.SOLID).setValue(QUARTER, 0).setValue(LAYER, 0));
		}

		@Override
		protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
			builder.add(PART, QUARTER, LAYER);
		}

		@Override
		protected BlockState rotate(BlockState state, Rotation rotation) {
			return state.setValue(QUARTER, state.getValue(QUARTER) + rotation.ordinal() & 3);
		}

		@Override
		int layer(BlockState state) {
			return state.getValue(LAYER);
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			if (plain(context)) {
				return clay(layer(state));
			}
			return switch (state.getValue(PART)) {
				case SOLID -> Blocks.BARRIER.defaultBlockState();
				case LEGS -> legs[state.getValue(QUARTER)];
				case BODY -> body[state.getValue(QUARTER)];
			};
		}
	}

	private static final class Head extends Clay {
		private final BlockState[] ways = new BlockState[WAYS];

		Head(Properties properties) {
			super(properties);
			registerDefaultState(stateDefinition.any().setValue(TURN, 0));
			// Four drawn turns, and the game turns each of those by quarters.
			for (int way = 0; way < WAYS; way++) {
				ways[way] = shown(HEAD + (way % 4 == 0 ? "" : "_" + way % 4), way / 4);
			}
		}

		@Override
		protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
			builder.add(TURN);
		}

		@Override
		protected BlockState rotate(BlockState state, Rotation rotation) {
			return state.setValue(TURN, Math.floorMod(state.getValue(TURN) + rotation.ordinal() * WAYS / 4, WAYS));
		}

		@Override
		int layer(BlockState state) {
			return HEAD_LAYER;
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			return plain(context) ? clay(HEAD_LAYER) : ways[state.getValue(TURN)];
		}
	}

	private static final class Bookend extends Clay {
		private final BlockState[] shown = quarters(BOOKEND);

		Bookend(Properties properties) {
			super(properties);
			registerDefaultState(stateDefinition.any().setValue(QUARTER, 0));
		}

		@Override
		protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
			builder.add(QUARTER);
		}

		@Override
		protected BlockState rotate(BlockState state, Rotation rotation) {
			return state.setValue(QUARTER, state.getValue(QUARTER) + rotation.ordinal() & 3);
		}

		@Override
		int layer(BlockState state) {
			return 4;
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			return plain(context) ? Blocks.GLAZED_TERRACOTTA.red().defaultBlockState() : shown[state.getValue(QUARTER)];
		}
	}
}
