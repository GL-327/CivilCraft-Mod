package com.civilcraft.world.ore;

import com.civilcraft.mobs.Danger;
import com.civilcraft.world.tunnel.Tunnel;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.feature.Feature;

/**
 * Lays the void ores into a chunk as it is made, in the underground ore step with the vanilla ores. How many veins each ore gets
 * comes from the closeness of the spot: the server world's own field out from the Capitol, or the copy's number inside a copy.
 *
 * <p>Every vein stays inside the chunk it starts in, so nothing here reaches a neighbour that is still being made. A vein only
 * replaces plain stone and deepslate, never a cave, a structure or a vanilla ore.
 */
public record VoidOreFeature() implements Feature {
	public static final MapCodec<VoidOreFeature> CODEC = MapCodec.unit(VoidOreFeature::new);

	/** Veins start this far in from the edge of the chunk and wander no further out than one block short of it. */
	private static final int EDGE = 2;

	@Override
	public MapCodec<VoidOreFeature> codec() {
		return CODEC;
	}

	@Override
	public boolean place(WorldGenLevel level, ChunkGenerator generator, RandomSource random, BlockPos origin) {
		ServerLevel server = level.getLevel();
		ChunkPos chunk = new ChunkPos(origin.getX() >> 4, origin.getZ() >> 4);
		double closeness = closeness(server, chunk);
		if (closeness < 0) {
			return false;
		}
		boolean placed = false;
		for (VoidOre ore : VoidOre.values()) {
			int veins = OreRules.veins(ore, closeness, random.nextDouble());
			int[] band = OreRules.band(ore, level.getMinY(), level.getMaxY());
			for (int i = 0; i < veins && band[0] <= band[1]; i++) {
				int x = chunk.getMinBlockX() + EDGE + random.nextInt(16 - 2 * EDGE);
				int z = chunk.getMinBlockZ() + EDGE + random.nextInt(16 - 2 * EDGE);
				int y = band[0] + random.nextInt(band[1] - band[0] + 1);
				placed |= vein(level, chunk, ore, new BlockPos(x, y, z), band, random);
			}
		}
		return placed;
	}

	/** The ores read the server world as never falling below this, so the rarest stay in the copies however far out one goes. */
	static final double SERVER_FLOOR = 31;

	/** Closeness for a chunk, or -1 where the ores do not generate at all (the Heaven copy and any world that is not the overworld or a copy). */
	private static double closeness(ServerLevel level, ChunkPos chunk) {
		int copy = Tunnel.copyNumber(level);
		if (copy > 0) {
			// Every copy past this one has ores of its own.
			return -1;
		}
		return level.dimension() == Level.OVERWORLD ? Math.max(SERVER_FLOOR, serverCloseness(level, chunk.getMiddleBlockX(), chunk.getMiddleBlockZ())) : -1;
	}

	/** Closeness is worked out on a grid this many blocks wide and blended between, so it has no steps in it. */
	private static final int GRID = 64;

	/** Closeness of the server world at a column: 100 inside the Capitol's rings, then falling with distance from spawn. */
	static double serverCloseness(ServerLevel level, int x, int z) {
		BlockPos spawn = level.getRespawnData().globalPos().pos();
		double border = Danger.borderRadius(level);
		int gx = Math.floorDiv(x, GRID), gz = Math.floorDiv(z, GRID);
		double tx = (x - gx * GRID) / (double) GRID, tz = (z - gz * GRID) / (double) GRID;
		double a = knot(gx, gz, spawn, border), b = knot(gx + 1, gz, spawn, border);
		double c = knot(gx, gz + 1, spawn, border), d = knot(gx + 1, gz + 1, spawn, border);
		double top = a + (b - a) * tx;
		return top + (c + (d - c) * tx - top) * tz;
	}

	private static double knot(int gx, int gz, BlockPos spawn, double border) {
		double dx = (double) gx * GRID - spawn.getX(), dz = (double) gz * GRID - spawn.getZ();
		double distance = Math.sqrt(dx * dx + dz * dz);
		return Danger.inCapitolLands(distance) ? 100 : OreRules.closeness(distance, border);
	}

	/** A short random walk that turns plain rock into ore. Returns whether anything was placed. */
	private static boolean vein(WorldGenLevel level, ChunkPos chunk, VoidOre ore, BlockPos start, int[] band, RandomSource random) {
		BlockState skin = VoidOres.skin(ore);
		ChunkAccess access = level.getChunk(start);
		BlockPos.MutableBlockPos at = start.mutable();
		boolean placed = false;
		for (int step = 0; step < ore.size; step++) {
			if (level.getBlockState(at).is(BlockTags.BASE_STONE_OVERWORLD)) {
				level.setBlock(at, skin, 2);
				VoidOres.mark(access, at.immutable(), ore);
				placed = true;
			}
			int x = Math.clamp(at.getX() + random.nextInt(3) - 1, chunk.getMinBlockX() + 1, chunk.getMaxBlockX() - 1);
			int y = Math.clamp(at.getY() + random.nextInt(3) - 1, band[0], band[1]);
			int z = Math.clamp(at.getZ() + random.nextInt(3) - 1, chunk.getMinBlockZ() + 1, chunk.getMaxBlockZ() - 1);
			at.set(x, y, z);
		}
		return placed;
	}
}
