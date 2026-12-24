package com.civilcraft.world.copies;

import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.structure.Placer;
import com.civilcraft.world.structure.StructureSpec;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Works the structures of a copy into its land while the land is made: the ground rises to a structure's floor or is cut back
 * from it in a slope that ends where the land was, so that nothing stands on a wall of its own footing or lies in a square pit.
 * What grows there comes after, so it grows on the slope.
 */
final class Banks implements Consumer<Column> {
	/** The furthest from a structure that the land is worked. */
	static final int REACH = 24;
	/** The least it is worked over, for a floor that is nearly level with the land. */
	private static final double LEAST = 6;
	/** Room left under whatever hangs over the ground. */
	private static final int UNDER = 3;
	/** The blocks at the top of the ground that move with it. */
	private static final int SKIN = 4;
	/** How far over or under the height a land gives its ground may really end. */
	private static final int ROUGH = 3;
	private static final int DEEPEST = 48;
	private static final int HIGHEST = 96;
	private static final BlockState AIR = Blocks.AIR.defaultBlockState();

	/** For each spec once: how far every column in it and round it is from the nearest one that stands on the ground. */
	/** A drawing and how deep it is dug in. */
	private record Dug(StructureSpec spec, int sink) {
	}

	private static final Map<Dug, Field> FIELDS = new ConcurrentHashMap<>();

	/** The columns of a spec and {@link #REACH} more on each side. */
	record Field(int width, int depth, float[] out) {
		/** Blocks from the nearest footing, 0 on one, more than {@link #REACH} when there is none near. The column is counted from the spec's corner. */
		float at(int sx, int sz) {
			int x = sx + REACH, z = sz + REACH;
			return x < 0 || z < 0 || x >= width || z >= depth ? REACH + 1 : out[x * depth + z];
		}
	}

	private final List<CopySites.Placed> near;
	private final Land land;
	private final List<SetPiece> pieces;
	private final long seed;

	/** {@code near} are the structures within reach of the columns that will be asked for. */
	Banks(List<CopySites.Placed> near, Land land, long seed) {
		this.near = near;
		this.land = land;
		this.pieces = land.pieces();
		this.seed = Noise.hash(seed, 53, 7);
	}

	/** Whether a column stands on the ground of a place dug in by {@code sink}. Its yard lies that high in the drawing and has nothing under it there. */
	static boolean footed(int lowest, int sink) {
		return lowest >= 0 && lowest <= sink + 1;
	}

	static Field field(CopySites.Placed placed) {
		int sink = Math.max(0, placed.sink());
		return FIELDS.computeIfAbsent(new Dug(placed.spec(), sink), each -> measure(each.spec.sizeX(), each.spec.sizeZ(), (x, z) -> footed(each.spec.lowest(x, z), sink)));
	}

	interface Footed {
		boolean at(int x, int z);
	}

	/** Distances over the grid in two sweeps, straight steps counting 1 and slanted ones a little under a half more. */
	static Field measure(int sizeX, int sizeZ, Footed footed) {
		int width = sizeX + 2 * REACH, depth = sizeZ + 2 * REACH;
		float far = REACH + 1, slant = 1.4142f;
		float[] out = new float[width * depth];
		for (int x = 0; x < width; x++) {
			for (int z = 0; z < depth; z++) {
				int sx = x - REACH, sz = z - REACH;
				out[x * depth + z] = sx >= 0 && sz >= 0 && sx < sizeX && sz < sizeZ && footed.at(sx, sz) ? 0 : far;
			}
		}
		for (int pass = 0; pass < 2; pass++) {
			int way = pass == 0 ? 1 : -1;
			for (int i = 0; i < width; i++) {
				int x = pass == 0 ? i : width - 1 - i;
				for (int j = 0; j < depth; j++) {
					int z = pass == 0 ? j : depth - 1 - j;
					float best = out[x * depth + z];
					best = Math.min(best, read(out, width, depth, x - way, z) + 1);
					best = Math.min(best, read(out, width, depth, x, z - way) + 1);
					best = Math.min(best, read(out, width, depth, x - way, z - way) + slant);
					best = Math.min(best, read(out, width, depth, x - way, z + way) + slant);
					out[x * depth + z] = best;
				}
			}
		}
		return new Field(width, depth, out);
	}

	private static float read(float[] out, int width, int depth, int x, int z) {
		return x < 0 || z < 0 || x >= width || z >= depth ? REACH + 1 : out[x * depth + z];
	}

	/**
	 * Where the ground ends {@code out} blocks from a structure whose floor is at {@code floor}, on land that ended at {@code natural}.
	 * The further the two are apart, the wider the slope. {@code rough} from -1 to 1 keeps its foot and its edge from being straight lines.
	 */
	static int height(int floor, int natural, double out, double rough) {
		int apart = Math.abs(natural - floor);
		double reach = Math.clamp(LEAST + apart * 0.8, LEAST, REACH);
		double t = Math.clamp((out + rough * Math.min(out, 9) * 0.45 - 1) / (reach - 1), 0, 1);
		return (int) Math.round(floor + (natural - floor) * t * t * (3 - 2 * t));
	}

	/** Moves the ground of one column to meet the structure nearest it. */
	@Override
	public void accept(Column c) {
		CopySites.Placed nearest = null;
		float out = REACH + 1;
		int[] cell = null;
		for (CopySites.Placed placed : near) {
			int[] there = Placer.unturn(placed.spec(), placed.rotation(), c.x - placed.x(), c.z - placed.z());
			float far = field(placed).at(there[0], there[1]);
			if (far < out) {
				out = far;
				nearest = placed;
				cell = there;
			}
		}
		if (nearest == null || out > REACH || SetPiece.anyCovers(pieces, c.x, c.z)) {
			return;
		}
		int natural = ground(c, land.surface(c.x, c.z));
		if (natural <= c.minY + SKIN + 1) {
			return;
		}
		StructureSpec spec = nearest.spec();
		int floor = nearest.y() + nearest.sink();
		double rough = Noise.layers(seed, c.x, c.z, 13, 2) + (Noise.unit(Noise.hash(seed, c.x, c.z)) - 0.5) * 0.5;
		int to = out <= 0 ? floor : height(floor, natural, out, Math.clamp(rough, -1, 1));
		boolean inside = cell[0] >= 0 && cell[1] >= 0 && cell[0] < spec.sizeX() && cell[1] < spec.sizeZ();
		int over = inside ? spec.lowest(cell[0], cell[1]) : -1;
		if (over >= 0 && !footed(over, Math.max(0, nearest.sink()))) {
			to = Math.min(to, nearest.y() + over - 1 - UNDER);
		}
		move(c, natural, Math.max(to, c.minY + SKIN + 1), out > 4);
	}

	/** The top of the ground near the height the land gives for it, or far under the world when there is none. */
	static int ground(Column c, int near) {
		if (c.solid(near)) {
			int top = near;
			while (top < near + ROUGH && c.solid(top + 1)) {
				top++;
			}
			// More than that is something that stands on the ground.
			return c.solid(top + 1) ? near : top;
		}
		for (int y = near - 1; y >= Math.max(c.minY, near - DEEPEST); y--) {
			if (c.solid(y)) {
				return y;
			}
		}
		return Integer.MIN_VALUE;
	}

	/**
	 * Moves the ground from {@code from} to {@code to}. Its skin keeps its thickness and the rock under it is stretched or cut.
	 * What stands on it moves along when it may stay, and goes otherwise. Water that lay on it runs in where it is cut.
	 */
	static void move(Column c, int from, int to, boolean stays) {
		int top = from;
		while (top < from + HIGHEST && c.solid(top + 1) && !lying(c.get(top + 1))) {
			top++;
		}
		if (from == to && (stays || top == from)) {
			return;
		}
		BlockState over = c.get(top + 1);
		boolean wet = !over.getFluidState().isEmpty();
		BlockState[] standing = new BlockState[stays ? top - from : 0], skin = new BlockState[SKIN];
		for (int i = 0; i < standing.length; i++) {
			standing[i] = c.get(from + 1 + i);
		}
		for (int i = 0; i < SKIN; i++) {
			skin[i] = c.solid(from - i) ? c.get(from - i) : skin[i - 1];
		}
		BlockState rock = c.solid(from - SKIN) ? c.get(from - SKIN) : skin[SKIN - 1];
		if (lying(over)) {
			c.set(top + 1, AIR);
		}
		c.fill(from + 1, top, wet ? over : AIR);
		if (to < from) {
			c.fill(to + 1, from, wet ? over : AIR);
		} else {
			c.fill(from - SKIN + 1, to - SKIN, rock);
		}
		for (int i = 0; i < SKIN; i++) {
			c.set(to - i, skin[i]);
		}
		for (int i = 0; i < standing.length; i++) {
			c.set(to + 1 + i, standing[i]);
		}
		if (lying(over)) {
			c.set(to + 1 + standing.length, over);
		}
	}

	/** Snow and moss lie on whatever the ground is. */
	private static boolean lying(BlockState state) {
		return state.is(Blocks.SNOW) || state.getBlock() instanceof CarpetBlock;
	}
}
