package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Archers;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.structure.StructureSpec;
import java.util.function.Consumer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The two other pits of E11. The people sent have their post in the second, which is half dug: at its north end the ranks stand free
 * under a roof and to the south the earth comes up over them in steps, knee, chest, topknot, until there is only grass with string on it.
 * The third is the deepest. It goes down in four steps with a stair on each side in turn, every figure on them faces the middle and in its
 * floor is a hole the shape of a builder's level. A hoist on two legs stands over it with its basket hanging where the bob would be.
 */
public final class ClayPits {
	private static final int STEP = ClayArmy.STEP;

	private ClayPits() {
	}

	/** What the two have in common. */
	private abstract static class Hole implements ClayArmy.Kneeling {
		final long seed;
		final int x, z, base, floor;
		final ClayArmy.Palette p;
		final BlockState air = Blocks.AIR.defaultBlockState(), felt = Blk.of("green_carpet"), lantern = Blk.of("lantern"), hanging = Blk.of("lantern[hanging=true]"),
			post = Blk.of("dark_oak_log"), beamX = Blk.of("spruce_log[axis=x]"), beamZ = Blk.of("spruce_log[axis=z]"), planks = Blk.of("spruce_planks"), fence = Blk.of("spruce_fence"),
			brickWall = Blk.of("mud_brick_wall"), stringX = Blk.of("tripwire[east=true,west=true]"), stringZ = Blk.of("tripwire[north=true,south=true]"),
			chain = Blk.of("iron_chain");

		Hole(long seed, int x, int z, int base, int depth, ClayArmy.Palette palette) {
			this.seed = seed;
			this.x = x;
			this.z = z;
			this.base = base;
			this.floor = base - depth;
			this.p = palette;
		}

		double roll(long a, long b, int salt) {
			return Noise.unit(Noise.hash(seed + 7, a, b, salt));
		}

		void earth(Column c, int below) {
			for (int y = floor - below; y < base; y++) {
				c.set(y, y < floor + 2 ? p.rammed() : ClayArmy.soil(seed, c.x, c.z, base - y, p));
			}
		}

		BlockState paving(int cx, int cz) {
			return Noise.at(seed + 32, cx, cz, 14) + roll(cx, cz, 24) * 0.3 > 0.42 ? p.loess() : p.paving();
		}
	}

	// the second pit

	public static final int DUG_X = 120;
	public static final int DUG_Z = 80;
	public static final int DUG_DEPTH = 14;
	/** Where the post's floor is in the pit and the structure it is. */
	public static final String POST = "ranks_dig_post";
	private static final int POST_I = 84, POST_J = 3;
	/** How much of it is dug to the floor and how high the earth is over each rank after that. */
	private static final int DUG_FREE = 32;
	private static final int[] BANKS = {2, 4, 6, 8};

	/** The second pit, {@link #DUG_X} by {@link #DUG_Z} with its middle at {@code x, z}. */
	public static final class Dug extends Hole {
		private final StructureSpec shelter = StructureSpec.load(POST);
		private final BlockState tread = Blk.of("mud_brick_stairs[facing=south]");
		private final int west, north;

		public Dug(long seed, int x, int z, int base, ClayArmy.Palette palette) {
			super(seed, x, z, base, DUG_DEPTH, palette);
			west = x - DUG_X / 2;
			north = z - DUG_Z / 2;
		}

		public SetPiece piece() {
			return SetPiece.at("The Second Pit", x, z, base).apron(22)
				.add(new Rect(x, z, DUG_X + 17, DUG_Z + 17).reaches(DUG_DEPTH + 4, 24).section((c, at) -> lay(c)))
				.zone("post", POST_I + 13 - DUG_X / 2, 1 - DUG_DEPTH, POST_J + 9 - DUG_Z / 2)
				.zone("bench", POST_I - 6 - DUG_X / 2, 1 - DUG_DEPTH, POST_J + 8 - DUG_Z / 2)
				.zone("dug_rim", -DUG_X / 2 - 3, 1, 26 - DUG_Z / 2)
				.build();
		}

		/** The low corner of the post's floor, one block over the bricks. */
		public BlockPos post() {
			return new BlockPos(west + POST_I, floor + 1, north + POST_J);
		}

		private static boolean kneels(int file, int rank) {
			int i = file * STEP + 4, j = rank * STEP + 4;
			// The post has a corner of the floor to itself.
			return file >= 0 && rank >= 0 && i < DUG_X && j < DUG_Z && !(i >= POST_I - 10 && j < DUG_FREE);
		}

		/** Whether there is a ramp up the steps here: one for every third file. */
		private static boolean ramp(int i) {
			return Math.floorMod(i, 3 * STEP) < 3;
		}

		/** How high the earth still lies over the floor: nothing where it is dug, then a step for every rank, then all of it. */
		private static int bank(int i, int j) {
			int row = Math.floorDiv(j - DUG_FREE, STEP);
			if (row < 0) {
				return 0;
			}
			if (row > BANKS.length) {
				return DUG_DEPTH;
			}
			int full = row < BANKS.length ? BANKS[row] : DUG_DEPTH, before = row == 0 ? 0 : BANKS[row - 1];
			return ramp(i) ? Math.min(full, before + 1 + Math.floorMod(j, STEP) * (full - before) / STEP) : full;
		}

		private void lay(Column c) {
			int i = c.x - west, j = c.z - north;
			earth(c, 3);
			if (i < 0 || j < 0 || i >= DUG_X || j >= DUG_Z) {
				rim(c, i, j);
				return;
			}
			int high = bank(i, j);
			if (high >= DUG_DEPTH) {
				// Squares marked out in string, one for everybody who has not been dug up yet.
				boolean across = Math.floorMod(j, STEP) == 0, along = Math.floorMod(i, STEP) == 0;
				if (across && along) {
					c.set(base + 1, fence);
				} else if (across || along) {
					c.set(base + 1, across ? stringX : stringZ);
				}
			} else {
				c.fill(floor + high + 1, base + 1, air);
				c.set(floor + high, high == 0 ? paving(c.x, c.z) : ClayArmy.soil(seed, c.x, c.z, DUG_DEPTH - high, p));
			}
			if (j < DUG_FREE && i >= 6 && i < POST_I - 10) {
				roof(c, i, j);
			}
			int file = Math.floorDiv(i, STEP), rank = Math.floorDiv(j, STEP), dx = Math.floorMod(i, STEP) - 4, dz = Math.floorMod(j, STEP) - 4;
			if (Math.abs(dx) <= 2 && Math.abs(dz) <= 2 && kneels(file, rank)) {
				if (high >= 6 && high < DUG_DEPTH && !ramp(i)) {
					// A hole just big enough to see the face of whoever is under there, with one corner left to climb out by.
					c.fill(floor + (dx == 2 && dz == 2 ? high : high - 1), floor + high, air);
				}
				ClayArmy.kneel(c, dx, dz, floor + 1, ClayArmy.FACING, false, felt);
			}
			ClayArmy.inset(c, shelter, i - POST_I, j - POST_J, floor, 0);
		}

		/** They put the roof back over what they had dug. Every beam is where they laid it. */
		private void roof(Column c, int i, int j) {
			int row = Math.floorMod(j, STEP);
			if ((i == 6 || i == POST_I - 11 || Math.floorMod(i, 16) == 8) && Math.floorMod(j, 9) == 0) {
				c.fill(floor + 1, floor + 9, post);
				c.set(floor + 10, beamZ);
			} else if (Math.floorMod(i, 16) == 8 || i == 6 || i == POST_I - 11) {
				c.set(floor + 10, beamZ);
				if (row == 4 && Math.floorMod(i, 32) == 8) {
					c.set(floor + 9, hanging);
				}
			}
			if (row != 5 && row != 6) {
				c.set(floor + 11, beamX);
			}
		}

		private void rim(Column c, int i, int j) {
			int out = Math.max(Math.max(-i, i - DUG_X + 1), Math.max(-j, j - DUG_Z + 1));
			if (i >= -4 && i < 0 && j >= 4 && j <= 8 + DUG_DEPTH) {
				// The stair down, cut into the west side. Its top tread is level with the grass.
				if (i == -4 || j == 4) {
					c.set(base + 1, fence);
					return;
				}
				int high = Math.max(0, j - 8);
				c.fill(floor + high + 1, base + 1, air);
				c.set(floor + high, high == 0 ? p.paving() : tread);
				return;
			}
			if (i == DUG_X && Math.floorMod(j, 12) == 6 && j >= 0 && j < DUG_FREE) {
				// A lamp in a hole in the side of the pit.
				c.set(floor + 4, lantern);
				c.set(floor + 5, air);
			}
			if (out == 1 && j < 72) {
				c.set(base + 1, fence);
				if ((i + j & 15) == 0) {
					c.set(base + 2, lantern);
				}
			} else if (out >= 2 && i > 8 && j < 60) {
				// What came out of the pit lies beside it.
				int along = Math.floorMod(j < 0 ? i : j, 26) - 13, high = 5 - Math.abs(out - 5) - Math.abs(along) / 2;
				c.fill(base + 1, base + high, p.loess());
			}
		}

		@Override
		public void heads(int cx, int cz, int range, Consumer<BlockPos> into) {
			for (int file = 0; file < DUG_X / STEP; file++) {
				for (int rank = 0; rank < DUG_Z / STEP; rank++) {
					BlockPos head = new BlockPos(west + file * STEP + 4, floor + 1 + Archers.HEAD_LAYER, north + rank * STEP + 4);
					if (kneels(file, rank) && Math.abs(head.getX() - cx) <= range && Math.abs(head.getZ() - cz) <= range) {
						into.accept(head);
					}
				}
			}
		}

		@Override
		public boolean stillAt(int cx, int cz) {
			return cx >= west && cx < west + DUG_X && cz >= north && cz < north + DUG_Z && roll(cx, cz, 13) < 1 / 90.0;
		}
	}

	// the third pit

	/** Half the width of the deepest pit's floor, how wide and high each of its steps is and how many there are. */
	public static final int DEEP_FLOOR = 27;
	public static final int DEEP_WIDE = 13;
	public static final int DEEP_HIGH = 11;
	public static final int DEEP_STEPS = 3;
	public static final int DEEP_HALF = DEEP_FLOOR + DEEP_WIDE * DEEP_STEPS;
	public static final int DEEP_DEPTH = DEEP_HIGH * (DEEP_STEPS + 1);
	/** How deep the hole in its floor is and how high the hoist's peak is over the rim. */
	public static final int HOLE = 2;
	public static final int PEAK = 44;

	/** Whether a place in the deepest floor, counted from its middle, is in the hole. The level's peak points north. */
	public static boolean level(int dx, int dz) {
		if (dz < -13 || dz > 13) {
			return false;
		}
		double leg = (dz + 13) * 0.54;
		if (Math.abs(Math.abs(dx) - leg) <= 1.75) {
			return true;
		}
		// The bar between the legs, the line from the peak and the bob on the end of it.
		return Math.abs(dz - 3) <= 1 && Math.abs(dx) <= leg || dx == 0 && dz <= 9 || Math.abs(dx) + Math.abs(dz - 10) <= 2;
	}

	/** The deepest pit, with its middle at {@code x, z}. */
	public static final class Deep extends Hole {
		private final BlockState sand = Blk.of("white_concrete_powder"), firm = Blk.of("smooth_quartz"), light = Blk.of("light[level=15]"), brick = Blk.of("mud_bricks"),
			basket = Blk.of("composter"), dust = Blk.of("sand"), east = Blk.of("mud_brick_stairs[facing=east]"), west = Blk.of("mud_brick_stairs[facing=west]"),
			south = Blk.of("mud_brick_stairs[facing=south]"), north = Blk.of("mud_brick_stairs[facing=north]");

		public Deep(long seed, int x, int z, int base, ClayArmy.Palette palette) {
			super(seed, x, z, base, DEEP_DEPTH, palette);
		}

		public SetPiece piece() {
			int size = DEEP_HALF * 2 + 21;
			return SetPiece.at("The Deepest Pit", x, z, base).apron(24)
				.add(new Rect(x, z, size, size).reaches(DEEP_DEPTH + 6, PEAK + 6).section((c, at) -> lay(c)))
				.zone("thin", 0, 1 - DEEP_DEPTH - HOLE, 10)
				.zone("level", 11, 1 - DEEP_DEPTH, -10)
				.zone("deep_rim", 0, 1, DEEP_HALF + 2)
				.build();
		}

		/** The bob of the hole, where the thin point is. */
		public BlockPos hole() {
			return new BlockPos(x, floor + 1 - HOLE, z + 10);
		}

		/** How high the ground is over the floor: a stair on the south side, then the east, the north and the west. */
		private int high(int dx, int dz) {
			int r = Math.max(Math.abs(dx), Math.abs(dz));
			if (r <= DEEP_FLOOR - 1) {
				// The last stair stands on the floor itself.
				return stairs(dx, dz, 0);
			}
			int step = (r - DEEP_FLOOR) / DEEP_WIDE + 1;
			return step > DEEP_STEPS ? DEEP_DEPTH : Math.max(step * DEEP_HIGH, stairs(dx, dz, step));
		}

		/** The stair that stands on a step and climbs to the next one out. Its last tread is let into the edge of that one. */
		private static int stairs(int dx, int dz, int step) {
			int side = Math.floorMod(DEEP_STEPS - step, 4), along = side % 2 == 0 ? dx : dz, out = switch (side) {
				case 0 -> dz;
				case 1 -> dx;
				case 2 -> -dz;
				default -> -dx;
			};
			int edge = DEEP_FLOOR + step * DEEP_WIDE;
			return Math.abs(along) <= 2 && out <= edge && out >= edge - DEEP_HIGH + 1 ? step * DEEP_HIGH + DEEP_HIGH - (edge - out) : 0;
		}

		private BlockState tread(int dx, int dz) {
			return Math.abs(dx) > Math.abs(dz) ? dx > 0 ? east : west : dz > 0 ? south : north;
		}

		private void lay(Column c) {
			int dx = c.x - x, dz = c.z - z, r = Math.max(Math.abs(dx), Math.abs(dz));
			earth(c, 5);
			if (r >= DEEP_HALF) {
				outside(c, dx, dz, r);
				hoist(c, dx, dz);
				return;
			}
			int high = high(dx, dz), step = r < DEEP_FLOOR ? 0 : (r - DEEP_FLOOR) / DEEP_WIDE + 1;
			c.fill(floor + high + 1, base + 1, air);
			boolean stair = high % DEEP_HIGH != 0 || step > 0 && stairs(dx, dz, step - 1) == high;
			c.set(floor + high, stair ? tread(dx, dz) : paving(c.x, c.z));
			if (step > 0 && !stair && (r - DEEP_FLOOR) % DEEP_WIDE == 0) {
				// The lip of each step is a beam, with lanterns set in the earth under it.
				c.set(floor + high, Math.abs(dx) > Math.abs(dz) ? beamZ : beamX);
				int along = Math.abs(dx) > Math.abs(dz) ? dz : dx;
				if (Math.floorMod(along, 16) == 8) {
					c.set(floor + high - 7, lantern);
					c.set(floor + high - 6, air);
				}
				if (Math.floorMod(along, 8) == 0) {
					c.fill(floor + high - 4, floor + high - 1, post);
				}
			}
			figures(c, dx, dz, step);
			if (step == 0 && !stair && level(dx, dz)) {
				hole(c, dx, dz);
			}
			hoist(c, dx, dz);
		}

		private void hole(Column c, int dx, int dz) {
			boolean feet = dz >= 11 && Math.abs(dx) > 8;
			c.fill(floor - HOLE - 2, floor - HOLE - 1, firm);
			c.set(floor - HOLE, roll(dx, dz, 3) < 0.12 ? dust : sand);
			c.fill(floor - HOLE + 1, floor, air);
			if (feet) {
				// The sand has drifted up at both feet, so it can be walked into and out of.
				c.set(floor - HOLE + 1, sand);
			} else if ((dx + dz & 1) == 0) {
				c.set(floor, light);
			}
		}

		/** Which way the figures of a side look: at the middle, all of them. */
		private static int quarter(int dx, int dz) {
			return Math.abs(dx) > Math.abs(dz) ? dx > 0 ? 0 : 2 : dz > 0 ? 1 : 3;
		}

		/** Where the figures of a step kneel: how far out, and how many eights to each side of the middle of a side. */
		private static int out(int step) {
			return step == 0 ? 21 : DEEP_FLOOR + (step - 1) * DEEP_WIDE + 6;
		}

		private static boolean kneels(int step, int along) {
			// The middle of each side is left free for the stairs, and the corners because a figure can only face one way.
			return Math.abs(along) >= STEP && Math.abs(along) <= out(step) - 5;
		}

		private void figures(Column c, int dx, int dz, int step) {
			boolean eastWest = Math.abs(dx) > Math.abs(dz);
			int out = eastWest ? Math.abs(dx) : Math.abs(dz), along = eastWest ? dz : dx, near = Math.round(along / (float) STEP) * STEP;
			int off = out - out(step), side = along - near;
			if (Math.abs(off) > 2 || Math.abs(side) > 2 || !kneels(step, near)) {
				return;
			}
			int outward = eastWest ? dx > 0 ? off : -off : dz > 0 ? off : -off;
			ClayArmy.kneel(c, eastWest ? outward : side, eastWest ? side : outward, floor + step * DEEP_HIGH + 1, quarter(dx, dz), false, felt);
		}

		private void outside(Column c, int dx, int dz, int r) {
			boolean way = dz > 0 && Math.abs(dx) <= 3;
			if (r == DEEP_HALF && way && stairs(dx, dz, DEEP_STEPS) > 0) {
				c.set(base, tread(dx, dz));
			} else if (r == DEEP_HALF && !way) {
				c.set(base, brick);
				c.set(base + 1, Math.floorMod(dx + dz, 6) == 0 ? brick : brickWall);
				if (Math.floorMod(dx + dz, 24) == 0) {
					c.set(base + 2, lantern);
				}
			} else if (r == DEEP_HALF + 4 && Math.floorMod(dx * 3 + dz * 5, 29) == 0) {
				c.set(base + 1, basket);
			}
		}

		/**
		 * The hoist: two legs of lashed timber over the whole width of the pit, a tie between them and a rope from their peak with a basket on
		 * the end of it. Nobody built it to look like anything.
		 */
		private void hoist(Column c, int dx, int dz) {
			int foot = DEEP_HALF + 5, out = Math.abs(dx), deep = Math.abs(dz - 8);
			if (out <= foot + 1 && deep <= 1) {
				double leg = base + (foot - out) * (PEAK / (double) foot);
				boolean corner = deep == 1;
				for (int y = (int) Math.floor(leg) - 1; y <= (int) Math.floor(leg) + (corner ? 0 : 1); y++) {
					if (y > base - 2) {
						c.set(y, Math.floorMod(out, 12) < 2 ? Blk.of("brown_wool") : corner ? Blk.of("stripped_spruce_wood") : Blk.of("spruce_wood"));
					}
				}
				int tie = base + 15;
				if (tie < leg - 1 && deep == 0) {
					c.set(tie, beamX);
					if (out % 14 == 7) {
						c.set(tie - 1, hanging);
					}
				}
			}
			if (dx == 0 && dz == 10) {
				// The line hangs clear of the tie. It ends over the bob, higher than anyone can reach.
				c.set(base + PEAK - 1, Blk.of("spruce_wood"));
				c.fill(floor + 8, base + PEAK - 2, chain);
				c.set(floor + 7, basket);
			}
		}

		@Override
		public void heads(int cx, int cz, int range, Consumer<BlockPos> into) {
			if (Math.abs(cx - x) > DEEP_HALF + range || Math.abs(cz - z) > DEEP_HALF + range) {
				return;
			}
			for (int step = 0; step <= DEEP_STEPS; step++) {
				for (int along = -DEEP_HALF; along <= DEEP_HALF; along++) {
					if (Math.floorMod(along, STEP) != 0 || !kneels(step, along)) {
						continue;
					}
					for (int side = 0; side < 4; side++) {
						int out = side < 2 ? out(step) : -out(step), hx = x + (side % 2 == 0 ? out : along), hz = z + (side % 2 == 0 ? along : out);
						if (Math.abs(hx - cx) <= range && Math.abs(hz - cz) <= range) {
							into.accept(new BlockPos(hx, floor + step * DEEP_HIGH + 1 + Archers.HEAD_LAYER, hz));
						}
					}
				}
			}
		}

		@Override
		public boolean stillAt(int cx, int cz) {
			return Math.abs(cx - x) <= DEEP_HALF && Math.abs(cz - z) <= DEEP_HALF && roll(cx, cz, 13) < 1 / 60.0;
		}
	}
}
