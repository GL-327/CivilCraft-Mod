package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import java.util.EnumSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.function.BiConsumer;
import java.util.function.IntFunction;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderGetter;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.biome.FixedBiomeSource;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.dimension.BuiltinDimensionTypes;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.NoiseColumn;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;
import org.jspecify.annotations.Nullable;
import xyz.nucleoid.fantasy.Fantasy;
import xyz.nucleoid.fantasy.RuntimeLevelConfig;
import xyz.nucleoid.fantasy.RuntimeLevelHandle;
import xyz.nucleoid.fantasy.util.TransientChunkGenerator;

/**
 * A world that is thrown away, with flat grass and one set piece on it, made the same way a copy makes its land: column by
 * column as the chunks are asked for. It is for looking at a piece before the copy round it is written. {@code /cca piece}.
 */
public final class PiecePreview {
	private static final int GRASS = 70;
	/** The pieces that can be looked at, by name, each with its middle at 0 0 and its ground at the height given. */
	public static final Map<String, IntFunction<SetPiece>> PIECES = Map.of("colosseum", base -> Colosseum.arena(0, 0, base),
		"clayarmy", base -> ClayArmy.pit(new ClayArmy.Pit(0, 0, 0, base, clay())), "dugpit", base -> new ClayPits.Dug(0, 0, 0, base, clay()).piece(),
		"deepestpit", base -> new ClayPits.Deep(0, 0, 0, base, clay()).piece(),
		"greatfire", base -> BurningCity.city(0, 0, 0, base, new BurningCity.Palette(com.civilcraft.world.copies.Flames.block().defaultBlockState(), Blk.of("bricks"),
			Blk.of("coarse_dirt"), Blk.of("stone"))),
		"meadhall", base -> MeadHall.hall(0, 0, base, new MeadHall.Palette(Blk.of("cc:valhalla_hallstone"), Blk.of("cc:valhalla_shield"), Blk.of("cc:valhalla_turf"),
			Blk.of("cc:valhalla_ash"))),
		"romantown", base -> RomanTown.town(0, 0, base, new RomanTown.Palette(Blk.of("cc:dayb_paving"), Blk.of("cc:dayb_grout"), Blk.of("cc:dayb_loose_tile"), Blk.of("cc:dayb_glaze"))),
		"greathall", base -> GreatLibrary.hall(0, 0, base, new GreatLibrary.Palette(Blk.of("cc:library_ashlar"), Blk.of("cc:library_pigeonhole"),
			Blk.of("cc:library_scrolls"), Blk.of("bookshelf"), Blk.of("cc:library_papyrus"), Blk.of("smooth_quartz"))),
		"machine", base -> new Machine(0, 0, base, cloth()).piece(column -> { }));

	private static Machine.Palette cloth() {
		return new Machine.Palette(Blk.of("cc:flight_vane"), Blk.of("cc:flight_covert"), Blk.of("cc:flight_tip"), whole -> com.civilcraft.world.copies.Rigging.half(whole, false), whole -> com.civilcraft.world.copies.Rigging.half(whole, true),
			com.civilcraft.world.copies.Rigging::wire, com.civilcraft.world.copies.Rigging::rope, com.civilcraft.world.copies.Rigging::grip, com.civilcraft.world.copies.Rigging.blade());
	}

	private static @Nullable RuntimeLevelHandle open;
	private static @Nullable SetPiece shown;

	private PiecePreview() {
	}

	private static ClayArmy.Palette clay() {
		return new ClayArmy.Palette(Blk.of("cc:ranks_loess"), Blk.of("cc:ranks_old_soil"), Blk.of("cc:ranks_rammed"), Blk.of("cc:ranks_slip"), Blk.of("cc:ranks_paving"));
	}

	/** Opens a fresh world with the named piece in it, closing any opened before, and says where to stand to see it. */
	public static @Nullable BlockPos open(MinecraftServer server, String name) {
		IntFunction<SetPiece> make = PIECES.get(name);
		if (make == null) {
			return null;
		}
		close();
		SetPiece piece = make.apply(GRASS);
		Holder<Biome> plains = server.registryAccess().lookupOrThrow(Registries.BIOME).getOrThrow(Biomes.PLAINS);
		RuntimeLevelConfig config = new RuntimeLevelConfig().setDimensionType(BuiltinDimensionTypes.OVERWORLD).setGenerator(new Gen(new FixedBiomeSource(plains), new Flat(piece)))
			.setSeed(0).mirrorOverworldGameState();
		open = Fantasy.get(server).openTemporaryLevel(config);
		shown = piece;
		return new BlockPos(piece.outer().maxX() + 24, piece.surface(piece.outer().maxX() + 24, piece.z, GRASS) + 1, piece.z);
	}

	public static @Nullable ServerLevel level() {
		return open == null ? null : open.asLevel();
	}

	public static void close() {
		if (open != null) {
			Motion.forget(open.asLevel());
			open.delete();
		}
		open = null;
		shown = null;
	}

	/** Lets go of the world when the server stops, which throws a temporary world away by itself. */
	public static void forgetAll() {
		if (open != null) {
			Motion.forget(open.asLevel());
		}
		open = null;
		shown = null;
	}

	/** Shows what moves near whoever is looking. Once a second, with the copies. */
	public static void tick() {
		if (open != null && shown != null) {
			Motion.tick(open.asLevel(), List.of(shown));
		}
	}

	/** Grass on dirt on stone, flat, with the piece laid over it. */
	private static final class Flat extends Land {
		private final List<SetPiece> pieces;
		private final BlockState bed = Blk.of("bedrock"), stone = Blk.of("stone"), dirt = Blk.of("dirt"), grass = Blk.of("grass_block");

		Flat(SetPiece piece) {
			super(0);
			this.pieces = List.of(piece);
		}

		@Override
		public int surface(int x, int z) {
			return pieces.getFirst().surface(x, z, GRASS);
		}

		@Override
		public int biome(int x, int z) {
			return -1;
		}

		@Override
		public void column(Column c) {
			c.set(c.minY, bed);
			c.fill(c.minY + 1, GRASS - 4, stone);
			c.fill(GRASS - 3, GRASS - 1, dirt);
			c.set(GRASS, grass);
		}

		@Override
		public List<SetPiece> pieces() {
			return pieces;
		}
	}

	private static final class Gen extends TransientChunkGenerator {
		private final Land land;
		private final int minY = -64;
		private final int height = 384;

		Gen(FixedBiomeSource biomes, Land land) {
			super(biomes);
			this.land = land;
		}

		@Override
		public CompletableFuture<ChunkAccess> createStructures(HolderGetter.Provider registries, ChunkGeneratorStructureState state, StructureManager structures,
			ChunkAccess chunk, StructureTemplateManager templates, ResourceKey<Level> level) {
			return CompletableFuture.completedFuture(chunk);
		}

		@Override
		public CompletableFuture<ChunkAccess> buildTerrain(ChunkAccess chunk, Blender blender, RandomState random, StructureManager structures,
			WorldGenRegion region, Set<Holder<Biome>> touched) {
			Columns.lay(chunk, land, minY, height);
			EnumSet<Heightmap.Types> types = EnumSet.of(Heightmap.Types.WORLD_SURFACE_WG, Heightmap.Types.OCEAN_FLOOR_WG);
			chunk.getHeightmaps().forEach(entry -> types.add(entry.getKey()));
			Heightmap.primeHeightmaps(chunk, types);
			return CompletableFuture.completedFuture(chunk);
		}

		@Override
		public void applyBiomeDecoration(WorldGenLevel level, ChunkAccess chunk, StructureManager structures) {
		}

		@Override
		public void spawnOriginalMobs(WorldGenRegion region) {
		}

		@Override
		public int getGenDepth() {
			return height;
		}

		@Override
		public int getSeaLevel() {
			return 63;
		}

		@Override
		public int getMinY() {
			return minY;
		}

		@Override
		public NoiseColumn getBaseColumn(int x, int z, LevelHeightAccessor level, RandomState random) {
			BlockState[] blocks = Columns.one(land, x, z, minY, height);
			NoiseColumn column = new NoiseColumn(minY, height);
			for (int i = 0; i < height; i++) {
				if (!blocks[i].getFluidState().isEmpty()) {
					column.setFluid(i, blocks[i]);
				} else if (!blocks[i].isAir()) {
					column.setSolid(i);
				}
			}
			return column;
		}

		@Override
		public void addDebugScreenInfo(BiConsumer<String, String> info, RandomState random, BlockPos pos, net.minecraft.world.level.levelgen.densityfunction.SamplerContext context) {
			info.accept("Set piece", shown == null ? "none" : shown.name);
		}
	}
}
