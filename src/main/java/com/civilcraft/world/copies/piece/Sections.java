package com.civilcraft.world.copies.piece;

import com.civilcraft.world.structure.StructureSpec;
import java.util.function.IntBinaryOperator;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;

/** Sections most set pieces need: a solid band, steps, and an ordinary structure spec repeated along bays or across a grid. */
public final class Sections {
	private Sections() {
	}

	/** Fills from {@code from} to {@code to} above the piece's ground, both included. */
	public static Section fill(int from, int to, BlockState state) {
		return (c, at) -> c.fill(at.base + from, at.base + to, state);
	}

	/**
	 * Steps that climb inward from the edge: each {@code run} blocks in is {@code rise} higher, up to {@code most}. Each step's
	 * top is {@code top} and the rest is {@code body}. A pyramid is run 1 rise 1, a stack of terraces run 14 rise 20.
	 */
	public static Section steps(int rise, int run, int most, BlockState body, BlockState top) {
		return (c, at) -> {
			int height = Math.min(most, ((int) Math.floor(at.edge / run) + 1) * rise);
			c.fill(at.base + 1, at.base + height - 1, body);
			c.set(at.base + height, top);
		};
	}

	/**
	 * One spec laid again in every bay: its x runs along the bay and its z in across the shape, its floor {@code dy} above the
	 * piece's ground. A bay longer than the spec leaves a gap; air in the spec leaves the column as it was. This is how one bay of
	 * arches drawn in {@code structures/} goes round a ring of any size, bent to the curve.
	 */
	public static Section alongBays(String id, int dy) {
		return new Section() {
			private StructureSpec spec;
			private boolean looked;

			@Override
			public void lay(com.civilcraft.world.copies.land.Column c, At at) {
				StructureSpec s = spec();
				if (s != null) {
					column(c, s, (int) Math.floor(at.inBay), (int) Math.floor(at.v), at.base + dy, Rotation.NONE);
				}
			}

			private synchronized StructureSpec spec() {
				if (!looked) {
					spec = StructureSpec.load(id);
					looked = true;
				}
				return spec;
			}
		};
	}

	/**
	 * One spec laid in every cell of a {@link Rect} cut into cells, from each cell's north west corner, turned {@code turn(cellX,
	 * cellZ)} quarters. A cell larger than the spec leaves the rest as it was. Rows of figures, pigeonholes or houses.
	 */
	public static Section inCells(String id, int dy, IntBinaryOperator turn) {
		return new Section() {
			private StructureSpec spec;
			private boolean looked;

			@Override
			public void lay(com.civilcraft.world.copies.land.Column c, At at) {
				StructureSpec s = spec();
				if (s == null) {
					return;
				}
				int q = Math.floorMod(turn.applyAsInt(at.cellX, at.cellZ), 4), px = (int) Math.floor(at.inCellX), pz = (int) Math.floor(at.inCellZ);
				int sx = switch (q) {
					case 1 -> pz;
					case 2 -> s.sizeX() - 1 - px;
					case 3 -> s.sizeX() - 1 - pz;
					default -> px;
				};
				int sz = switch (q) {
					case 1 -> s.sizeZ() - 1 - px;
					case 2 -> s.sizeZ() - 1 - pz;
					case 3 -> px;
					default -> pz;
				};
				column(c, s, sx, sz, at.base + dy, Rotation.values()[q]);
			}

			private synchronized StructureSpec spec() {
				if (!looked) {
					spec = StructureSpec.load(id);
					looked = true;
				}
				return spec;
			}
		};
	}

	private static void column(com.civilcraft.world.copies.land.Column c, StructureSpec spec, int sx, int sz, int floor, Rotation turn) {
		if (sx < 0 || sz < 0 || sx >= spec.sizeX() || sz >= spec.sizeZ()) {
			return;
		}
		for (int sy = 0; sy < spec.sizeY(); sy++) {
			BlockState state = spec.state(sx, sy, sz);
			if (!state.isAir()) {
				c.set(floor + sy, turn == Rotation.NONE ? state : state.rotate(turn));
			}
		}
	}
}
