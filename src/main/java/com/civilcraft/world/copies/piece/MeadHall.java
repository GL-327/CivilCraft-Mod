package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The great hall of G2 Valhalla: 400 long and 120 wide, east to west, under a roof of shields that rises
 * to 60. From the east end in: the forecourt with the raven's post, the sign door that nobody opens, a gate court, the nave with
 * its feast floor, two galleries a side on two levels with stairs up, the wrong doors along both walls, an antechamber with the
 * well and the offering bowl and the round room with the podium and the six rune stones. The yard lies outside the south wall.
 * Everything is a function of the column, so it comes out the same whichever chunk is asked for first.
 *
 * <p>Along the hall {@code ix} counts blocks east from its middle and {@code iz} blocks south, which are the spots the zones are
 * given in. North and south walls are 3 thick at {@code iz} -60 to -58 and 57 to 59.
 */
public final class MeadHall {
	/** The blocks that belong to the copy itself. */
	public record Palette(BlockState stone, BlockState shield, BlockState turf, BlockState ash) {
	}

	public static final int WEST = -200, EAST = 199, NORTH = -60, SOUTH = 59;
	/** The floors of the two galleries above the nave floor, the eaves and the ridge. */
	public static final int L1 = 16, L2 = 38, EAVE = 48, RIDGE = 60;
	/** Where the gate court, the east screen and the west screen are. */
	public static final int COURT = 165, SCREEN = 161, WSCREEN = -103;
	/** The round room: its middle and how far across its floor reaches from there. */
	public static final int DRUM_X = -174, DRUM_IN = 20;
	/** The pit the leap lands in, the spot over it, the bench with the purse, the offering bowl and the well. */
	public static final int POOL_X = 64, POOL_Z = -39, EDGE_Z = -44, TABLE_X = -76, TABLE_Z = -15, BOWL_X = -148, WELL_X = -126, WELL_Z = -14;
	/** The yard outside the south wall: its middle, where the two fighters loop. */
	public static final int YARD_X = 115, YARD_Z = 91;
	/** Where each flight of stairs starts. Three on each side. */
	static final int[] TOWERS = {-60, 20, 130};
	/** The table rows of the feast, by the row's middle. */
	private static final int[] TABLES = {-31, -17, 16, 30};

	private MeadHall() {
	}

	/** The hall on a copy's land, its middle 500 to 900 blocks out from the middle of the world. */
	public static SetPiece hall(long seed, int base, Palette palette) {
		int[] at = SetPiece.spot(seed, 31, 500, 900);
		return hall(at[0], at[1], base, palette);
	}

	public static SetPiece hall(int x, int z, int base, Palette palette) {
		Mat m = new Mat(palette);
		SetPiece.Builder b = SetPiece.at("The Hall", x, z, base).apron(64)
			.add(new Rect(x, z, 400, 120).reaches(10, 64).section((c, at) -> body(c, at, m)))
			.add(new Rect(x + 217, z, 33, 101).reaches(1, 8).section((c, at) -> forecourt(c, at, m)))
			.add(new Rect(x + YARD_X, z + 91, 151, 61).reaches(1, 8).section((c, at) -> yard(c, at, m)))
			.zone("subject", 202, 1, 0).zone("door", 200, 1, 0).zone("thin", 0, 1, 0).zone("post", -120, 1, 18)
			.zone("podium", DRUM_X, 3, 0).zone("leap_edge", POOL_X, L2 + 1, EDGE_Z).zone("leap_pool", POOL_X, -3, POOL_Z)
			.zone("wolf", 176, 1, 66).zone("raven", 212, 4, -30).zone("pair", YARD_X, 1, YARD_Z)
			.zone("table", TABLE_X, 1, TABLE_Z).zone("bowl", BOWL_X, 2, 0).zone("well", WELL_X, 2, WELL_Z + 2);
		for (int k = 1; k <= 6; k++) {
			int[] spot = runeSpot(k);
			b.zone("rune_" + k, spot[0], 1, spot[1]);
		}
		return b.build();
	}

	// shapes and numbers

	/** The middle of the k-th rune stone, counted from the room's middle, k from 1 to 6. */
	static int[] runeStone(int k) {
		double a = Math.toRadians(30 + 60 * (k - 1));
		return new int[] {DRUM_X + (int) Math.round(13 * Math.cos(a)), (int) Math.round(13 * Math.sin(a))};
	}

	/** The spot in front of the k-th rune stone, nearer the podium, where its rune is shown. */
	static int[] runeSpot(int k) {
		double a = Math.toRadians(30 + 60 * (k - 1));
		return new int[] {DRUM_X + (int) Math.round(10.5 * Math.cos(a)), (int) Math.round(10.5 * Math.sin(a))};
	}

	/** The height of the roof's top at a column across the hall. */
	public static int roofY(int iz) {
		return EAVE + (int) Math.round(12 * (1 - Math.abs(iz + 0.5) / 57.0));
	}

	/** Blocks in from the nearest long wall, over the hall's inside: 0 to 13 is a gallery, 14 on is the nave. */
	static int band(int iz) {
		return Math.min(iz + 57, 56 - iz);
	}

	private static double drumR(int ix, int iz) {
		return Math.hypot(ix - DRUM_X, iz);
	}

	/**
	 * How far a column is from the middle of the nearest door of a long wall, in blocks. The north wall has 14 bays over the
	 * nave and the south 13 over a shorter stretch that starts 10 in, so each south door sits between two north doors.
	 */
	static double doorOffset(int ix, boolean north) {
		double start = north ? 0 : 10, length = north ? 260.0 / 14 : 240.0 / 13;
		double in = ix + 99.5 - start, bay = Math.floor(in / length);
		if (ix < -99 || ix > 160 || bay < 0 || bay >= (north ? 14 : 13)) {
			return 99;
		}
		return Math.abs(in - (bay + 0.5) * length);
	}

	private static int hash(int a, int b, int c) {
		int x = a * 374761393 + b * 668265263 + c * 1442695041;
		x = (x ^ (x >>> 13)) * 1274126177;
		return x ^ (x >>> 16);
	}

	private static int roll(int a, int b, int c, int of) {
		return Math.floorMod(hash(a, b, c), of);
	}

	// blocks

	/** One column being laid: its blocks are set from the hall's own ground. */
	private static final class Pen {
		final Column c;
		final int y0, ix, iz;

		Pen(Column c, int y0, int ix, int iz) {
			this.c = c;
			this.y0 = y0;
			this.ix = ix;
			this.iz = iz;
		}

		void set(int dy, BlockState s) {
			c.set(y0 + dy, s);
		}

		void fill(int from, int to, BlockState s) {
			c.fill(y0 + from, y0 + to, s);
		}

		BlockState get(int dy) {
			return c.get(y0 + dy);
		}
	}

	private static final class Mat {
		final BlockState air = Blk.of("air"), stone, shield, turf, ash, water = Blk.of("water");
		final BlockState slate = Blk.of("polished_blackstone"), brick = Blk.of("polished_blackstone_bricks"), chis = Blk.of("chiseled_polished_blackstone"),
			gild = Blk.of("gilded_blackstone"), black = Blk.of("blackstone"), basalt = Blk.of("smooth_basalt"), deep = Blk.of("polished_deepslate"),
			tile = Blk.of("deepslate_tiles"), dbrick = Blk.of("deepslate_bricks"), crack = Blk.of("cracked_deepslate_bricks"),
			oak = Blk.of("dark_oak_planks"), spruce = Blk.of("spruce_planks"), log = Blk.of("dark_oak_log[axis=y]"), logX = Blk.of("dark_oak_log[axis=x]"),
			logZ = Blk.of("dark_oak_log[axis=z]"), strip = Blk.of("stripped_dark_oak_log[axis=y]"), stripX = Blk.of("stripped_dark_oak_log[axis=x]"),
			stripZ = Blk.of("stripped_dark_oak_log[axis=z]"), gold = Blk.of("gold_block"), red = Blk.of("red_wool"), yellow = Blk.of("yellow_wool"),
			brown = Blk.of("brown_wool"), gray = Blk.of("gray_wool"), face = Blk.of("terracotta"), redClay = Blk.of("red_terracotta"),
			lantern = Blk.of("lantern[hanging=false]"), hung = Blk.of("lantern[hanging=true]"), soulLantern = Blk.of("soul_lantern[hanging=false]"),
			chain = Blk.of("iron_chain"), camp = Blk.of("campfire[lit=true]"), barrel = Blk.of("barrel[facing=up]"), hay = Blk.of("hay_block[axis=y]"),
			cauldron = Blk.of("cauldron"), boar = Blk.of("brown_terracotta"), candle = Blk.of("candle[candles=3,lit=true]"), plate = Blk.of("white_carpet"),
			slabTop = Blk.of("dark_oak_slab[type=top]"), bench = Blk.of("spruce_slab[type=bottom]"), slateSlab = Blk.of("polished_blackstone_slab[type=bottom]"),
			fenceX = Blk.of("dark_oak_fence[east=true,west=true]"), fenceZ = Blk.of("dark_oak_fence[north=true,south=true]"), fence = Blk.of("dark_oak_fence"),
			wall = Blk.of("polished_blackstone_wall"), bars = Blk.of("iron_bars[east=true,west=true,north=true,south=true]"),
			ladderN = Blk.of("ladder[facing=south]"), ladderS = Blk.of("ladder[facing=north]"), mud = Blk.of("packed_mud"), coarse = Blk.of("coarse_dirt"),
			gravel = Blk.of("gravel"), spruceLog = Blk.of("stripped_spruce_log[axis=y]"), spruceX = Blk.of("stripped_spruce_log[axis=x]"),
			sprucePost = Blk.of("spruce_fence"), shroom = Blk.of("shroomlight"), grind = Blk.of("grindstone[face=floor,facing=north]"),
			stairE = Blk.of("deepslate_tile_stairs[facing=east,half=bottom,shape=straight]"),
			stairW = Blk.of("deepslate_tile_stairs[facing=west,half=bottom,shape=straight]"),
			doorNL = Blk.of("dark_oak_door[facing=south,half=lower,hinge=left,open=false]"), doorNU = Blk.of("dark_oak_door[facing=south,half=upper,hinge=left,open=false]"),
			doorNLr = Blk.of("dark_oak_door[facing=south,half=lower,hinge=right,open=false]"), doorNUr = Blk.of("dark_oak_door[facing=south,half=upper,hinge=right,open=false]"),
			doorSL = Blk.of("dark_oak_door[facing=north,half=lower,hinge=left,open=false]"), doorSU = Blk.of("dark_oak_door[facing=north,half=upper,hinge=left,open=false]"),
			doorSLr = Blk.of("dark_oak_door[facing=north,half=lower,hinge=right,open=false]"), doorSUr = Blk.of("dark_oak_door[facing=north,half=upper,hinge=right,open=false]"),
			doorEL = Blk.of("dark_oak_door[facing=west,half=lower,hinge=left,open=false]"), doorEU = Blk.of("dark_oak_door[facing=west,half=upper,hinge=left,open=false]"),
			doorELr = Blk.of("dark_oak_door[facing=west,half=lower,hinge=right,open=false]"), doorEUr = Blk.of("dark_oak_door[facing=west,half=upper,hinge=right,open=false]");

		Mat(Palette p) {
			this.stone = p.stone();
			this.shield = p.shield();
			this.turf = p.turf();
			this.ash = p.ash();
		}
	}

	// the hall

	private static void body(Column c, At at, Mat m) {
		int ix = (int) Math.round(at.lx), iz = (int) Math.round(at.lz);
		Pen q = new Pen(c, at.base, ix, iz);
		if (ix > EAST || iz > SOUTH) {
			edge(q, m);
			return;
		}
		boolean wall = iz <= NORTH + 2 || iz >= SOUTH - 2 || ix <= WEST + 2 || ix >= EAST - 2;
		if (wall) {
			wall(q, m);
		} else if (ix >= COURT) {
			court(q, m);
		} else if (ix >= SCREEN) {
			screen(q, m);
		} else {
			floor(q, m);
			if (band(iz) <= 13) {
				gallery(q, m);
			} else if (ix >= -99) {
				nave(q, m);
			} else if (ix >= WSCREEN) {
				westScreen(q, m);
			} else {
				west(q, m);
			}
		}
		if (ix <= SCREEN + 3 && iz >= NORTH && iz <= SOUTH) {
			roof(q, m);
		}
		if (!wall && ix < SCREEN && band(iz) <= 13) {
			for (int a : TOWERS) {
				tower(q, m, a);
			}
		}
	}

	/** The columns just outside the walls that belong to the hall's ground: the threshold and the yard's first row. */
	private static void edge(Pen q, Mat m) {
		if (q.ix == 200 && q.iz >= NORTH && q.iz <= SOUTH) {
			q.set(0, Math.abs(q.iz + 0.5) < 3.5 ? m.redClay : m.slate);
			if (q.iz == -17 || q.iz == 0 || q.iz == 16) {
				q.set(33, m.logX);
			}
		} else if (q.iz == 60 && q.ix >= 40 && q.ix <= 190) {
			q.set(0, yardGround(q.ix, q.iz, m));
		}
	}

	// the floor

	private static void floor(Pen q, Mat m) {
		int ix = q.ix, iz = q.iz, n = band(iz);
		double r = drumR(ix, iz);
		BlockState f;
		if (r <= DRUM_IN + 0.5) {
			f = drumFloor(ix, iz, r, m);
		} else if (n <= 13) {
			int k = roll(ix, iz, 1, 9);
			f = Math.floorMod(ix, 10) < 2 ? m.slate : n == 13 ? m.brick : k == 0 ? m.crack : k < 3 ? m.tile : m.dbrick;
		} else if (ix >= -99) {
			f = naveFloor(ix, iz, m);
		} else if (ix >= WSCREEN) {
			f = m.brick;
		} else {
			boolean checker = (Math.floorDiv(ix, 6) + Math.floorDiv(iz, 6)) % 2 == 0;
			f = Math.abs(iz) <= 4 && ix > DRUM_X ? m.redClay : Math.abs(iz) == 5 && ix > DRUM_X ? m.gild : checker ? m.deep : m.tile;
		}
		q.set(0, f);
	}

	private static BlockState naveFloor(int ix, int iz, Mat m) {
		if (iz >= -3 && iz <= 2) {
			return iz == -3 || iz == 2 ? m.brick : Math.floorMod(ix, 12) == 5 && iz == -1 ? m.gild : m.redClay;
		}
		for (int t : TABLES) {
			if (Math.abs(iz - t) <= 2) {
				return Math.floorMod(ix, 12) <= 9 ? m.spruce : m.deep;
			}
		}
		if ((iz >= -9 && iz <= -8) || (iz >= 7 && iz <= 8)) {
			return m.black;
		}
		boolean checker = ((ix >> 2) + (iz >> 2)) % 2 == 0;
		int k = roll(ix, iz, 2, 14);
		return Math.floorMod(ix, 12) >= 10 ? m.slate : k == 0 ? m.crack : checker ? m.deep : m.tile;
	}

	private static BlockState drumFloor(int ix, int iz, double r, Mat m) {
		double angle = Math.toDegrees(Math.atan2(iz, ix - DRUM_X));
		boolean ray = Math.abs(Math.floorMod((int) Math.round(angle + 360), 60) - 30) <= 1 && r > 4.5 && r < 17;
		if (r <= 4.5) {
			return m.slate;
		} else if (r > 18.5 || (r > 12 && r <= 13)) {
			return r > 18.5 && r <= 19.5 ? m.gild : m.slate;
		} else if (ray) {
			return m.gild;
		}
		return Math.floorMod((int) Math.floor((angle + 360) / 30), 2) == 0 ? m.deep : m.tile;
	}

	// the walls

	private static void wall(Pen q, Mat m) {
		int ix = q.ix, iz = q.iz;
		boolean facade = ix >= EAST - 2, court = !facade && ix >= COURT, endWall = ix <= WEST + 2;
		boolean north = iz <= NORTH + 2, south = iz >= SOUTH - 2;
		int layer = 9;
		if (north) {
			layer = Math.min(layer, iz - NORTH);
		}
		if (south) {
			layer = Math.min(layer, SOUTH - iz);
		}
		if (facade) {
			layer = Math.min(layer, EAST - ix);
		}
		if (endWall) {
			layer = Math.min(layer, ix - WEST);
		}
		int top = facade ? facadeTop(iz) : court ? 26 : roofY(iz);
		q.set(0, m.slate);
		for (int y = 1; y <= top; y++) {
			q.set(y, y <= 2 ? m.brick : y % 12 == 11 ? m.slate : roll(ix, iz, y, 9) == 0 ? m.brick : m.stone);
		}
		if (court && top == 26 && !facade) {
			q.set(27, Math.floorMod(ix, 2) == 0 ? m.stone : m.air);
			q.set(26, m.brick);
		}
		if (facade) {
			facade(q, m, layer, top);
			return;
		}
		boolean ns = (north || south) && !endWall;
		// The outer face is cut back between the piers, with a belt of shields at the top.
		if (layer == 0) {
			int along = ns ? ix : iz;
			boolean pier = Math.floorMod(along, 10) < 3;
			for (int y = 4; y <= top; y++) {
				boolean belt = y >= 38 && y <= 43 && !court;
				if (belt) {
					q.set(y, y >= 40 && y <= 41 && Math.floorMod(along, 4) < 2 ? m.shield : m.slate);
				} else if (!pier) {
					q.set(y, m.air);
				}
			}
		}
		if (!court && ns) {
			doors(q, m, layer, north);
			banners(q, m, layer, north);
			windows(q, m);
			if (layer == 2 && Math.floorMod(ix, 10) == 0 && doorOffset(ix, north) > 3.5) {
				q.set(5, m.lantern);
			}
		}
		if (court && ns && south && layer <= 2 && Math.abs(ix - 181) <= 3) {
			yardGate(q, m);
		}
		if (court && ns && layer == 2) {
			q.set(10, m.slate);
			if (Math.floorMod(ix, 12) == 3) {
				q.set(4, m.lantern);
			}
		}
		if (endWall && layer == 2) {
			westWallFace(q, m);
		}
		if (endWall && layer == 0) {
			for (int y = 38; y <= 43; y++) {
				q.set(y, y >= 40 && y <= 41 && Math.floorMod(iz, 4) < 2 ? m.shield : m.slate);
			}
		}
	}

	private static int facadeTop(int iz) {
		double a = Math.abs(iz + 0.5);
		int top = 30 + (a <= 24 ? (int) ((24 - a) / 2) : 0);
		if (a > 50) {
			top = 44;
		}
		return top + (a > 24 && Math.floorMod(iz, 2) == 0 ? 1 : 0);
	}

	/** The east face: the sign door in the middle, a gateway either side of it, belts of shields and the sign's bracket. */
	private static void facade(Pen q, Mat m, int layer, int top) {
		int iz = q.iz;
		double a = Math.abs(iz + 0.5);
		for (int y = 34; y <= 36; y++) {
			if (layer == 0) {
				q.set(y, y == 35 && Math.floorMod(iz, 4) < 2 ? m.shield : m.slate);
			}
		}
		// The great door: a leaf of planks in the middle layer with a recess before it. Nothing behind it.
		if (a <= 6.5) {
			int arch = 16 + (int) Math.sqrt(Math.max(0, 42.25 - a * a));
			for (int y = 1; y <= arch; y++) {
				if (layer == 0) {
					q.set(y, m.air);
				} else if (layer == 1) {
					boolean band = y == 5 || y == 12 || y == 18;
					boolean seam = a < 0.6;
					q.set(y, band ? m.slate : seam ? m.stripX : (iz + y) % 3 == 0 ? m.spruce : m.oak);
				}
			}
			if (layer == 1) {
				q.set(9, Math.abs(a - 2.5) < 0.6 ? m.gold : q.get(9));
				if (iz == -1 || iz == 0) {
					q.set(1, iz == -1 ? m.doorELr : m.doorEL);
					q.set(2, iz == -1 ? m.doorEUr : m.doorEU);
					q.set(3, m.slate);
				}
			}
		} else if (a <= 8.5 && layer == 0) {
			for (int y = 1; y <= 24; y++) {
				q.set(y, y % 6 == 0 ? m.gild : m.strip);
			}
		}
		// Two gateways, 9 wide, into the court.
		double d = Math.abs(a - 30);
		if (d <= 4.5 && a > 20 && a < 40) {
			int arch = 10 + (int) Math.sqrt(Math.max(0, 20.25 - d * d));
			for (int y = 1; y <= arch; y++) {
				q.set(y, m.air);
			}
			if (d > 3.5) {
				for (int y = 1; y <= arch + 2; y++) {
					q.set(y, y % 6 == 0 ? m.gild : m.strip);
				}
			}
		}
		// The sign's bracket starts here: three arms out of the wall.
		if (layer == 0 && (iz == -17 || iz == 0 || iz == 16)) {
			q.set(33, m.logX);
		}
	}

	/** The wrong doors: tall and narrow, one bay of the north wall more than the south, so no door ever faces another. */
	private static void doors(Pen q, Mat m, int layer, boolean north) {
		double off = doorOffset(q.ix, north);
		if (off > 3.2) {
			return;
		}
		boolean left = Math.floorMod(q.ix + 99, 2) == 0;
		if (layer == 0 && off < 3.2) {
			for (int y = 4; y <= 9; y++) {
				q.set(y, m.stone);
			}
		}
		if (layer == 2 && off < 2) {
			for (int y = 1; y <= 6; y++) {
				q.set(y, m.air);
			}
			q.set(7, m.brick);
		} else if (layer == 2) {
			for (int y = 1; y <= 7; y++) {
				q.set(y, y % 3 == 0 ? m.gild : m.strip);
			}
		}
		if (layer == 1) {
			if (off < 1) {
				q.set(1, north ? left ? m.doorNL : m.doorNLr : left ? m.doorSL : m.doorSLr);
				q.set(2, north ? left ? m.doorNU : m.doorNUr : left ? m.doorSU : m.doorSUr);
				for (int y = 3; y <= 6; y++) {
					q.set(y, y == 4 ? m.slate : m.oak);
				}
				q.set(7, m.chis);
			} else if (off < 2) {
				for (int y = 1; y <= 7; y++) {
					q.set(y, m.strip);
				}
			}
		}
	}

	/** Hanging cloths of red with a shield on each, on the inner face at the galleries' height. */
	private static void banners(Pen q, Mat m, int layer, boolean north) {
		if (layer != 2) {
			return;
		}
		int k = Math.floorMod(q.ix + (north ? 0 : 7), 20);
		if (k >= 8 && k <= 11 && q.ix >= -97 && q.ix <= 158 && !(doorOffset(q.ix, north) < 3.2)) {
			for (int base : new int[] {L1 + 3, L2 + 3}) {
				int span = base == L1 + 3 ? 11 : 4;
				for (int y = base; y < base + span; y++) {
					boolean edge = k == 8 || k == 11 || y == base;
					q.set(y, edge ? m.yellow : m.red);
				}
				if (span > 6 && (k == 9 || k == 10)) {
					q.set(base + 5, m.shield);
					q.set(base + 6, m.shield);
				}
			}
		}
		if (Math.floorMod(q.ix, 5) == 2 && q.ix >= -97 && q.ix <= 158 && doorOffset(q.ix, north) > 3.2 && Math.floorMod(q.ix, 20) < 7) {
			q.set(6, m.shield);
		}
	}

	private static void windows(Pen q, Mat m) {
		int k = Math.floorMod(q.ix, 10);
		if ((k == 5 || k == 6) && q.ix >= -97 && q.ix <= 158) {
			for (int y = 21; y <= 27; y++) {
				q.set(y, y == 21 || y == 27 ? m.brick : m.bars);
			}
		}
	}

	/** The gate in the court's south wall, 7 wide, that leads out to the yard. */
	private static void yardGate(Pen q, Mat m) {
		int d = Math.abs(q.ix - 181);
		int arch = 6 + (int) Math.sqrt(Math.max(0, 12.25 - d * d));
		for (int y = 1; y <= arch; y++) {
			q.set(y, m.air);
		}
		q.set(arch + 1, m.gild);
		if (d == 3) {
			for (int y = 1; y <= arch; y++) {
				q.set(y, y % 3 == 0 ? m.gild : m.strip);
			}
		}
	}

	private static void westWallFace(Pen q, Mat m) {
		int iz = q.iz;
		double a = Math.abs(iz + 0.5);
		if (a < 40 && a > 6 && Math.floorMod(iz, 12) == 4) {
			for (int y = 14; y <= 30; y++) {
				q.set(y, y == 14 ? m.yellow : m.red);
			}
			q.set(22, m.shield);
		}
	}

	// the roof

	private static void roof(Pen q, Mat m) {
		int ix = q.ix, iz = q.iz;
		int y = roofY(iz);
		double hole = drumR(ix, iz);
		if (hole <= 6.5) {
			return;
		}
		if (hole <= 8.5) {
			q.set(y + 1, m.stone);
			q.set(y + 2, hole > 7.5 ? m.brick : m.air);
			q.set(y, m.stone);
			q.set(y - 1, m.stone);
			return;
		}
		boolean ridge = y >= RIDGE - 1 && Math.abs(iz + 0.5) < 3;
		boolean seam = Math.floorMod(ix, 20) == 0;
		q.set(y, ridge ? m.brick : seam ? m.slate : m.shield);
		q.set(y - 1, m.oak);
		if (ix >= -197 && ix <= SCREEN + 3 && iz > NORTH + 2 && iz < SOUTH - 2) {
			int k = Math.floorMod(ix, 20);
			if (k < 2) {
				q.fill(y - 4, y - 2, m.logZ);
				q.fill(44, 45, k == 0 ? m.logZ : m.stripZ);
				if (Math.abs(iz + 0.5) < 1.5) {
					q.fill(46, y - 5, m.log);
				}
				if (k == 0 && (iz == -30 || iz == -14 || iz == 15 || iz == 29)) {
					q.fill(38, 43, m.chain);
					q.set(37, m.hung);
				}
			}
		}
	}

	// the galleries

	private static void gallery(Pen q, Mat m) {
		int ix = q.ix, iz = q.iz, n = band(iz);
		boolean north = iz < 0;
		int k10 = Math.floorMod(ix, 10);
		for (int level : new int[] {L1, L2}) {
			int stripe = Math.floorMod(ix, 6);
			q.set(level, stripe < 1 || n == 13 ? m.spruce : n == 0 ? m.stripX : m.oak);
			if (Math.floorMod(ix, 4) == 0 && n > 0 && n < 13) {
				q.set(level - 1, m.stripZ);
			}
			if (n == 13 && k10 >= 2 && ix >= -197 && ix <= 160) {
				boolean leap = north && level == L2 && ix >= POOL_X - 1 && ix <= POOL_X + 1;
				if (!leap) {
					q.set(level + 1, m.fenceX);
					if (k10 == 5) {
						q.set(level + 2, m.lantern);
					}
				}
			}
		}
		if (n >= 12 && n <= 13 && k10 < 2 && ix >= -190 && ix <= 156) {
			q.fill(1, 2, m.brick);
			for (int y = 3; y <= 42; y++) {
				q.set(y, y % 10 == 9 ? m.gild : y % 10 == 8 || y > 40 ? m.strip : y > L1 - 3 && y < L1 + 1 || y > L2 - 3 && y < L2 + 1 ? m.strip : m.log);
			}
			if (Math.floorMod(ix, 20) >= 10 && n == 13) {
				q.set(43, m.lantern);
			}
		}
		props(q, m, n, north);
	}

	/** What stands at the foot of the gallery: casks, benches under the cloths, lamps, and at every second pier a hearth. */
	private static void props(Pen q, Mat m, int n, boolean north) {
		int ix = q.ix;
		if (ix < -190 || ix > 156 || n > 11) {
			return;
		}
		int k = Math.floorMod(ix + (north ? 0 : 5), 20);
		if (n == 11 && Math.floorMod(ix, 10) == 5) {
			q.fill(1, 2, m.wall);
			q.set(3, m.lantern);
			return;
		}
		if (doorOffset(ix, north) < 4.5) {
			return;
		}
		if (n <= 1 && k >= 3 && k <= 4) {
			q.fill(1, 2, m.barrel);
			if (n == 0 && k == 3) {
				q.set(3, m.lantern);
			}
		} else if (n == 0 && k >= 12 && k <= 15) {
			q.set(1, m.bench);
		} else if (n <= 2 && k == 9) {
			q.set(1, m.hay);
		} else if (n == 0 && k == 17) {
			q.set(1, m.slate);
			q.set(2, m.camp);
		}
	}

	/** One flight of stairs at each end of the wrong side of a tower: up to the first gallery and on up to the second. */
	private static void tower(Pen q, Mat m, int a) {
		int ix = q.ix, n = band(q.iz), dx = ix - a;
		if (n <= 2) {
			if (dx >= 1 && dx <= 15) {
				q.fill(1, dx - 1, m.stone);
				q.set(dx, m.stairE);
				q.fill(dx + 1, L2 - 1, m.air);
			} else if (dx == 0) {
				q.fill(1, L2 - 1, m.air);
			} else if (dx == 16) {
				q.fill(1, L1 - 1, m.stone);
				q.set(L1, m.stairE);
			} else if (dx == -1) {
				q.set(L1 + 1, m.fenceZ);
			}
		}
		int j = a + 19 - ix;
		if (n == 3 && j >= 2 && j <= 21 + 0 && ix <= a + 17) {
			q.fill(1, 17 + j, m.stone);
		}
		if (n >= 4 && n <= 6 && j >= 1 && j <= 22) {
			q.fill(L1 + 1, L1 + j - 1, m.stone);
			q.set(L1 + j, m.stairW);
			if (j <= 21) {
				q.fill(L1 + j + 1, L2, m.air);
			}
		}
		if (n == 7 && j >= 1 && j <= 21) {
			q.fill(L1 + 1, L1 + 1 + j, m.stone);
		}
		if ((n == 3 || n == 7) && j >= 0 && j <= 21 + 0 && ix >= a - 2 && ix <= a + 18 && (n == 7 || ix <= a + 17)) {
			q.set(L2 + 1, m.fenceX);
		}
		if (n >= 3 && n <= 7 && ix == a + 19) {
			q.set(L2 + 1, m.fenceZ);
		}
	}

	// the nave

	private static void nave(Pen q, Mat m) {
		int ix = q.ix, iz = q.iz;
		if (ix >= 60 && ix <= 68 && iz >= -43 && iz <= -35) {
			pool(q, m);
			return;
		}
		if ((ix == -93 || ix == 155) && (iz == -36 || iz == -21 || iz == 14 || iz == 36 || iz == 25 || iz == -5 || iz == 4) || ix == -97 && (iz == -10 || iz == 9)) {
			lampPost(q, m);
			return;
		}
		if (ix < -86 || ix > 150) {
			return;
		}
		int k = Math.floorMod(ix, 12);
		if (k > 9) {
			return;
		}
		for (int t : TABLES) {
			int d = iz - t;
			if (Math.abs(d) <= 1) {
				q.set(1, Math.abs(d) == 1 && (k == 0 || k == 9) ? m.log : m.slabTop);
				if (Math.abs(d) == 1 && (k == 1 || k == 3 || k == 5 || k == 7)) {
					q.set(2, m.plate);
				} else if (d == 0 && (k == 2 || k == 7)) {
					q.set(2, m.candle);
				} else if (d == 0 && (k == 4 || k == 9)) {
					q.set(2, m.lantern);
				} else if (d == 0 && (k == 5 || k == 6)) {
					// The boar. It is the same boar on every table and it is whole again by morning.
					q.set(2, m.boar);
				}
				return;
			}
			if (Math.abs(d) == 2) {
				boolean figure = (k == 1 || k == 4 || k == 7) && !(ix == TABLE_X && iz == TABLE_Z);
				if (figure) {
					q.set(1, k == 1 ? m.brown : k == 4 ? m.gray : m.red);
					q.set(2, m.face);
				} else {
					q.set(1, m.bench);
				}
				return;
			}
		}
		boolean hearthN = iz >= -9 && iz <= -8, hearthS = iz >= 7 && iz <= 8;
		if (hearthN || hearthS) {
			boolean first = hearthN ? iz == -9 : iz == 7;
			q.set(1, first && (k == 2 || k == 7) ? m.camp : !first && (k == 4 || k == 9) ? m.lantern : m.slateSlab);
		}
	}

	private static void lampPost(Pen q, Mat m) {
		q.set(1, m.brick);
		q.fill(2, 4, m.strip);
		q.set(5, m.lantern);
	}

	/** The pit the leap ends in: seven by seven of water, five deep, with ladders up the two long sides. */
	private static void pool(Pen q, Mat m) {
		int ix = q.ix, iz = q.iz;
		boolean pit = ix >= 61 && ix <= 67 && iz >= -42 && iz <= -36;
		if (!pit) {
			q.set(0, m.chis);
			boolean corner = (ix == 60 || ix == 68) && (iz == -43 || iz == -35);
			if (corner) {
				q.set(1, m.wall);
				q.set(2, m.wall);
				q.set(3, m.soulLantern);
			}
			return;
		}
		q.fill(-8, -8, m.slate);
		q.fill(-7, -3, m.water);
		q.fill(-2, 0, m.air);
		if (ix == POOL_X && iz == -42) {
			q.fill(-7, 0, m.ladderN);
		}
		if (ix == POOL_X && iz == -36) {
			q.fill(-7, 0, m.ladderS);
		}
	}

	// the east screen and the gate court

	/** The wall between the court and the nave, with the great arch and an arch into each gallery. */
	private static void screen(Pen q, Mat m) {
		int ix = q.ix, iz = q.iz, n = band(iz);
		double a = Math.abs(iz + 0.5);
		floor(q, m);
		int top = roofY(iz);
		for (int y = 1; y <= top; y++) {
			q.set(y, y <= 2 ? m.brick : y % 12 == 11 ? m.slate : roll(ix, iz, y, 9) == 0 ? m.brick : m.stone);
		}
		if (a <= 12) {
			int arch = 16 + (int) Math.sqrt(Math.max(0, 144 - a * a));
			q.fill(1, arch, m.air);
			if (a > 10.5) {
				q.fill(1, arch, m.strip);
			}
		} else if (n >= 3 && n <= 9) {
			int arch = 8 + (int) Math.sqrt(Math.max(0, 12.25 - (n - 6) * (n - 6)));
			q.fill(1, arch, m.air);
		}
		if (ix == SCREEN && a > 13) {
			for (int y = 34; y <= 36; y++) {
				q.set(y, y == 35 && Math.floorMod(iz, 4) < 2 ? m.shield : m.slate);
			}
		}
		if (ix == COURT - 1 && n >= 14 && a > 13) {
			if (Math.floorMod(iz, 12) == 5) {
				for (int y = 6; y <= 20; y++) {
					q.set(y, y == 6 ? m.yellow : m.red);
				}
				q.set(14, m.shield);
			}
		}
	}

	private static void court(Pen q, Mat m) {
		int ix = q.ix, iz = q.iz;
		double a = Math.abs(iz + 0.5);
		boolean diamond = Math.floorMod(ix + iz, 8) == 0 || Math.floorMod(ix - iz, 8) == 0;
		q.set(0, a <= 3.5 ? m.redClay : diamond ? m.slate : roll(ix, iz, 3, 7) == 0 ? m.crack : m.dbrick);
		// Braziers on pedestals and carved posts with a lamp on top, in rows down the court.
		boolean row = ix == 169 || ix == 193;
		if (row && (Math.abs(a - 20) < 0.6 || Math.abs(a - 42) < 0.6)) {
			q.fill(1, 2, m.slate);
			q.set(3, m.camp);
		}
		if (ix == 181 && (iz == -17 || iz == 16) || (ix == 175 || ix == 187) && (iz == -38 || iz == 37)) {
			for (int y = 1; y <= 12; y++) {
				q.set(y, y % 4 == 0 ? m.gild : y == 1 ? m.brick : m.strip);
			}
			q.set(13, m.lantern);
		}
		// Benches along the long walls, with a cask now and then, and the way to the yard gate left open.
		if (band(iz) == 0 && Math.abs(ix - 181) > 4) {
			if (Math.floorMod(ix, 6) < 4) {
				q.set(1, m.bench);
			} else if (Math.floorMod(ix, 6) == 5) {
				q.fill(1, 2, m.barrel);
			}
		}
	}

	// the antechamber and the round room

	private static void westScreen(Pen q, Mat m) {
		int iz = q.iz;
		double a = Math.abs(iz + 0.5);
		int top = roofY(iz);
		for (int y = 1; y <= top; y++) {
			q.set(y, y <= 2 ? m.brick : y % 12 == 11 ? m.slate : roll(q.ix, iz, y, 9) == 0 ? m.brick : m.stone);
		}
		if (a <= 8.5) {
			int arch = 10 + (int) Math.sqrt(Math.max(0, 72.25 - a * a));
			q.fill(1, arch, m.air);
			if (a > 7) {
				q.fill(1, arch, m.strip);
			}
		}
		if (q.ix == WSCREEN + 3 && a > 9 && Math.floorMod(iz, 10) == 3) {
			for (int y = 6; y <= 18; y++) {
				q.set(y, y == 6 ? m.yellow : m.red);
			}
			q.set(13, m.shield);
		}
	}

	private static void west(Pen q, Mat m) {
		int ix = q.ix, iz = q.iz;
		double r = drumR(ix, iz);
		if (r <= 23.5) {
			drum(q, m, r);
			return;
		}
		if (ix == BOWL_X && iz >= -1 && iz <= 1) {
			q.set(1, m.slate);
			if (iz == 0) {
				q.set(2, m.cauldron);
			} else {
				q.set(2, m.lantern);
			}
			return;
		}
		if (Math.abs(ix - WELL_X) <= 2 && Math.abs(iz - WELL_Z) <= 2) {
			well(q, m);
			return;
		}
		// Braziers on stone, one in each corner of the room, and a cloth on the end wall between them.
		if ((ix == -110 || ix == -140) && (Math.abs(iz) == 30 || Math.abs(iz) == 46) && band(iz) > 13) {
			q.fill(1, 2, m.slate);
			q.set(3, m.camp);
		}
		if ((ix == -110 || ix == -135) && (iz == -38 || iz == -20 || iz == 22 || iz == 38)) {
			lampPost(q, m);
			return;
		}
		if (r > 24.5 && Math.floorMod(ix + 7, 9) == 0 && Math.floorMod(iz + 4, 9) == 0) {
			lampPost(q, m);
			return;
		}
		if (ix == -112 && (iz == 24 || iz == -25)) {
			for (int y = 1; y <= 8; y++) {
				q.set(y, y % 4 == 0 ? m.gild : m.strip);
			}
			q.set(9, m.lantern);
		}
	}

	/** The well: a ring of stone with the water low in it, two posts and a beam, and a rope that ends in air. */
	private static void well(Pen q, Mat m) {
		int dx = q.ix - WELL_X, dz = q.iz - WELL_Z;
		boolean ring = Math.abs(dx) == 2 || Math.abs(dz) == 2;
		if (ring) {
			q.fill(1, 2, Math.abs(dx) == 2 && Math.abs(dz) == 2 ? m.brick : m.stone);
			if (Math.abs(dx) == 2 && Math.abs(dz) == 2) {
				q.set(3, m.lantern);
			}
		} else {
			q.fill(-5, -4, m.slate);
			q.fill(-3, 0, m.water);
			if (dx == 0 && dz == 0) {
				q.fill(5, 6, m.chain);
			}
		}
		if (dz == 0 && Math.abs(dx) == 2) {
			q.fill(3, 7, m.log);
		}
		if (dz == 0 && Math.abs(dx) <= 2) {
			q.set(8, m.logX);
		}
	}

	private static void drum(Pen q, Mat m, double r) {
		int ix = q.ix, iz = q.iz;
		if (r <= DRUM_IN + 0.5) {
			inDrum(q, m, r);
			return;
		}
		double angle = Math.toDegrees(Math.atan2(iz, ix - DRUM_X));
		if (angle < 0) {
			angle += 360;
		}
		boolean door = ix > DRUM_X && Math.abs(iz) <= 3;
		q.set(0, m.slate);
		for (int y = 1; y <= 26; y++) {
			q.set(y, y <= 2 ? m.brick : y % 8 == 7 ? m.slate : roll(ix, iz, y, 8) == 0 ? m.brick : m.stone);
		}
		q.set(26, m.brick);
		if (Math.floorMod((int) (angle / 7.5), 2) == 0) {
			q.set(27, m.stone);
		}
		double toWindow = Math.abs(angle % 30 - 15);
		if (!door && toWindow <= 2.2 && r < 23.5) {
			for (int y = 10; y <= 19; y++) {
				q.set(y, y == 10 || y == 19 ? m.brick : m.bars);
			}
		}
		if (door) {
			int arch = 8 + (int) Math.sqrt(Math.max(0, 12.25 - iz * iz));
			q.fill(1, arch, m.air);
			if (Math.abs(iz) == 3) {
				q.fill(1, arch + 1, m.strip);
			}
		}
		if (r <= 21.5 && !door && toWindow > 4) {
			double slot = angle % 30;
			if (slot > 6 && slot < 24) {
				for (int y = 3; y <= 11; y++) {
					q.set(y, y == 3 || slot < 8 || slot > 22 ? m.yellow : m.red);
				}
			}
		}
	}

	/** The floor of the round room: a dais with the podium on it, six stones, braziers between them. */
	private static void inDrum(Pen q, Mat m, double r) {
		int ix = q.ix, iz = q.iz;
		if (r <= 4.5) {
			q.set(1, m.slate);
			if (r <= 2.5) {
				q.set(2, r <= 0.5 ? m.gild : m.chis);
				q.set(1, m.slate);
			}
			if (Math.abs(r - 3.5) < 0.6 && Math.floorMod(ix + iz, 2) == 0 && r > 3) {
				q.set(2, m.soulLantern);
			}
			return;
		}
		for (int k = 1; k <= 6; k++) {
			int[] s = runeStone(k);
			if (Math.abs(ix - s[0]) <= 1 && Math.abs(iz - s[1]) <= 1) {
				for (int y = 1; y <= 8; y++) {
					q.set(y, y == 4 || y == 5 ? m.chis : y == 8 ? m.gild : y == 1 ? m.brick : m.slate);
				}
				if (ix == s[0] && iz == s[1]) {
					q.set(9, m.lantern);
				}
				return;
			}
		}
		for (int k = 0; k < 6; k++) {
			double a = Math.toRadians(60 * k);
			if (k != 0 && ix == DRUM_X + (int) Math.round(16 * Math.cos(a)) && iz == (int) Math.round(16 * Math.sin(a))) {
				q.fill(1, 2, m.slate);
				q.set(3, m.camp);
				return;
			}
		}
	}

	// outside: the forecourt and the yard

	private static void forecourt(Column c, At at, Mat m) {
		int ix = (int) Math.round(at.lx) + 217, iz = (int) Math.round(at.lz);
		Pen q = new Pen(c, at.base, ix, iz);
		double a = Math.abs(iz + 0.5);
		boolean path = a <= 3.5 || (a >= 26 && a <= 34 && ix < 215);
		boolean edge = a >= 49 || ix >= 233;
		q.set(0, path ? (a <= 3.5 && Math.floorMod(ix, 6) == 0 ? m.gild : m.redClay) : edge ? m.slate : roll(ix, iz, 5, 6) == 0 ? m.crack : (ix + iz) % 8 == 0 ? m.slate : m.dbrick);
		if (ix == 201) {
			sign(q, m);
		}
		if (ix == 212 && iz == -30) {
			q.fill(1, 3, m.log);
		}
		if (ix == 211 && iz == -30 || ix == 213 && iz == -30 || ix == 212 && (iz == -31 || iz == -29)) {
			q.set(1, m.brick);
		}
		if ((ix == 206 || ix == 222) && Math.floorMod(iz, 14) == 3 && iz > -48 && iz < 48) {
			q.fill(1, 3, m.strip);
			q.set(4, m.lantern);
		}
		if (ix == 226 && a < 14 && Math.floorMod(iz, 7) == 0) {
			q.fill(1, 6, m.stone);
			q.set(7, m.gild);
		}
		if (edge && Math.floorMod(ix + iz, 3) != 0) {
			q.set(1, m.slate);
		}
	}

	private static final String[][] FONT = {
		{"101", "101", "101", "101", "010"}, {"010", "101", "111", "101", "101"}, {"100", "100", "100", "100", "111"}, {"101", "101", "111", "101", "101"}};
	private static final int[] WORD = {0, 1, 2, 3, 1, 2, 2, 1};

	/** The pub sign over the door, VALHALLA in gold letters on a dark board, hung from a beam on three arms. */
	private static void sign(Pen q, Mat m) {
		int iz = q.iz;
		if (iz < -17 || iz > 16) {
			return;
		}
		q.set(33, m.logZ);
		if (iz == -16 || iz == 0 || iz == 15) {
			q.set(32, m.chain);
		}
		for (int y = 23; y <= 31; y++) {
			boolean frame = y == 23 || y == 31 || iz == -17 || iz == 16;
			q.set(y, frame ? m.slate : m.oak);
		}
		// Looking at it from the east, north is on the right, so the word runs from south to north.
		int col = 15 - iz;
		if (col >= 0 && col < WORD.length * 4 - 1 && col % 4 != 3) {
			String[] letter = FONT[WORD[col / 4]];
			for (int row = 0; row < 5; row++) {
				if (letter[row].charAt(col % 4) == '1') {
					q.set(29 - row, m.gold);
				}
			}
		}
	}

	private static BlockState yardGround(int ix, int iz, Mat m) {
		double r = Math.hypot(ix - (YARD_X), iz - (YARD_Z));
		if (r <= 6) {
			return m.mud;
		} else if (r <= 8) {
			return r < 7 ? m.coarse : m.stone;
		}
		int k = roll(ix, iz, 6, 6);
		return k < 2 ? m.gravel : k == 2 ? m.mud : m.coarse;
	}

	private static void yard(Column c, At at, Mat m) {
		int ix = (int) Math.round(at.lx) + YARD_X, iz = (int) Math.round(at.lz) + 91;
		Pen q = new Pen(c, at.base, ix, iz);
		if (iz < 61) {
			return;
		}
		q.set(0, yardGround(ix, iz, m));
		boolean palisade = ix == 40 || ix == 190 || iz == 121;
		boolean opening = iz == 121 && Math.abs(ix - 115) <= 2;
		if (palisade && !opening) {
			int h = 5 + (roll(ix, iz, 7, 3) == 0 ? 1 : 0);
			q.fill(1, h, m.spruceLog);
			q.set(h + 1, m.sprucePost);
		} else if (opening && Math.abs(ix - 115) == 2) {
			q.fill(1, 7, m.spruceLog);
			q.set(8, m.hung);
		}
		// A snare in the corner by the gate: a stake and a chain on the ground.
		if (ix == 178 && iz == 66) {
			q.fill(1, 2, m.sprucePost);
		}
		if (ix == 177 && iz == 66) {
			q.set(1, Blk.of("iron_chain[axis=x]"));
		}
		// Racks, hay to hit, a bench or two and braziers round the ring.
		if ((ix == 70 || ix == 160) && iz >= 64 && iz <= 68 && iz != 66) {
			q.fill(1, 2, m.sprucePost);
			q.set(3, m.spruceX);
		} else if ((ix == 70 || ix == 160) && iz == 66) {
			q.fill(1, 2, m.shield);
		}
		if (iz == 118 && ix >= 100 && ix <= 104 || iz == 118 && ix >= 126 && ix <= 130) {
			q.set(1, m.hay);
			if (Math.floorMod(ix, 2) == 0) {
				q.set(2, m.hay);
			}
		}
		double r = Math.hypot(ix - YARD_X, iz - YARD_Z);
		if (Math.abs(r - 11) < 0.6 && Math.floorMod((int) Math.round(Math.toDegrees(Math.atan2(iz - YARD_Z, ix - YARD_X))) + 360, 45) < 3) {
			q.fill(1, 2, m.slate);
			q.set(3, m.camp);
		}
		if (iz == 62 && Math.floorMod(ix, 7) < 4 && ix < 168) {
			q.set(1, m.bench);
		}
		if (iz == 62 && Math.floorMod(ix, 14) == 6) {
			q.fill(1, 3, m.strip);
			q.set(4, m.lantern);
		}
	}
}
