package com.civilcraft.world.copies.land;

import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CactusBlock;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.SugarCaneBlock;
import net.minecraft.world.level.block.VegetationBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.levelgen.Heightmap;
import org.jspecify.annotations.Nullable;

/**
 * Puts things on the ground of one chunk once it and its neighbours have ground: trees, spikes, arches, boulders. Shapes may
 * reach {@link #REACH} blocks past the chunk's edge and no further. Anything bigger belongs in {@link Land#column}.
 */
public final class Dresser {
	public static final int REACH = 15;

	public final WorldGenLevel level;
	public final RandomSource random;
	public final Land land;
	/** The corner of the chunk with the lowest numbers. */
	public final int x0;
	public final int z0;
	private final Taken taken;
	private final BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
	private static final int UNKNOWN = Integer.MIN_VALUE + 1;
	/** For each column within reach the highest block of the place on it, and up to where the air over it belongs to that place. */
	private final int[] roofs = new int[(16 + 2 * REACH) * (16 + 2 * REACH)], airs = new int[roofs.length];
	/** What the thing that is being put up has set so far, or null where blocks go straight into the world. */
	private @Nullable Map<BlockPos, BlockState> whole;
	private boolean meets;

	public Dresser(WorldGenLevel level, Land land, RandomSource random, int x0, int z0, Taken taken) {
		this.taken = taken;
		this.level = level;
		this.land = land;
		this.random = random;
		this.x0 = x0;
		this.z0 = z0;
		java.util.Arrays.fill(roofs, UNKNOWN);
	}

	/**
	 * Whether the land may put a block here. It stays out of the rooms of a place and off its floors, and only what grows on the ground may
	 * come up on them. Only ask for columns within reach.
	 */
	private boolean free(int x, int y, int z, BlockState state) {
		int i = (x - x0 + REACH) * (16 + 2 * REACH) + z - z0 + REACH;
		if (roofs[i] == UNKNOWN) {
			roofs[i] = taken.under(x, z);
			airs[i] = taken.over(x, z);
		}
		if (y > airs[i]) {
			return true;
		}
		boolean grows = state.getBlock() instanceof VegetationBlock;
		if (!grows && !state.isAir()) {
			meets = true;
		}
		return grows && y > roofs[i];
	}

	/**
	 * Puts up one thing of the land whole or not at all: where any of it would stand in a place, none of it goes up, so no chimney is cut off at
	 * a wall and no boulder lies on a floor. It has to be drawn from one chunk alone. {@link #scatter} asks for all it puts up in this way.
	 */
	public void whole(Runnable thing) {
		if (whole != null || !taken.any()) {
			thing.run();
			return;
		}
		Map<BlockPos, BlockState> all = whole = new LinkedHashMap<>();
		meets = false;
		try {
			thing.run();
		} finally {
			whole = null;
		}
		if (!meets) {
			all.forEach((pos, state) -> {
				at.set(pos);
				if (holds(state)) {
					place(state);
				}
			});
		}
	}

	/** The same for a thing that stands at a spot. */
	public void whole(int x, int y, int z, Spot spot) {
		whole(() -> spot.at(x, y, z));
	}

	/** Whether a place stands within {@code range} blocks of a spot. Every chunk gets the same answer, so a thing drawn from several of them can ask. */
	public boolean close(int x, int z, int range) {
		return taken.close(x, z, range);
	}

	/** Whether something else stands on a column. */
	@FunctionalInterface
	public interface Taken {
		boolean at(int x, int z);

		/** The height of the highest block of a place on a column. */
		default int under(int x, int z) {
			return Integer.MIN_VALUE;
		}

		/** Up to where the air over a column belongs to the place on it. */
		default int over(int x, int z) {
			return Integer.MIN_VALUE;
		}

		/** Whether a place comes near the chunk at all. */
		default boolean any() {
			return false;
		}

		/** Whether a place stands within {@code range} blocks of a spot, wherever that is. */
		default boolean close(int x, int z, int range) {
			return false;
		}
	}

	/** Runs at a spot in the chunk. {@code y} is the first free block above the ground. */
	@FunctionalInterface
	public interface Spot {
		void at(int x, int y, int z);
	}

	/**
	 * Tries {@code times} random spots in the chunk whose ground is in {@code biome} (or any when it is -1). A fraction in
	 * {@code times} is a chance of one more. Spots under water and where a structure stands are passed over.
	 */
	public void scatter(double times, int biome, Spot spot) {
		int count = (int) times + (random.nextDouble() < times - (int) times ? 1 : 0);
		for (int i = 0; i < count; i++) {
			int x = x0 + random.nextInt(16), z = z0 + random.nextInt(16);
			if (biome >= 0 && land.biome(x, z) != biome || com.civilcraft.world.copies.piece.SetPiece.anyCovers(land.pieces(), x, z) || taken.at(x, z)) {
				continue;
			}
			int y = top(x, z) + 1;
			if (y > level.getMinY() + 1 && level.getFluidState(at.set(x, y, z)).isEmpty()) {
				whole(x, y, z, spot);
			}
		}
	}

	/** The top solid block as it was made, before anything was put on it. */
	public int top(int x, int z) {
		return level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z) - 1;
	}

	public boolean reaches(int x, int z) {
		return x >= x0 - REACH && x <= x0 + 15 + REACH && z >= z0 - REACH && z <= z0 + 15 + REACH;
	}

	public BlockState get(int x, int y, int z) {
		if (!reaches(x, z)) {
			return Blk.AIR;
		}
		BlockState set = whole == null ? null : whole.get(at.set(x, y, z));
		return set == null ? level.getBlockState(at.set(x, y, z)) : set;
	}

	/** Sets a block wherever it is. A plant is left out where the ground does not hold it. */
	public void set(int x, int y, int z, BlockState state) {
		if (reaches(x, z) && y >= level.getMinY() && y <= level.getMaxY() && free(x, y, z, state)) {
			put(x, y, z, state);
		}
	}

	private void put(int x, int y, int z, BlockState state) {
		at.set(x, y, z);
		if (whole != null) {
			// What is set last lies on top, so it also comes last.
			whole.remove(at);
			whole.put(at.immutable(), state);
		} else if (holds(state)) {
			place(state);
		}
	}

	private void place(BlockState state) {
		BlockState was = level.getBlockState(at);
		level.setBlock(at, state, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
		if (was.getBlock() instanceof DoublePlantBlock && !state.is(was.getBlock())) {
			// Half a tall plant does not stay up.
			int other = was.getValue(DoublePlantBlock.HALF) == DoubleBlockHalf.LOWER ? 1 : -1;
			if (level.getBlockState(at.move(0, other, 0)).is(was.getBlock())) {
				level.setBlock(at, Blk.AIR, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
			}
			at.move(0, -other, 0);
		}
	}

	/** Whether the block below lets this plant stand. One that cannot would drop as soon as somebody touches the block beside it. */
	private boolean holds(BlockState state) {
		return !(state.getBlock() instanceof VegetationBlock || state.getBlock() instanceof SugarCaneBlock || state.getBlock() instanceof CactusBlock) || state.canSurvive(level, at);
	}

	/** Sets a block only where there is nothing solid, so leaves never eat a trunk. */
	public void soft(int x, int y, int z, BlockState state) {
		if (reaches(x, z) && y >= level.getMinY() && y <= level.getMaxY() && get(x, y, z).canBeReplaced() && free(x, y, z, state)) {
			put(x, y, z, state);
		}
	}

	public void post(int x, int y, int z, int height, BlockState state) {
		for (int i = 0; i < height; i++) {
			set(x, y + i, z, state);
		}
	}

	/** A rounded lump. {@code ragged} from 0 to 1 eats at its skin. */
	public void blob(double cx, double cy, double cz, double rx, double ry, double rz, double ragged, boolean soft, BlockState state) {
		for (int x = (int) Math.floor(cx - rx); x <= Math.ceil(cx + rx); x++) {
			for (int y = (int) Math.floor(cy - ry); y <= Math.ceil(cy + ry); y++) {
				for (int z = (int) Math.floor(cz - rz); z <= Math.ceil(cz + rz); z++) {
					double d = sq((x - cx) / rx) + sq((y - cy) / ry) + sq((z - cz) / rz);
					if (d > 1 || d > 1 - ragged && random.nextDouble() < 0.5) {
						continue;
					}
					if (soft) {
						soft(x, y, z, state);
					} else {
						set(x, y, z, state);
					}
				}
			}
		}
	}

	/** A flat round plate one block thick. */
	public void disc(int cx, int y, int cz, double radius, boolean soft, BlockState state) {
		int r = (int) Math.ceil(radius);
		for (int dx = -r; dx <= r; dx++) {
			for (int dz = -r; dz <= r; dz++) {
				if (dx * dx + dz * dz <= radius * radius + 0.4) {
					if (soft) {
						soft(cx + dx, y, cz + dz, state);
					} else {
						set(cx + dx, y, cz + dz, state);
					}
				}
			}
		}
	}

	/** A beam between two points, {@code from} wide at the start and {@code to} at the end. Logs turn to lie along it. */
	public void beam(double x1, double y1, double z1, double x2, double y2, double z2, double from, double to, BlockState state) {
		double dx = x2 - x1, dy = y2 - y1, dz = z2 - z1;
		BlockState laid = state;
		if (state.hasProperty(RotatedPillarBlock.AXIS)) {
			double ax = Math.abs(dx), ay = Math.abs(dy), az = Math.abs(dz);
			laid = state.setValue(RotatedPillarBlock.AXIS, ay >= ax && ay >= az ? Direction.Axis.Y : ax >= az ? Direction.Axis.X : Direction.Axis.Z);
		}
		int steps = Math.max(1, (int) Math.ceil(Math.sqrt(dx * dx + dy * dy + dz * dz) * 1.4));
		for (int i = 0; i <= steps; i++) {
			double t = i / (double) steps, r = from + (to - from) * t;
			double x = x1 + dx * t, y = y1 + dy * t, z = z1 + dz * t;
			if (r < 0.8) {
				set((int) Math.round(x), (int) Math.round(y), (int) Math.round(z), laid);
			} else {
				blob(x, y, z, r, r, r, 0, false, laid);
			}
		}
	}

	/** A spike standing on the ground, leaning by {@code leanX} and {@code leanZ} blocks at its tip. */
	public void spike(int x, int y, int z, double radius, int height, double leanX, double leanZ, BlockState state) {
		beam(x, y - 2, z, x + leanX, y + height, z + leanZ, radius, 0.3, state);
	}

	/** A half ring from one foot to the other, {@code span} blocks apart and {@code rise} high. */
	public void arch(int x, int y, int z, double angle, double span, double rise, double thick, BlockState state) {
		double px = 0, py = 0, pz = 0;
		for (int i = 0; i <= 14; i++) {
			double a = Math.PI * i / 14, along = -Math.cos(a) * span / 2;
			double nx = x + Math.cos(angle) * along, nz = z + Math.sin(angle) * along, ny = y - 2 + Math.sin(a) * rise;
			if (i > 0) {
				beam(px, py, pz, nx, ny, nz, thick, thick, state);
			}
			px = nx;
			py = ny;
			pz = nz;
		}
	}

	/** A plain tree: a trunk and a rounded crown. */
	public void tree(int x, int y, int z, int trunk, double crown, BlockState log, BlockState leaves) {
		blob(x, y + trunk, z, crown, crown * 0.8, crown, 0.35, true, leaves);
		post(x, y - 1, z, trunk + 1, log);
	}

	/** A cone of leaves round a tall trunk. */
	public void conifer(int x, int y, int z, int height, double width, BlockState log, BlockState leaves) {
		for (int i = 2; i <= height + 1; i++) {
			double r = width * (1 - (i - 2) / (double) height) * (i % 2 == 0 ? 1 : 0.6);
			disc(x, y + i, z, Math.max(0, r), true, leaves);
		}
		post(x, y - 1, z, height + 1, log);
	}

	/** Hangs a strand from under a block, down to {@code length} blocks. */
	public void hang(int x, int y, int z, int length, BlockState state) {
		for (int i = 0; i < length; i++) {
			if (!get(x, y - i, z).isAir()) {
				return;
			}
			set(x, y - i, z, state);
		}
	}

	/** A patch of ground cover: {@code state} on free spots standing on something solid. */
	public void patch(int x, int y, int z, int spread, int count, BlockState state) {
		for (int i = 0; i < count; i++) {
			int px = x + random.nextInt(spread * 2 + 1) - spread, pz = z + random.nextInt(spread * 2 + 1) - spread;
			if (!reaches(px, pz)) {
				continue;
			}
			int py = top(px, pz) + 1;
			if (Math.abs(py - y) <= 5 && get(px, py, pz).isAir() && get(px, py - 1, pz).isSolid()) {
				set(px, py, pz, state);
			}
		}
	}

	/** The same for ground nothing grows on: each plant comes up through a gap with {@code soil} in it. */
	public void cracks(int x, int y, int z, int spread, int count, BlockState soil, BlockState plant) {
		for (int i = 0; i < count; i++) {
			int px = x + random.nextInt(spread * 2 + 1) - spread, pz = z + random.nextInt(spread * 2 + 1) - spread;
			int py = reaches(px, pz) ? top(px, pz) + 1 : Integer.MIN_VALUE;
			if (reaches(px, pz) && Math.abs(py - y) <= 5 && get(px, py, pz).isAir() && get(px, py - 1, pz).isSolid()) {
				set(px, py - 1, pz, soil);
				set(px, py, pz, plant);
			}
		}
	}

	public int range(int from, int to) {
		return from + random.nextInt(to - from + 1);
	}

	public double range(double from, double to) {
		return from + random.nextDouble() * (to - from);
	}

	private static double sq(double v) {
		return v * v;
	}

	private static final class Blk {
		static final BlockState AIR = net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
	}
}
