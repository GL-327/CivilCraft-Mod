package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.IntUnaryOperator;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The open field on top of the pyramid of F11: the flat of the last course, 632 by 632, with the stones for the next one waiting on it in
 * rows. Its lines are set out in red paint. In the middle is a hole in the shape of a ring, and round that everything is ready and nothing
 * is laid. South of it is the third of the low rooms over the chamber, still open to the sky, and along each edge, beside the head of a
 * ramp, is where the stones go that visitors have brought up.
 */
public final class PyramidTop {
	static final int TOP = Pyramid.TOP, FIELD = Pyramid.FIELD;
	/** The hole: how far from the middle its inner and its outer edge are, and how deep it goes before it is only black. */
	public static final double RING_IN = 5.5, RING_OUT = 9.5;
	static final int RING_DEEP = 3;
	/** Stones wait in lots this far apart. */
	static final int LOT = 24;
	/** The floor the keeper comes down to: its middle and half its width. */
	public static final int FLOOR_B = -126, FLOOR_HALF = 46;
	/** The stacks along an edge: how far in their middle is, where the first one is along it and how far it is to the next. */
	public static final int STACK_IN = 11, STACK_FIRST = -180, STACK_APART = 14, STACKS = 9;

	/** The stones of a stack: how long and how high each is, how many lie in one layer and how many layers there are before the next stack is begun. */
	public static final int STONE = 5, STONE_HIGH = 3, LAYER = 4, LAYERS = 15;
	/** How many stones the stacks of one ramp hold between them. */
	public static final int HOLDS = STACKS * LAYERS * LAYER;

	private final Pyramid pyramid;
	private final Pyramid.Palette p;
	private final int base;
	/** How many stones have been brought up each ramp, which somebody else counts. */
	private volatile IntUnaryOperator brought = ramp -> 0;
	private final BlockState air = Blocks.AIR.defaultBlockState(), black = Blk.of("black_concrete"), dark = Blk.of("polished_blackstone"), granite = Blk.of("polished_granite"), raw = Blk.of("granite"),
		logX = Blk.of("stripped_oak_log[axis=x]"), logZ = Blk.of("stripped_oak_log[axis=z]"), post = Blk.of("stripped_oak_log"), plank = Blk.of("oak_slab"), roughStep = Blk.of("sandstone_slab"),
		step = Blk.of("smooth_quartz_slab"), lantern = Blk.of("lantern"), hanging = Blk.of("lantern[hanging=true]"), pot = Blk.of("decorated_pot"), basket = Blk.of("composter"),
		cloth = Blk.of("white_wool"), mat = Blk.of("hay_block"), candle = Blk.of("candle[candles=3,lit=true]"), glow = Blk.of("light[level=12]");

	PyramidTop(Pyramid pyramid, Pyramid.Palette palette) {
		this.pyramid = pyramid;
		this.p = palette;
		this.base = pyramid.base;
	}

	private void set(Column c, int h, BlockState state) {
		c.set(base + TOP + h, state);
	}

	private void fill(Column c, int h0, int h1, BlockState state) {
		c.fill(base + TOP + h0, base + TOP + h1, state);
	}

	private double roll(long a, long b, int salt) {
		return pyramid.roll(a, b, salt);
	}

	// what is kept clear

	/** A place turned back so that its nearest edge is the south one: how far along that edge it is and how far in from it. */
	private static int[] edge(int a, int b) {
		double px = a + 0.5, pz = b + 0.5;
		int side = Pyramid.side(px, pz);
		double along = Pyramid.along(side, px, pz), out = Math.max(Math.abs(px), Math.abs(pz));
		return new int[] {(int) Math.floor(along), (int) Math.floor(FIELD - out)};
	}

	/** Whether nothing may be put down in a square: ways, holes, floors and the strip along each edge where stones are taken. */
	private boolean clear(int a0, int b0, int a1, int b1) {
		int near = nearest(a0, a1), deep = nearest(b0, b1);
		if (near * near + deep * deep < 40 * 40) {
			return true;
		}
		if (a0 < 40 && a1 > -28 && b0 < 60 && b1 > 24 || a0 < FLOOR_HALF && a1 > -FLOOR_HALF && b0 < FLOOR_B + FLOOR_HALF && b1 > FLOOR_B - FLOOR_HALF) {
			return true;
		}
		if (a0 < 22 && a1 > -22 && b1 > PyramidInside.WELL - 10) {
			return true;
		}
		// The red lines through the middle are walked along.
		if (a0 < 5 && a1 > -5 || b0 < 5 && b1 > -5) {
			return true;
		}
		for (int[] at : new int[][] {{a0, b0}, {a1, b0}, {a0, b1}, {a1, b1}}) {
			int[] edge = edge(at[0], at[1]);
			if (edge[1] < 7 || edge[1] < 42 && edge[0] < -96) {
				return true;
			}
		}
		return false;
	}

	private static int nearest(int from, int to) {
		return from > 0 ? from : to < 0 ? -to : 0;
	}

	// laying it

	void lay(Column c, int a, int b) {
		ground(c, a, b);
		stacked(c, a, b);
		double r = Math.hypot(a, b);
		if (r < 40) {
			ring(c, a, b, r);
			return;
		}
		if (pit(c, a, b) || heads(c, a, b)) {
			return;
		}
		int i = Math.floorDiv(a, LOT), j = Math.floorDiv(b, LOT), da = a - i * LOT, db = b - j * LOT;
		if (da >= 3 && da < LOT - 3 && db >= 3 && db < LOT - 3 && !clear(i * LOT + 3, j * LOT + 3, i * LOT + LOT - 4, j * LOT + LOT - 4)) {
			lot(c, i, j, da - 3, db - 3);
		} else if (roll(a, b, 80) < 0.0035 && !clear(a, b, a, b)) {
			set(c, 1, roughStep);
		}
	}

	/** Great stones side by side with mortar between them, sand where one lies lower and the red lines the next course is set out from. */
	private void ground(Column c, int a, int b) {
		int row = Math.floorDiv(b, 5), shift = (int) (7 * roll(row, 3, 81)), stone = Math.floorDiv(a + shift, 7);
		boolean seam = Math.floorMod(b, 5) == 0 || Math.floorMod(a + shift, 7) == 0;
		double drift = Noise.at(pyramid.seed + 82, a, b, 38) + 0.45 * Noise.at(pyramid.seed + 83, a, b, 9);
		int out = Math.max(Math.abs(2 * a + 1), Math.abs(2 * b + 1)) / 2;
		BlockState top = seam ? p.chalk() : roll(stone, row, 84) < 0.12 ? p.casing() : p.core();
		if (drift > 0.62) {
			top = p.sand();
		}
		// The outline of the next course, and two lines through the middle that say where its corners go.
		if (out == FIELD - 5 || (a == 0 || b == 0) && out > 14 && drift < 0.8 || Math.abs(a) == Math.abs(b) && out > 14 && out < 62 && drift < 0.7) {
			top = p.painted();
		}
		set(c, 0, top);
		plans(c, a, b);
	}

	/** Rooms nobody has begun: only their outlines, painted on the stone at full size. */
	private void plans(Column c, int a, int b) {
		int[][] rooms = {{-120, 60, -84, 92}, {-84, 72, -40, 78}, {92, -70, 150, -40}, {64, -58, 92, -52}, {-160, -110, -126, -60}, {110, 120, 176, 128}, {-60, 150, -54, 230}, {40, 170, 88, 214}};
		for (int[] r : rooms) {
			if (a >= r[0] && a <= r[2] && b >= r[1] && b <= r[3] && (a == r[0] || a == r[2] || b == r[1] || b == r[3])) {
				set(c, 0, p.painted());
			}
		}
	}

	// the hole

	private void ring(Column c, int a, int b, double r) {
		if (r >= RING_IN && r < RING_OUT) {
			boolean way = b > 0 && Math.abs(a) <= 1;
			fill(c, -RING_DEEP - 1, -RING_DEEP - 1, black);
			fill(c, -RING_DEEP, 0, air);
			if (way) {
				// Two planks somebody laid across to look at it from the other side.
				set(c, 0, a == 0 ? air : logZ);
				if (a == 0) {
					set(c, 0, logZ);
				}
			}
			// Steps down into it on the east side, for getting out by.
			if (a > 0 && Math.abs(b) <= 1) {
				int out = (int) Math.floor(RING_OUT - r);
				set(c, -Math.min(RING_DEEP, out + 1), dark);
			}
			return;
		}
		if (r < RING_IN) {
			fill(c, -RING_DEEP - 1, -1, dark);
			set(c, 0, r < 1.5 ? p.painted() : p.casing());
			return;
		}
		if (r < RING_OUT + 1.2) {
			fill(c, -RING_DEEP - 1, -1, dark);
			set(c, 0, granite);
			return;
		}
		if (r >= 12.5 && r < 13.6) {
			set(c, 0, p.painted());
		}
		// Twelve stones stand round it that were cut for it. None of them fits.
		double turn = Math.atan2(b, a) / Math.PI * 6 + 12.5;
		int which = Math.floorMod((int) Math.floor(turn), 12);
		double off = (turn - Math.floor(turn) - 0.5) * r * Math.PI / 6;
		if (r >= 29 && r < 30 && Math.abs(Math.abs(a) - 7) < 1 && Math.abs(b) > 9 || r >= 29 && r < 30 && Math.abs(Math.abs(b) - 7) < 1 && Math.abs(a) > 9) {
			if (Math.abs(a) == 7 || Math.abs(b) == 7) {
				set(c, 1, p.casing());
				set(c, 2, candle);
				set(c, 3, glow);
			}
		} else if (which % 3 != 0 && r >= 21 && r < 27 && Math.abs(off) < 2.6) {
			int high = 3 + (which % 3 == 1 ? 0 : 1);
			fill(c, 1, high, roll(which, 1, 85) < 0.4 ? granite : p.casing());
			if (r < 22 && Math.abs(off) < 0.6) {
				set(c, 2, p.marked());
			}
		}
	}

	// the open room

	/** The third of the low rooms, without its roof: two of the nine beams for that lie over it and the rest lie beside it. */
	private boolean pit(Column c, int a, int b) {
		int wide = PyramidInside.LEVEL_WIDE, from = PyramidInside.LEVEL_FROM, to = PyramidInside.LEVEL_TO, floor = PyramidInside.LEVEL_H + PyramidInside.LEVEL_HIGH + 16 - TOP;
		int edge = Math.min(wide - Math.abs(a), Math.min(b - from, to - b));
		if (edge < -9 || a > 40) {
			return false;
		}
		int stairA = a - PyramidInside.STAIR_A, stairB = b - PyramidInside.STAIR_B, hatch = Math.max(Math.abs(stairA), Math.abs(stairB));
		if (hatch <= 4) {
			hatch(c, stairA, stairB, hatch);
			return true;
		}
		int beam = Math.floorMod(a + 22, 5), number = Math.floorDiv(a + 22, 5);
		boolean over = (number == 1 || number == 2) && beam > 0 && edge >= -2;
		if (edge >= 0) {
			fill(c, floor + 1, 0, air);
			// A stair of loose blocks down into it at the west end.
			int down = a + wide;
			if (Math.abs(b - to + 2) <= 1 && down < 5) {
				fill(c, floor + 1, -1 - down, p.core());
				if (-1 - down >= floor + 1) {
					set(c, -down - 1, p.core());
				}
			}
			if (over) {
				set(c, 0, raw);
				set(c, 1, granite);
			} else if (edge == 0 && Math.floorMod(a, 11) == 5) {
				set(c, floor + 1, lantern);
			}
			return true;
		}
		if (over) {
			set(c, 1, granite);
			return true;
		}
		if (edge == -1) {
			set(c, 0, p.casing());
			return true;
		}
		// Seven beams on rollers along the north side, one of them half way in.
		if (b < from - 2 && b >= from - 9 && a > -20 && a < 22) {
			int along = Math.floorMod(a + 20, 14), across = from - 3 - b;
			if (along < 11 && across % 3 != 2) {
				set(c, 1, along % 4 == 1 ? logZ : air);
				set(c, 2, granite);
				set(c, 3, raw);
				return true;
			}
		}
		return true;
	}

	/** The roof over the head of the masons' stair: four posts and a mat. */
	private void hatch(Column c, int da, int db, int r) {
		if (r <= 2) {
			return;
		}
		boolean way = db < 0 && Math.abs(da) <= 1;
		if (r == 3) {
			set(c, 0, p.casing());
			if (!way && !(Math.abs(da) == 3 && Math.abs(db) == 3)) {
				set(c, 1, p.core());
			}
		}
		if (Math.abs(da) == 3 && Math.abs(db) == 3) {
			fill(c, 1, 4, post);
		}
		if (r == 3) {
			set(c, 5, cloth);
			if (da == 0 && db == 3) {
				set(c, 4, hanging);
			}
		} else {
			set(c, 5, cloth);
		}
	}

	// the heads of the shafts

	/** Round the two shafts by the south edge: a white kerb, and over the wet one a frame with a wheel for a bucket nobody has to pull. */
	private boolean heads(Column c, int a, int b) {
		int side = a < 0 ? -1 : 1, da = a - side * PyramidInside.WELL_A, db = b - PyramidInside.WELL, r = Math.max(Math.abs(da), Math.abs(db));
		if (r > 5) {
			return false;
		}
		if (r <= 1) {
			if (da == 0 && side < 0) {
				set(c, 7, logZ);
			}
			return true;
		}
		if (r == 2) {
			set(c, 0, p.casing());
			if (da == 0 && side < 0) {
				set(c, 7, logZ);
			}
			return true;
		}
		set(c, 0, r == 3 ? granite : p.casing());
		if (da == 0 && Math.abs(db) == 3 && side < 0) {
			fill(c, 1, 7, post);
		}
		if (side > 0 && r == 4 && Math.abs(da) == 4 && Math.abs(db) == 4) {
			set(c, 1, p.casing());
			set(c, 2, candle);
			set(c, 3, glow);
		}
		if (side > 0 && r == 3 && (da + db) % 2 == 0) {
			set(c, 0, p.painted());
		}
		return true;
	}

	// the lots

	/** What waits on a square of eighteen by eighteen. */
	private void lot(Column c, int i, int j, int u, int v) {
		double kind = roll(i, j, 86);
		if (kind < 0.40) {
			rows(c, i, j, u, v);
		} else if (kind < 0.52) {
			great(c, i, j, u, v);
		} else if (kind < 0.60) {
			beams(c, i, j, u, v);
		} else if (kind < 0.67) {
			timber(c, i, j, u, v);
		} else if (kind < 0.73) {
			awning(c, u, v);
		} else if (kind < 0.78) {
			mortar(c, i, j, u, v);
		} else if (kind < 0.82) {
			half(c, i, j, u, v);
		}
	}

	/** Four rows of four, three blocks to a side, each on two rollers. One or two have been taken. */
	private void rows(Column c, int i, int j, int u, int v) {
		int x = u / 5, z = v / 5, du = u % 5, dv = v % 5;
		if (x > 3 || z > 3 || du > 2 || dv > 2) {
			return;
		}
		double gone = roll(i * 40L + x, j * 40L + z, 87);
		boolean roller = du != 1;
		if (gone < 0.16) {
			if (roller && gone > 0.07) {
				set(c, 1, logZ);
			}
			return;
		}
		set(c, 1, roller ? logZ : air);
		fill(c, 2, 4, gone < 0.62 ? p.casing() : gone < 0.95 ? p.core() : granite);
		if (dv == 2 && du == 1 && gone > 0.4 && gone < 0.62) {
			set(c, 3, p.marked());
		}
	}

	/** Two stones nobody could have moved, moved here. */
	private void great(Column c, int i, int j, int u, int v) {
		int which = v / 9, dv = v % 9;
		if (which > 1 || dv > 6 || u < 2 || u > 14) {
			return;
		}
		double r = roll(i * 7L + which, j, 88);
		if (r < 0.2 && u > 8) {
			return;
		}
		set(c, 1, u % 3 == 0 ? logZ : air);
		fill(c, 2, 6, r < 0.6 ? p.casing() : p.core());
		if (u == 8 && dv == 6) {
			set(c, 4, p.marked());
		}
		if (u == 14 && dv == 3) {
			set(c, 1, basket);
		}
	}

	private void beams(Column c, int i, int j, int u, int v) {
		if (v % 5 > 2 || v > 13) {
			return;
		}
		boolean end = u == 0 || u == 17;
		if (!end) {
			set(c, 1, u % 4 == 1 ? logZ : air);
			fill(c, 2, 3 + (v / 5 == 1 ? 1 : 0), v % 5 == 1 ? raw : granite);
		}
	}

	private void timber(Column c, int i, int j, int u, int v) {
		if (u >= 2 && u < 14 && v >= 2 && v < 8) {
			int high = v < 4 || v > 5 ? 1 : 2;
			fill(c, 1, high + 1, logX);
		} else if (Math.abs(Math.hypot(u - 5, v - 12) - 2) < 0.7) {
			set(c, 1, p.ropeX().isAir() ? basket : Blk.of("brown_wool"));
		} else if (u > 10 && u < 15 && v > 10 && v < 14 && roll(u + i, v + j, 89) < 0.7) {
			set(c, 1, basket);
		}
	}

	/** Shade, and somewhere to have left your bread. */
	private void awning(Column c, int u, int v) {
		boolean pole = (u == 2 || u == 14) && (v == 3 || v == 9 || v == 14);
		if (pole) {
			fill(c, 1, 4, post);
			set(c, 5, cloth);
			return;
		}
		if (u >= 2 && u <= 14 && v >= 3 && v <= 14) {
			int sag = Math.abs(u - 8) < 4 ? 0 : 1;
			set(c, 4 + sag, u % 4 < 2 ? cloth : Blk.of("light_gray_wool"));
			if (u == 4 && v > 5 && v < 12) {
				set(c, 1, v % 3 == 0 ? pot : mat);
			} else if (u >= 8 && u <= 11 && v >= 7 && v <= 9) {
				set(c, 1, u == 8 || u == 11 ? post : plank);
			} else if (u == 12 && v == 12) {
				set(c, 1, lantern);
			}
		}
	}

	private void mortar(Column c, int i, int j, int u, int v) {
		double heap = 4.6 - Math.hypot(u - 6, v - 7) * 0.85;
		if (heap >= 1) {
			fill(c, 1, (int) heap, p.sand());
		} else if (Math.abs(u - 13) <= 2 && Math.abs(v - 6) <= 2) {
			boolean rim = Math.abs(u - 13) == 2 || Math.abs(v - 6) == 2;
			set(c, 1, rim ? p.brick() : Blk.of("mud"));
		} else if (v == 14 && u % 3 == 0) {
			set(c, 1, pot);
		}
	}

	/** A stone somebody was half way through sawing. */
	private void half(Column c, int i, int j, int u, int v) {
		if (u < 4 || u > 13 || v < 5 || v > 11) {
			return;
		}
		set(c, 1, u % 3 == 1 ? logZ : air);
		fill(c, 2, 6, p.casing());
		if (u == 9) {
			fill(c, 5 - (v % 2), 6, v == 8 ? Blk.of("cut_copper") : air);
		}
	}

	// where the stones go that people bring

	/** Says who counts the stones that people have brought up each ramp. */
	public void count(IntUnaryOperator stones) {
		brought = stones;
	}

	/** Which stack of its ramp a stone goes on, counted from the first one ever brought. */
	public static int stackOf(int stone) {
		return stone % HOLDS / (LAYERS * LAYER);
	}

	/** Every column a stack can take up, as places counted from the middle of the pyramid. */
	public static List<int[]> columns(int ramp, int stack) {
		List<int[]> all = new ArrayList<>();
		for (int da = -1; da <= 2 * STONE; da++) {
			for (int db = -1; db <= 2 * STONE; db++) {
				all.add(turned(ramp, STACK_FIRST - STACK_APART * stack + da, FIELD - STACK_IN + db));
			}
		}
		return all;
	}

	/** Every block of a stone where it lies on its stack: the place from the middle of the pyramid and the height over the desert. */
	public Map<BlockPos, BlockState> laid(int ramp, int stone) {
		int[] seat = seat(ramp, stone);
		int which = stone % HOLDS;
		Map<BlockPos, BlockState> all = new HashMap<>();
		for (int u = 0; u < STONE; u++) {
			for (int v = 0; v < STONE; v++) {
				int[] at = turned(ramp, STACK_FIRST - STACK_APART * stackOf(stone) + seat[0] + u, FIELD - STACK_IN + seat[1] + v);
				for (int h = 0; h < STONE_HIGH; h++) {
					all.put(new BlockPos(at[0], bottom(stone) + h, at[1]), stone(ramp, which, u, v, h));
				}
			}
		}
		return all;
	}

	/** Where in its stack a stone lies. None sits squarely on the one below it, so there are gaps to look through and ledges to stand on. */
	private int[] seat(int ramp, int stone) {
		int which = stone % HOLDS, a = which % LAYER % 2, b = which % LAYER / 2;
		boolean out = roll(ramp, which, 91) < 0.5, aside = out ^ which % (LAYERS * LAYER) / LAYER % 2 == 1;
		return new int[] {a * STONE + (out ? 2 * a - 1 : 0), b * STONE + (aside ? 2 * b - 1 : 0)};
	}

	/** The height of the first block of a stone over the desert. */
	public static int bottom(int stone) {
		return TOP + 1 + stone % (LAYERS * LAYER) / LAYER * STONE_HIGH;
	}

	/** How many stones lie on a stack when so many have been brought. When all of them are full the first is taken down for the next one. */
	static int lying(int stones, int stack) {
		int full = LAYERS * LAYER, now = stones % HOLDS, current = now / full;
		return stack < current ? full : stack == current ? now % full : stones >= HOLDS ? full : 0;
	}

	/** What a stone is made of: mostly casing, now and then a rough one. */
	public BlockState stone(int ramp, int stone) {
		return roll(ramp, stone % HOLDS, 90) < 0.7 ? p.casing() : p.core();
	}

	/** One block of a stone. Some have the mark of the gang that cut them on a side, some a corner that came off on the way. */
	private BlockState stone(int ramp, int stone, int u, int v, int h) {
		double sort = roll(ramp, stone, 93);
		boolean end = u == 0 || u == STONE - 1, side = v == 0 || v == STONE - 1;
		if (sort < 0.35 && h == 1 && (u == 2 && side || v == 2 && end)) {
			return p.marked();
		}
		if (sort > 0.8 && h == STONE_HIGH - 1 && end && side && (u == 0) == (roll(ramp, stone, 94) < 0.5) && (v == 0) == (roll(ramp, stone, 95) < 0.5)) {
			return air;
		}
		return stone(ramp, stone);
	}

	private void stacked(Column c, int a, int b) {
		int[] edge = edge(a, b);
		if (edge[1] < 0 || edge[1] > STACK_IN || edge[0] > STACK_FIRST + 2 * STONE || edge[0] < STACK_FIRST - STACK_APART * STACKS) {
			return;
		}
		// The south side is the head of ramp 0's, and each of the others is a quarter further on.
		int ramp = Math.floorMod(Pyramid.side(a + 0.5, b + 0.5) - 1, 4), stack = Math.floorDiv(STACK_FIRST + 2 * STONE - edge[0], STACK_APART), da = edge[0] - STACK_FIRST + STACK_APART * stack, db = STACK_IN - 1 - edge[1];
		if (stack < 0 || stack >= STACKS || da < -1 || da > 2 * STONE || db < -1 || db > 2 * STONE) {
			return;
		}
		int lies = lying(brought.applyAsInt(ramp), stack);
		for (int i = 0; i < lies; i++) {
			int stone = stack * LAYERS * LAYER + i;
			int[] seat = seat(ramp, stone);
			int u = da - seat[0], v = db - seat[1];
			if (u >= 0 && u < STONE && v >= 0 && v < STONE) {
				for (int h = 0; h < STONE_HIGH; h++) {
					c.set(base + bottom(stone) + h, stone(ramp, stone, u, v, h));
				}
			}
		}
	}

	/** A place on the south side of the field turned to the side a ramp's head is on: ramp 0 the south, 1 the west, 2 the north and 3 the east. */
	public static int[] turned(int ramp, int a, int b) {
		int x = a, z = b;
		for (int i = 0; i < (ramp & 3); i++) {
			int old = x;
			x = -z - 1;
			z = old;
		}
		return new int[] {x, z};
	}
}
