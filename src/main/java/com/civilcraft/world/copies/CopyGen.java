package com.civilcraft.world.copies;

import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.copies.land.Rooms;
import com.civilcraft.world.copies.piece.SetPiece;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderGetter;
import net.minecraft.core.SectionPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.ai.village.poi.PoiType;
import net.minecraft.world.entity.ai.village.poi.PoiTypes;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.biome.NoiseBiomeResolver;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.VegetationBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseColumn;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;
import xyz.nucleoid.fantasy.util.TransientChunkGenerator;

/**
 * Makes the chunks of one copy. Its {@link Land} lays the ground column by column, either from nothing or over the original
 * world's, then ore goes in, then what grows on it and last the structures, so nothing grows through a roof.
 */
final class CopyGen extends TransientChunkGenerator {
	private final Copy copy;
	private final Land land;
	private final NoiseBasedChunkGenerator original;
	/** The server world's own noise. The one the game hands over is blank for a generator it does not know. */
	private final RandomState noise;
	private final int minY;
	private final int height;
	private final long seed;
	private final CopySites sites;
	private final Set<Block> rock = new HashSet<>();

	CopyGen(Copy copy, Land land, BiomeSource biomes, NoiseBasedChunkGenerator original, RandomState noise, int minY, int height, long seed,
		CopySites sites) {
		super(biomes);
		this.copy = copy;
		this.land = land;
		this.original = original;
		this.noise = noise;
		this.minY = minY;
		this.height = height;
		this.seed = seed;
		this.sites = sites;
		land.stands(sites);
		copy.rock().forEach(id -> rock.add(Blk.of(id).getBlock()));
	}

	Land land() {
		return land;
	}

	CopySites sites() {
		return sites;
	}

	/** Reads the original world's ground for a copy that is made from it. */
	static Ground ground(NoiseBasedChunkGenerator original, RandomState random, boolean mirrored) {
		int flip = mirrored ? -1 : 1;
		LevelHeightAccessor world = LevelHeightAccessor.create(original.getMinY(), original.getGenDepth());
		return new Ground() {
			@Override
			public int height(int x, int z) {
				return original.getFirstOccupiedHeight(x * flip, z, Heightmap.Types.OCEAN_FLOOR_WG, world, random);
			}

			@Override
			public void column(int x, int z, Column into) {
				NoiseColumn column = original.getBaseColumn(x * flip, z, world, random);
				for (int y = world.getMinY(); y <= world.getMaxY(); y++) {
					BlockState block = column.getBlock(y);
					// The sample says nothing at all about the height where there is only air.
					into.set(y, block == null ? Blk.of("air") : block);
				}
			}
		};
	}

	@Override
	public CompletableFuture<ChunkAccess> createBiomes(NoiseBiomeResolver resolver, RandomState random, ChunkAccess chunk) {
		return land.echo() ? original.createBiomes(resolver, noise, chunk) : super.createBiomes(resolver, noise, chunk);
	}

	@Override
	public CompletableFuture<ChunkAccess> createStructures(HolderGetter.Provider registries, ChunkGeneratorStructureState state, StructureManager structures,
		ChunkAccess chunk, StructureTemplateManager templates, ResourceKey<Level> level) {
		return copy.originalStructures() ? super.createStructures(registries, state, structures, chunk, templates, level) : CompletableFuture.completedFuture(chunk);
	}

	@Override
	public CompletableFuture<ChunkAccess> buildTerrain(ChunkAccess chunk, Blender blender, RandomState random, StructureManager structures,
		WorldGenRegion region, Set<Holder<Biome>> touched) {
		if (land.echo()) {
			return original.buildTerrain(chunk, blender, noise, structures, region, touched).thenApply(this::lay);
		}
		return CompletableFuture.completedFuture(lay(chunk));
	}

	private ChunkAccess lay(ChunkAccess chunk) {
		Columns.lay(chunk, land, minY, height, sites.banks(chunk.getPos()));
		EnumSet<Heightmap.Types> types = EnumSet.of(Heightmap.Types.WORLD_SURFACE_WG, Heightmap.Types.OCEAN_FLOOR_WG);
		chunk.getHeightmaps().forEach(entry -> types.add(entry.getKey()));
		Heightmap.primeHeightmaps(chunk, types);
		return chunk;
	}

	@Override
	public void applyBiomeDecoration(WorldGenLevel level, ChunkAccess chunk, StructureManager structures) {
		announce(level, chunk);
		ChunkPos pos = chunk.getPos();
		Dresser.Taken taken = sites.taken(pos);
		if (land.original()) {
			Rooms.keep(taken, () -> original.applyBiomeDecoration(level, chunk, structures));
		}
		RandomSource random = RandomSource.create(Noise.hash(seed, pos.x(), pos.z(), 41));
		ores(level, pos, random);
		Rooms.keep(taken, () -> land.dress(new Dresser(level, land, random, pos.getMinBlockX(), pos.getMinBlockZ(), taken)));
		sites.build(level, pos);
	}

	/**
	 * The columns of a land go straight into a chunk's sections, which nobody is told about. A bell, a lectern or a lightning rod among them has
	 * to be known to the game before something is built over it, and a villager could not find it either.
	 */
	private static void announce(WorldGenLevel level, ChunkAccess chunk) {
		Map<BlockPos, Holder<PoiType>> found = new HashMap<>();
		LevelChunkSection[] sections = chunk.getSections();
		for (int i = 0; i < sections.length; i++) {
			if (sections[i].hasOnlyAir() || !sections[i].maybeHas(PoiTypes::hasPoi)) {
				continue;
			}
			BlockPos low = new BlockPos(chunk.getPos().getMinBlockX(), SectionPos.sectionToBlockCoord(chunk.getSectionYFromSectionIndex(i)), chunk.getPos().getMinBlockZ());
			for (int cell = 0; cell < 4096; cell++) {
				int x = cell & 15, y = cell >> 8, z = cell >> 4 & 15;
				PoiTypes.forState(sections[i].getBlockState(x, y, z)).ifPresent(type -> found.put(low.offset(x, y, z), type));
			}
		}
		if (!found.isEmpty()) {
			ServerLevel world = level.getLevel();
			// In the same queue as what the game itself says about a block that changes, and before it.
			world.getServer().execute(() -> found.forEach((pos, type) -> {
				if (world.getPoiManager().getType(pos).isEmpty()) {
					world.getPoiManager().add(pos, type);
				}
			}));
		}
	}

	/** Each vein is a short walk that turns plain rock into ore. */
	private void ores(WorldGenLevel level, ChunkPos pos, RandomSource random) {
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		// No ore grows in a set piece's stone.
		List<SetPiece> pieces = land.pieces().stream().filter(piece -> piece.outer().meets(pos.getMinBlockX(), pos.getMinBlockZ(), pos.getMaxBlockX(), pos.getMaxBlockZ())).toList();
		for (Copy.Ore ore : copy.ores()) {
			BlockState state = Blk.of("cc:" + ore.blockId());
			int low = Math.max(minY + 1, ore.minY()), high = Math.min(minY + height - 2, ore.maxY());
			int veins = (int) ore.veins() + (random.nextDouble() < ore.veins() % 1 ? 1 : 0);
			for (int i = 0; i < veins; i++) {
				int x = pos.getMinBlockX() + 1 + random.nextInt(14), z = pos.getMinBlockZ() + 1 + random.nextInt(14);
				// A land may stand far above or below the original's, so a vein that starts in the open drops to the ground.
				int y = Math.min(low + random.nextInt(high - low + 1), level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z) - 2);
				for (int step = 0; step < ore.size() * 2; step++) {
					if (y > minY && !(level.getBlockState(at.set(x, y + 1, z)).getBlock() instanceof VegetationBlock) && rock.contains(level.getBlockState(at.set(x, y, z)).getBlock()) && (pieces.isEmpty() || !SetPiece.anyCovers(pieces, x, z))) {
						level.setBlock(at, state, Block.UPDATE_CLIENTS);
					}
					switch (random.nextInt(3)) {
						case 0 -> x = Math.clamp(x + random.nextInt(3) - 1, pos.getMinBlockX(), pos.getMaxBlockX());
						case 1 -> y = Math.clamp(y + random.nextInt(3) - 1, low, high);
						default -> z = Math.clamp(z + random.nextInt(3) - 1, pos.getMinBlockZ(), pos.getMaxBlockZ());
					}
				}
			}
		}
	}

	@Override
	public void spawnOriginalMobs(WorldGenRegion region) {
		if (land.original()) {
			original.spawnOriginalMobs(region);
		}
	}

	@Override
	public int getGenDepth() {
		return height;
	}

	@Override
	public int getSeaLevel() {
		return land.seaLevel();
	}

	@Override
	public int getMinY() {
		return minY;
	}

	@Override
	public NoiseColumn getBaseColumn(int x, int z, LevelHeightAccessor level, RandomState random) {
		return land.echo() ? original.getBaseColumn(x, z, level, noise) : column(x, z);
	}

	private NoiseColumn column(int x, int z) {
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
	public void addDebugScreenInfo(BiConsumer<String, String> info, RandomState random, BlockPos pos, SamplerContext context) {
		info.accept("Copy", copy.label + ", warp " + copy.warp() + "%");
	}

	List<String> biomeNames() {
		return copy.biomes();
	}
}
