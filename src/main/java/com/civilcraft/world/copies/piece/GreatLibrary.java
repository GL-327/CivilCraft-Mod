package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.piece.LibMat.Pen;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The great hall of D11 The Library: a colonnade 2,000 long and 120 wide, east to west, open to the sky down the middle, with walls of
 * pigeonholes 200 high on both sides. Ten floors of galleries stand 20 apart behind stepped colonnades, stair towers of twenty
 * steps a turn climb inside the walls, and a bridge crosses the open middle at every hundred. A garden court with a causeway and two
 * canals runs down the ground floor. Outside, both long faces are bays of blind arches with shelves at the back of each, the two ends
 * are gates as wide as the court, and the front door stands in the middle of the south side at the foot of one great arch. Everything
 * is a function of the column.
 *
 * <p>{@code ix} counts blocks east of the middle and {@code iz} south of it. {@code d} is the distance in from the nearest long
 * face: 0 to 9 is the wall of shelves, 10 to 34 the galleries and 35 to 59 the open court.
 */
public final class GreatLibrary {
	/** The copy's own blocks, handed over by its land. */
	public record Palette(BlockState ashlar, BlockState frame, BlockState scroll, BlockState scrollTag, BlockState bale, BlockState tile) {
	}

	public static final int HALF = 1000, NORTH = -60, SOUTH = 59, PITCH = 20, ROOF = 200;
	/** The last row of each floor from 1 to 9, counted in from the long face. Floor 0 is the court. */
	static final int[] FRONT = {59, 34, 34, 30, 30, 26, 26, 22, 22, 18};
	public static final int REACHES = 20;
	/** How thick the walls across the two ends are. */
	private static final int GATE = 8;

	private GreatLibrary() {
	}

	/** The hall on a copy's land, its middle 900 to 1,500 blocks out. */
	public static SetPiece hall(long seed, int base, Palette palette) {
		int[] at = SetPiece.spot(seed, 41, 900, 1500);
		return hall(at[0], at[1], base, palette);
	}

	public static SetPiece hall(int x, int z, int base, Palette palette) {
		LibMat m = new LibMat(palette);
		SetPiece.Builder b = SetPiece.at("The Great Hall", x, z, base).apron(64)
			.add(new Rect(x, z, 2000, 120).reaches(8, 215).section((c, at) -> body(c, at, m)));
		b.zone("subject", reachMiddle(5) - 14, 1, 0).zone("thin", 988, 1, -30).zone("post", -940, 1, 0);
		for (int r = 0; r < REACHES; r++) {
			b.zone("desk_" + r, reachMiddle(r) - 14, 1, 0);
		}
		return b.build();
	}

	/** The middle of reach r, counted from the middle of the hall. */
	public static int reachMiddle(int r) {
		return -1000 + 100 * r + 50;
	}

	public static int reachOf(int ix) {
		return Math.clamp(Math.floorDiv(ix + 1000, 100), 0, REACHES - 1);
	}

	/** How many floors of gallery stand over a row, 0 to 9. */
	public static int floors(int d) {
		return d <= 18 ? 9 : d <= 22 ? 8 : d <= 26 ? 6 : d <= 30 ? 4 : d <= 34 ? 2 : 0;
	}

	/** The row the pillars of floor k stand on: where the floor over it ends. */
	static int pillarRow(int k) {
		return k < 9 ? FRONT[k + 1] : 18;
	}

	/** The first block of a stair tower, or {@code Integer.MIN_VALUE}. North towers stand 250 apart from -880 and south ones from -745. */
	public static int towerAt(int ix, boolean north) {
		int off = north ? -880 : -745, k = Math.floorDiv(ix - off, 250);
		if (k < 0 || k > (north ? 7 : 6)) {
			return Integer.MIN_VALUE;
		}
		int s = off + 250 * k;
		return ix - s <= 7 ? s : Integer.MIN_VALUE;
	}

	/** Which bridge a column is in, or -1. Bridge j crosses in the ten blocks that start at -950 + 100 j. */
	public static int bridgeAt(int ix) {
		int j = Math.floorDiv(ix + 950, 100);
		return j >= 0 && j < 20 && Math.floorMod(ix + 950, 100) < 10 ? j : -1;
	}

	/** The floor a bridge is on, 1 to 9. */
	public static int bridgeLevel(int j) {
		return (j * 5 + 2) % 9 + 1;
	}

	// the column

	private static void body(Column c, At at, LibMat m) {
		int ix = (int) Math.round(at.lx), iz = (int) Math.round(at.lz);
		Pen q = new Pen(c, at.base);
		int a = iz + 60, d = Math.min(a, 119 - a);
		boolean north = a < 60;
		q.fill(-4, -1, m.ashlar);
		int end = Math.min(ix + HALF, HALF - 1 - ix);
		if (end < GATE && d > 9) {
			gate(q, m, ix, iz, d, end);
			return;
		}
		int tower = towerAt(ix, north);
		if (d <= 9) {
			if (tower != Integer.MIN_VALUE) {
				tower(q, m, ix - tower, d, north);
			} else {
				wall(q, m, ix, d, north);
			}
			return;
		}
		if (d >= 35) {
			court(q, m, ix, iz, d);
		} else {
			q.set(0, floorBlock(m, ix, d, 0));
			ground(q, m, ix, d);
		}
		int n = floors(d);
		int bridge = bridgeAt(ix);
		for (int k = 1; k <= n; k++) {
			storey(q, m, ix, d, k, bridge);
		}
		if (d <= 18) {
			q.set(ROOF - 1, m.cut);
			q.set(ROOF, floorBlock(m, ix, d, 10));
			roofWalk(q, m, ix, d);
		}
		if (d > 18 && bridge >= 0) {
			span(q, m, ix, d, bridge);
		}
		if (d > 18) {
			screen(q, m, ix, d);
		}
	}

	private static BlockState floorBlock(LibMat m, int ix, int d, int k) {
		int r = reachOf(ix);
		boolean edge = Math.floorMod(ix, 10) == 5;
		return switch ((r + k) % 4) {
			case 0 -> edge || d % 8 == 0 ? m.tile : m.smooth;
			case 1 -> (Math.floorDiv(ix, 3) + d) % 2 == 0 ? m.birch : m.bamboo;
			case 2 -> (Math.floorDiv(ix, 4) + Math.floorDiv(d, 4)) % 2 == 0 ? m.white : m.cut;
			default -> d % 6 == 0 ? m.tile : m.jungle;
		};
	}

	// the wall of shelves and the towers

	/** Bands of carved stone at every floor and a parapet, for the outermost row of a wall. */
	private static void bands(Pen q, LibMat m, BlockState parapet) {
		for (int y = 0; y <= ROOF; y++) {
			int r = Math.floorMod(y, PITCH);
			if (r == 0 || r == 19) {
				q.set(y, m.chis);
			}
		}
		q.set(ROOF + 1, m.cut);
		q.set(ROOF + 2, parapet);
	}

	/** Whether a spot of the outside is in a blind arch. A bay is 20 wide and a storey 20 high, and both count from their own corner. */
	static boolean niche(int in, int r) {
		double t = in - 9.5;
		return Math.abs(t) < 6 && r >= 3 && r <= 11 + (int) Math.sqrt(36 - t * t);
	}

	/** Whether a spot of the south side is in the great arch over the front door, five storeys high. */
	static boolean greatArch(int ix, int y) {
		double t = ix + 0.5;
		return Math.abs(t) < 17 && y >= 1 && y <= 78 + (int) Math.sqrt(17 * 17 - t * t);
	}

	/** Whether a spot is in the front door, which goes right through the wall. */
	static boolean frontDoor(int ix, int y) {
		double t = ix + 0.5;
		return Math.abs(t) < 5 && y >= 1 && y <= 9 + (int) Math.sqrt(25 - t * t);
	}

	/** Every third row and column of a shelf, counted from its middle, is the frame. */
	private static boolean lattice(double fromMiddle, int y) {
		return y % 3 == 0 || ((int) Math.abs(fromMiddle)) % 3 == 2;
	}

	/**
	 * The outside of a wall, {@code depth} blocks in from its face: white pilasters with a blind arch between them on every storey from
	 * {@code from} up, two deep, with shelves at the back as there are inside. {@code bare} storeys have no arch.
	 */
	private static void relief(Pen q, LibMat m, int along, int depth, int from, java.util.function.IntPredicate bare) {
		int in = Math.floorMod(along, PITCH);
		for (int k = from; k <= 9; k++) {
			for (int r = 1; r <= 18; r++) {
				int y = k * PITCH + r;
				if (in < 2 || in > 17) {
					if (depth == 0) {
						q.set(y, m.pillar);
					}
				} else if (bare.test(k)) {
					continue;
				} else if (niche(in, r)) {
					q.set(y, depth < 2 ? m.air : lattice(in - 9.5, r) ? m.frame : scrollAt(m, along, k, r));
				} else if (depth == 0 && (niche(in - 1, r) || niche(in + 1, r) || niche(in, r - 1) || niche(in, r + 1))) {
					q.set(y, m.chis);
				}
			}
		}
	}

	/** The great arch: one shelf 34 wide and 95 high with the front door at its foot. */
	private static void front(Pen q, LibMat m, int ix, int depth) {
		for (int y = 1; y < 5 * PITCH; y++) {
			if (ix < -18 || ix > 17) {
				if (depth == 0) {
					q.set(y, m.pillar);
				}
			} else if (greatArch(ix, y)) {
				boolean jamb = depth == 2 && !frontDoor(ix, y) && (frontDoor(ix - 1, y) || frontDoor(ix + 1, y) || frontDoor(ix, y - 1));
				q.set(y, depth < 2 ? m.air : jamb ? m.gold : lattice(ix + 0.5, y) ? m.frame : scrollAt(m, ix, y / PITCH, y % PITCH));
			} else if (depth == 0) {
				boolean edge = greatArch(ix - 1, y) || greatArch(ix + 1, y) || greatArch(ix, y - 1) || greatArch(ix, y + 1);
				q.set(y, edge ? m.chisQuartz : m.ashlar);
			}
		}
	}

	/** Whether the bay a column is in holds a stair tower, or a door to a reading room when {@code doors}. */
	private static boolean taken(int ix, boolean north, boolean doors) {
		int from = ix - Math.floorMod(ix, PITCH);
		for (int x = from; x < from + PITCH; x++) {
			if (doors ? doorX(x) : towerAt(x, north) != Integer.MIN_VALUE) {
				return true;
			}
		}
		return false;
	}

	/** An end of the hall: a wall across the galleries on each side and between them a gate as wide as the court, arched over under the roof. */
	private static void gate(Pen q, LibMat m, int ix, int iz, int d, int end) {
		if (d < 35) {
			q.fill(0, ROOF + 1, m.ashlar);
			if (end == 0) {
				bands(q, m, m.wallZ);
			}
			if (end <= 2) {
				relief(q, m, d - 12, end, 0, k -> false);
			}
			return;
		}
		double c = Math.abs(iz + 0.5);
		int top = 150 + (int) Math.sqrt(Math.max(0, 25 * 25 - c * c));
		q.set(0, (Math.floorDiv(ix, 2) + Math.floorDiv(iz, 2)) % 2 == 0 ? m.tile : m.smooth);
		q.fill(top, ROOF + 1, m.ashlar);
		if (end == 0 || end == GATE - 1) {
			q.fill(top, top + 2, m.chisQuartz);
			q.set(ROOF - 1, m.chis);
			q.set(ROOF, m.chis);
		}
		if (end == 0) {
			q.set(ROOF + 1, m.cut);
			q.set(ROOF + 2, m.wallZ);
		}
	}

	private static void wall(Pen q, LibMat m, int ix, int d, boolean north) {
		q.fill(0, ROOF + 1, m.ashlar);
		boolean middle = !north && ix >= -PITCH && ix < PITCH;
		if (d == 0) {
			bands(q, m, m.wallX);
		}
		if (d <= 2) {
			boolean tower = taken(ix, north, false), door = taken(ix, north, true);
			relief(q, m, ix, d, middle ? 5 : 0, k -> tower || k == 0 && door);
			if (middle) {
				front(q, m, ix, d);
			}
		}
		int end = Math.min(ix + HALF, HALF - 1 - ix);
		if (end < GATE) {
			// The corner of an end gate is stone all through.
			if (end == 0 && d > 0) {
				bands(q, m, m.wallZ);
			}
			return;
		}
		shelves(q, m, ix, d, north);
		if (middle) {
			for (int y = 1; frontDoor(ix, y); y++) {
				q.set(y, m.air);
			}
			if (frontDoor(ix, 1)) {
				q.set(0, m.tile);
			}
		}
	}

	/** The inner side of the wall, the walk along its top and the doors to the reading rooms. */
	private static void shelves(Pen q, LibMat m, int ix, int d, boolean north) {
		if (d == 1) {
			q.set(ROOF + 1, m.cut);
			q.set(ROOF + 2, m.wallX);
		}
		if (d >= 2 && d <= 7) {
			q.set(ROOF + 1, m.air);
		}
		if (doorX(ix)) {
			for (int y = 1; y <= 9; y++) {
				q.set(y, y >= 8 && Math.abs(doorMid(ix)) >= 2 ? m.ashlar : m.air);
			}
			q.set(0, m.tile);
		} else if (d == 0 && Math.abs(doorMid(ix)) == 4) {
			q.fill(1, 9, m.chis);
		}
		if (d == 0 && Math.abs(doorMid(ix)) <= 4) {
			q.set(10, m.chis);
		}
		if (d >= 8) {
			face(q, m, ix, d, north);
		}
	}

	/** Whether a column is in the doorway to a reading room. Rooms are 133 apart with their doors in the middle of each. */
	static boolean doorX(int ix) {
		return Math.abs(doorMid(ix)) <= 3;
	}

	static int doorMid(int ix) {
		double size = 2000.0 / 15, u = ix + 1000.0;
		int j = (int) Math.floor(u / size);
		double in = u - j * size;
		return (int) Math.floor(in) - 14 - 52;
	}

	/** The two outer planes of the shelves: pigeonholes two high and two wide with a frame between and a scroll at the back of each. */
	private static void face(Pen q, LibMat m, int ix, int d, boolean north) {
		int c3 = Math.floorMod(ix, 3);
		boolean ladder = d == 9 && Math.floorMod(ix, 40) == 21;
		for (int k = 0; k <= 9; k++) {
			int y0 = k * PITCH;
			if (k > 0) {
				q.set(y0, m.frame);
			}
			for (int r = 1; r <= 18; r++) {
				int pr = r - 1;
				boolean frame = pr % 3 == 2 || r == 18 || c3 == 2;
				if (k == 0 && doorX(ix) && r <= 9) {
					continue;
				}
				if (frame) {
					q.set(y0 + r, m.frame);
				} else if (d == 8) {
					q.set(y0 + r, scrollAt(m, ix, k, r));
				} else {
					int h = LibMat.roll(ix / 3, k, r / 3, 40);
					boolean lower = pr % 3 == 0;
					q.set(y0 + r, lower && h == 0 ? m.pottedFern : lower && h == 1 ? m.pottedAzalea : m.air);
				}
				if (ladder && r <= 17) {
					q.set(y0 + r, north ? m.ladderS : m.ladderN);
				}
			}
			q.set(y0 + 19, m.cut);
			if (d == 9 && !ladder) {
				q.set(y0 + 16, m.frame);
			}
		}
	}

	private static BlockState scrollAt(LibMat m, int ix, int k, int r) {
		int h = LibMat.roll(ix / 3, k * 7 + r / 3, 5, 12);
		return h == 0 ? m.ashlar : h < 3 ? m.scrollTag : m.scroll;
	}

	private static final int[][] PATH = {{3, 7}, {4, 7}, {5, 7}, {6, 7}, {6, 6}, {6, 5}, {6, 4}, {6, 3}, {6, 2}, {5, 2}, {4, 2}, {3, 2}, {2, 2}, {1, 2}, {1, 3}, {1, 4}, {1, 5}, {1, 6}, {1, 7}, {2, 7}};

	private static int ring(int xo, int dd) {
		for (int p = 0; p < PATH.length; p++) {
			if (PATH[p][0] == xo && PATH[p][1] == dd) {
				return p;
			}
		}
		return -1;
	}

	/** The facing of the step at ring cell p, which is the way up. {@code north} says whether d grows to the south. */
	static String stepFacing(int p, boolean north) {
		int[] a = PATH[p], b = PATH[(p + 1) % 20];
		int ex = b[0] - a[0], ed = b[1] - a[1];
		return ex > 0 ? "east" : ex < 0 ? "west" : (ed > 0) == north ? "south" : "north";
	}

	/** A stair tower inside the wall: a spiral of twenty steps a floor round a core, with a door onto every gallery. */
	private static void tower(Pen q, LibMat m, int xo, int dd, boolean north) {
		q.fill(0, ROOF + 7, m.ashlar);
		int p = ring(xo, dd);
		boolean core = xo >= 2 && xo <= 5 && dd >= 3 && dd <= 6;
		boolean door = (xo == 3 || xo == 4) && (dd == 8 || dd == 9);
		if (core) {
			for (int y = 5; y <= ROOF; y += 10) {
				if (xo == 2 || xo == 5 || dd == 3 || dd == 6) {
					q.set(y, m.sea);
				}
			}
			return;
		}
		if (p >= 0) {
			q.fill(1, ROOF + 5, m.air);
			BlockState step = m.stairs("sandstone", stepFacing(p, north), "bottom");
			for (int k = 0; k <= 9; k++) {
				q.set(k * PITCH + p, step);
			}
			if (p > 0) {
				q.fill(0, p - 1, m.ashlar);
			}
			if (p == 0) {
				q.set(ROOF, m.tile);
			}
			if (xo == 3 && dd == 7) {
				q.set(ROOF + 5, m.hung);
			}
			return;
		}
		if (door) {
			for (int k = 0; k <= 10; k++) {
				q.set(k * PITCH, m.tile);
				q.fill(k * PITCH + 1, k * PITCH + 4, m.air);
			}
			return;
		}
		if (dd <= 1 && (xo == 3 || xo == 4)) {
			for (int k = 0; k <= 9; k++) {
				q.fill(k * PITCH + 8, k * PITCH + 11, m.bars);
			}
		}
	}

	// floors, colonnades and the court

	private static void storey(Pen q, LibMat m, int ix, int d, int k, int bridge) {
		int y = k * PITCH, row = pillarRow(k), front = FRONT[k];
		q.set(y - 1, m.cut);
		q.set(y, floorBlock(m, ix, d, k));
		int in = Math.floorMod(ix, 10);
		boolean gate = bridge >= 0 && bridgeLevel(bridge) == k && in >= 3 && in <= 8;
		if (d == row - 1 || d == row) {
			colonnade(q, m, y, in, d == row && front == row, gate);
		} else if (d > row && d <= front) {
			if (d == front && !gate) {
				q.set(y + 1, in == 5 ? m.wallPost : m.wallX);
				if (in == 5) {
					q.set(y + 2, m.lantern);
				}
			}
		} else if (d < row - 1) {
			furniture(q, m, ix, d, k, row);
		}
	}

	private static void colonnade(Pen q, LibMat m, int y, int in, boolean rail, boolean gate) {
		if (in < 2) {
			q.fill(y + 1, y + 18, m.pillar);
			q.set(y + 1, m.chis);
			q.set(y + 18, m.chis);
			return;
		}
		double t = in - 5.5;
		int top = 12 + (int) Math.round(Math.sqrt(Math.max(0, 4.2 * 4.2 - t * t)));
		q.fill(y + top + 1, y + 18, m.ashlar);
		if (rail && !gate) {
			q.set(y + 1, m.wallX);
		}
	}

	private static void furniture(Pen q, LibMat m, int ix, int d, int k, int row) {
		int y = k * PITCH, rel = row - 2 - d, r = reachOf(ix);
		int spaced = Math.floorMod(ix, 30);
		if (d == 10 && Math.floorMod(ix, 12) == 6) {
			q.set(y + 1, m.lecternN);
			return;
		}
		if (Math.floorMod(ix, 10) == 5 && d == 12 + (k % 3)) {
			q.fill(y + 16, y + 18, m.chain);
			q.set(y + 15, m.hung);
		}
		if (row < 24) {
			return;
		}
		int style = (r + k) % 6;
		if (rel >= 4 && rel <= 5 && spaced >= 3 && spaced <= 26 && style < 4) {
			q.set(y + 1, style == 1 ? m.mosaicSlab : style == 2 ? m.spruceSlab : m.birchSlab);
			if (spaced % 8 == 5 && rel == 4) {
				q.set(y + 2, m.candle);
			}
		} else if ((rel == 3 || rel == 6) && spaced >= 3 && spaced <= 26 && style < 4 && spaced % 3 != 0) {
			q.set(y + 1, m.stairs("birch", rel == 3 ? "south" : "north", "bottom"));
		} else if (style == 4 && rel >= 3 && rel <= 4 && spaced % 3 == 0) {
			q.set(y + 1, m.lecternE);
		} else if (style == 5 && rel == 5 && spaced < 24 && spaced % 6 < 4) {
			q.fill(y + 1, y + 3, m.bookshelf);
		}
	}

	private static void ground(Pen q, LibMat m, int ix, int d) {
		int row = pillarRow(0);
		if (d == row - 1 || d == row) {
			colonnade(q, m, 0, Math.floorMod(ix, 10), false, false);
		} else if (d < row - 1) {
			furniture(q, m, ix, d, 0, row);
		}
	}

	private static void court(Pen q, LibMat m, int ix, int iz, int d) {
		double c = Math.abs(iz + 0.5);
		int r = reachOf(ix);
		int bed = Math.floorMod(ix, 20);
		if (c < 3.2) {
			q.set(0, m.tile);
			if (Math.floorMod(ix, 16) == 8 && c > 2) {
				q.fill(1, 3, m.jungleFence);
				q.set(4, m.lantern);
			}
		} else if (c < 11.5) {
			boolean cross = Math.floorMod(ix, 40) >= 18 && Math.floorMod(ix, 40) <= 21;
			if (cross) {
				q.set(0, m.smooth);
			} else {
				q.set(0, m.air);
				q.set(-1, m.water);
				q.set(-2, m.tile);
				if (Math.floorMod(ix * 7 + iz * 3, 11) == 0) {
					q.set(0, m.lily);
				}
			}
		} else if (c < 12.5 || c >= 23.5 || bed >= 16) {
			q.set(0, m.tile);
		} else {
			q.set(0, plot(m, r));
			plants(q, m, r, ix, iz);
		}
		feature(q, m, ix, iz, r);
	}

	private static BlockState plot(LibMat m, int r) {
		return switch (r % 5) {
			case 0 -> m.coarse;
			case 1 -> m.podzol;
			case 2 -> m.moss;
			case 3 -> m.dirt;
			default -> m.grass;
		};
	}

	private static void plants(Pen q, LibMat m, int r, int ix, int iz) {
		int h = LibMat.roll(ix, iz, r, 100);
		switch (r % 8) {
			case 0 -> q.set(1, h < 60 ? m.fern : m.air);
			case 1 -> {
				// Papyrus stands in rows with a ditch between every two of them.
				int bed = Math.floorMod(ix, 20);
				if (bed % 3 == 1) {
					q.set(0, m.water);
					q.set(1, h < 12 ? m.lily : m.air);
				} else if (bed < 15) {
					q.fill(1, 1 + h % 3, h < 50 ? m.cane : m.air);
				}
			}
			case 2 -> q.set(1, h < 20 ? m.floweringAzalea : h < 50 ? m.azalea : m.air);
			case 3 -> q.set(1, h < 40 ? m.cornflower : h < 70 ? m.allium : m.air);
			case 4 -> q.set(1, h < 50 ? m.poppy : h < 80 ? m.dandelion : m.air);
			case 5 -> q.set(1, h < 50 ? m.mossCarpet : m.air);
			case 6 -> q.set(1, h < 60 ? m.tuft : m.air);
			default -> q.set(1, h < 40 ? m.azureBluet : m.air);
		}
	}

	/** One thing in the middle of each reach. */
	private static void feature(Pen q, LibMat m, int ix, int iz, int r) {
		int rx = ix - reachMiddle(r);
		double rr = Math.hypot(rx, iz + 0.5);
		if (rr > 9.5) {
			return;
		}
		switch (r % 5) {
			case 0 -> {
				if (rr <= 8) {
					q.set(0, rr > 7 ? m.cut : m.tile);
					q.set(1, rr > 7 ? m.cutSlab : m.air);
				}
				if (rr <= 1.5) {
					q.fill(1, 9, m.pillar);
					q.set(10, m.sea);
				}
			}
			case 1 -> {
				if (rr <= 6) {
					q.set(0, Math.abs(rr - 5) < 0.6 ? m.gold : m.tile);
				}
				if (rr <= 1.5) {
					q.fill(1, 14, m.cut);
				}
			}
			case 2 -> {
				if (rr <= 6) {
					q.set(0, m.moss);
					q.set(1, m.air);
				}
				if (rr <= 1.2) {
					q.fill(1, 9, m.oakLog);
				} else if (rr <= 5) {
					int top = 9 + (int) Math.round(Math.sqrt(Math.max(0, 25 - rr * rr)));
					q.fill(8, top, LibMat.roll(ix, iz, 2, 4) == 0 ? m.floweringLeaves : m.azaleaLeaves);
				}
			}
			case 3 -> {
				double h = 30.0 * Math.max(0, 1 - rr / 3.6);
				q.fill(1, (int) h, m.chis);
				if (rr <= 3.6) {
					q.set(0, m.cut);
				}
			}
			default -> {
				if (rr <= 7) {
					q.set(0, rr > 5.5 ? m.cut : m.tile);
					q.set(1, m.air);
				}
				if (Math.abs(rr - 6) < 0.7) {
					q.fill(1, 3, m.wallPost);
				}
				if (rr <= 1) {
					q.fill(1, 3, m.chis);
					q.set(4, m.sea);
				}
			}
		}
	}

	private static void roofWalk(Pen q, LibMat m, int ix, int d) {
		if (d == 18) {
			q.set(ROOF + 1, m.wallX);
		}
		if (d == 14 && Math.floorMod(ix, 14) == 0) {
			q.fill(ROOF + 1, ROOF + 3, m.jungleFence);
			q.set(ROOF + 4, m.lantern);
		}
		if (d == 12 && Math.floorMod(ix, 14) == 7) {
			q.set(ROOF + 1, m.pottedFern);
		}
	}

	private static void span(Pen q, LibMat m, int ix, int d, int j) {
		int in = Math.floorMod(ix, 10), y = bridgeLevel(j) * PITCH, front = FRONT[bridgeLevel(j)];
		if (in < 3 || in > 8 || d <= front) {
			return;
		}
		double t = (d - front) / (59.5 - front);
		int under = (int) Math.round(5 * (1 - t) * (1 - t));
		q.set(y, m.smooth);
		for (int i = 1; i <= under; i++) {
			q.set(y - i, i == under ? m.chis : m.cut);
		}
		if (in == 3 || in == 8) {
			q.set(y + 1, m.wallZ);
			if (d % 12 == 0) {
				q.set(y + 2, m.lantern);
			}
		}
	}

	/** Slatted shades over the middle of each reach, so the sun falls in bars. */
	private static void screen(Pen q, LibMat m, int ix, int d) {
		int in = Math.floorMod(ix, 100);
		if (in >= 60 && Math.floorMod(ix, 3) == 0 && d <= 50) {
			q.set(ROOF - 1, m.trapdoor);
		}
	}
}
