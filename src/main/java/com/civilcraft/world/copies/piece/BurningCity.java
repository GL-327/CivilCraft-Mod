package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.structure.StructureSpec;
import java.util.List;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The timber city of D12, The Great Fire. A broad river runs east and west through the middle of it and the
 * city stands on both banks, the bigger part to the south. Lanes run in a grid of cells 18 across with a wide avenue every seven
 * cells, and each cell holds one of nineteen houses, turned any of four ways, so no lane is the same twice. The ground floor of
 * a house stands a block in from the lane and its floors lean out until the gables nearly touch. A bridge of houses crosses on
 * nineteen arches, the cathedral stands on the hill at the south with its spire alight and a wall runs round the land side.
 * Everything is worked out from the position of a column, and the many flames are one block that never ticks.
 * <p>
 * Coordinates in here are {@code lx} east of the bridge and {@code lz} south of the river's middle, written {@code zz} on the
 * south bank and mirrored on the north one, so the north bank's lanes are the south's seen in a glass.
 */
public final class BurningCity {
	public record Palette(BlockState flame, BlockState clinker, BlockState ash, BlockState hearth) {
	}

	/** Half the river's width, how deep it is under the banks and how far under the bank the water lies. */
	public static final int RIVER = 285;
	public static final int DEPTH = 16;
	public static final int WATER = -7;
	/** The cathedral's hill: how high, and where it stands on the south bank. */
	public static final int HILL = 36;
	public static final int CATHEDRAL_Z = 1290;
	public static final int CELL = 18;
	public static final int PER = 7;
	public static final int AVENUE = 10;
	public static final int PERIOD = PER * CELL + AVENUE;
	public static final int SOUTH_WALL = 1480;
	public static final int NORTH_WALL = 480;
	public static final int EAST_WALL = 995;
	public static final int NORTH_EAST_WALL = 455;
	/** How far the piece reaches: east and west of its middle, north and south of the river's middle. */
	public static final int HALF_X = 1400;
	public static final int FROM_Z = -620;
	public static final int TO_Z = 1700;
	/** The arches of the bridge and the length of each. */
	public static final int ARCHES = 19;
	public static final int SPAN = 30;
	public static final int ABOVE = 335;

	public static final String[] SHOPS = {"jetty_baker", "jetty_weaver", "jetty_cooper", "jetty_apothecary", "jetty_scribe", "jetty_smith", "jetty_chandler", "jetty_tavern",
		"jetty_tannery", "jetty_glazier", "jetty_family", "jetty_merchant", "jetty_cobbler", "jetty_dyer", "jetty_grocer", "jetty_lodging"};
	public static final String[] SMALL = {"jetty_baker", "jetty_weaver", "jetty_cooper", "jetty_apothecary", "jetty_scribe", "jetty_smith", "jetty_chandler", "jetty_tavern",
		"jetty_tannery", "jetty_glazier", "jetty_family", "jetty_cobbler", "jetty_dyer", "jetty_grocer", "jetty_lodging"};
	public static final String INN = "jetty_inn";
	public static final String BOAT = "jetty_boat";

	private BurningCity() {
	}

	/** The city on a copy's land, its river's middle picked from the seed 400 to 900 blocks from the world's middle. */
	public static SetPiece city(long seed, int base, Palette palette) {
		int[] at = SetPiece.spot(seed, 12, 400, 900);
		return city(seed, at[0], at[1], base, palette);
	}

	public static SetPiece city(long seed, int x, int z, int base, Palette palette) {
		City city = new City(seed, x, z, base, palette);
		return SetPiece.at("The Great Fire", x, z, base).apron(64)
			.add(new Rect(x, z + (FROM_Z + TO_Z) / 2, HALF_X * 2, TO_Z - FROM_Z).reaches(DEPTH + 2, ABOVE).section(city::lay))
			.zone("subject", city.bakerX + 7, city.bakerY + 1, city.bakerZ + 5)
			.zone("thin", city.innX + 9, city.innY + 1, city.innZ + 4)
			.zone("post", 58, 1, RIVER + 8)
			.zone("spire", 0, HILL + 293, CATHEDRAL_Z + 56)
			.zone("pulpit", 0, HILL + 1, CATHEDRAL_Z + 20)
			.zone("gate", 0, HILL - 2, SOUTH_WALL + 12)
			.zone("bridge", 0, 1 + deckRise(0), 0)
			.zone("hearth", city.bakerX + 9, city.bakerY + 1, city.bakerZ + 9)
			.zone("arrival", 0, 1, TO_Z - 40)
			.build();
	}

	// the shape of the ground

	/** How far the river reaches either side of its middle at a distance east or west: it narrows to a reedy end past the walls. */
	public static double riverHalf(int lx) {
		int a = Math.abs(lx);
		return a <= 1100 ? RIVER : RIVER * Math.clamp((1300 - a) / 200.0, 0, 1);
	}

	public static boolean quay(int lx) {
		return Math.abs(lx) <= 1010;
	}

	/** The height of the ground over the land's level: the cathedral's hill, which is nought everywhere else. */
	public static int ground(int lx, int lz) {
		if (lz < 900) {
			return 0;
		}
		double d = Math.hypot(lx / 560.0, (lz - CATHEDRAL_Z) / 360.0);
		return (int) Math.round(HILL * (1 - Noise.step(0.45, 1.0, d)));
	}

	/** How far above the quay the bridge's deck stands at a distance north or south of the middle of the river. */
	public static int deckRise(int lz) {
		double t = (lz + 0.5) / RIVER;
		return (int) Math.round(8 * (1 - t * t));
	}

	/** Which biome of the copy a spot is in: 0 the lanes, 1 the river, 2 the commons, 3 the far fields. */
	public static int kind(int lx, int lz) {
		if (Math.abs(lz + 0.5) < riverHalf(lx) + 6) {
			return 1;
		}
		int zz = lz >= 0 ? lz : -1 - lz;
		boolean south = lz >= 0;
		if (Math.abs(lx) <= (south ? EAST_WALL + 6 : NORTH_EAST_WALL + 6) && zz <= (south ? SOUTH_WALL + 6 : NORTH_WALL + 6)) {
			return 0;
		}
		return Math.abs(lx) < HALF_X - 80 && lz > FROM_Z + 60 && lz < TO_Z - 60 ? 2 : 3;
	}

	static final int NONE = Integer.MIN_VALUE;

	/** Which cell of a row a coordinate is in, counted from the first avenue (negative on the west side), or {@link #NONE} on an avenue. */
	static int cell(int u) {
		int r = Math.floorMod(u, PERIOD);
		return r < AVENUE ? NONE : Math.floorDiv(u, PERIOD) * PER + (r - AVENUE) / CELL;
	}

	/** The coordinate a cell starts at, on the same axis as {@link #cell}. */
	static int origin(int k) {
		return Math.floorDiv(k, PER) * PERIOD + AVENUE + CELL * Math.floorMod(k, PER);
	}

	static int cellX(int lx) {
		return cell(lx + 5);
	}

	static int originX(int k) {
		return origin(k) - 5;
	}

	static int cellZ(int zz) {
		return cell(zz - 286);
	}

	static int originZ(int k) {
		return origin(k) + 286;
	}

	/** The height a house in a cell stands at over the base: the highest the hill gets under it. */
	static int cellFloor(int ox, int oz, boolean south) {
		int most = 0;
		for (int dx : new int[] {0, CELL - 1}) {
			for (int dz : new int[] {0, CELL - 1}) {
				most = Math.max(most, ground(ox + dx, south ? oz + dz : 0));
			}
		}
		return most;
	}

	/**
	 * The house a column belongs to, as {@code {west edge, north edge, floor height over the base}} of its 16 by 16 footprint in
	 * piece coordinates, or null on a lane, the quay, the precinct and the cells too near the wall to hold one.
	 */
	public static int[] houseAt(int lx, int lz) {
		boolean south = lz >= 0;
		int zz = south ? lz : -1 - lz, limit = south ? EAST_WALL : NORTH_EAST_WALL, back = south ? SOUTH_WALL : NORTH_WALL;
		if (zz < AVENUE + 286) {
			return null;
		}
		int kx = cellX(lx), kz = cellZ(zz);
		if (kx == NONE || kz == NONE) {
			return null;
		}
		int ox = originX(kx), oz = originZ(kz);
		boolean inside = ox >= -(limit - 8) && ox + CELL - 1 <= limit - 8 && oz + CELL - 1 <= back - 8;
		boolean precinct = south && ox + CELL > -84 && ox < 84 && oz + CELL > 1195 && oz < 1445;
		int inX = lx - ox, inZ = zz - oz;
		if (!inside || precinct || inX < 1 || inX > 16 || inZ < 1 || inZ > 16) {
			return null;
		}
		return new int[] {ox + 1, south ? oz + 1 : -1 - (oz + 16), south ? cellFloor(ox, oz, true) : 0};
	}

	// the city

	private static final class City {
		final long seed;
		final int px;
		final int pz;
		final int y0;
		final Palette p;
		final BlockState air = Blocks.AIR.defaultBlockState(), stone = Blk.of("stone_bricks"), cobble = Blk.of("cobblestone"), mossy = Blk.of("mossy_cobblestone"),
			gravel = Blk.of("gravel"), coarse = Blk.of("coarse_dirt"), slab = Blk.of("stone_brick_slab[type=bottom]"), wall = Blk.of("stone_brick_wall"), water = Blk.of("water"),
			shroom = Blk.of("shroomlight"), bars = Blk.of("iron_bars"), lantern = Blk.of("lantern"), fence = Blk.of("dark_oak_fence"), log = Blk.of("dark_oak_log[axis=y]"),
			planks = Blk.of("dark_oak_planks"), spruce = Blk.of("spruce_planks"), barrel = Blk.of("barrel[facing=up]"), hay = Blk.of("hay_block"), cauldron = Blk.of("water_cauldron[level=3]"),
			deepslate = Blk.of("deepslate_bricks"), bedrockish = Blk.of("smooth_basalt"), crate = Blk.of("barrel[facing=north]"), chain = Blk.of("iron_chain[axis=y]"),
			sandstone = Blk.of("smooth_sandstone"), quartz = Blk.of("smooth_quartz");
		final BlockState[] lane;
		final BlockState[] plaster;
		final int bakerX, bakerY, bakerZ, innX, innY, innZ;
		final int bakerK, bakerKz, innK, innKz;
		final Cathedral cathedral;
		private final StructureSpec[] shops = new StructureSpec[SHOPS.length];
		private StructureSpec warehouse, customs, chapel, inn, boat, bakerSpec;
		private boolean looked;

		City(long seed, int x, int z, int base, Palette p) {
			this.seed = seed;
			this.px = x;
			this.pz = z;
			this.y0 = base;
			this.p = p;
			lane = new BlockState[] {p.clinker(), p.clinker(), cobble, gravel, p.clinker(), coarse, mossy};
			plaster = new BlockState[] {Blk.of("white_terracotta"), quartz, Blk.of("light_gray_terracotta")};
			bakerK = cellX(120);
			bakerKz = cellZ(380);
			innK = cellX(-100);
			innKz = cellZ(330);
			bakerX = originX(bakerK) + 1;
			bakerZ = originZ(bakerKz) + 1;
			bakerY = cellFloor(originX(bakerK), originZ(bakerKz), true);
			innX = originX(innK);
			innZ = originZ(innKz);
			innY = cellFloor(originX(innK), originZ(innKz), true);
			cathedral = new Cathedral(p, y0 + HILL);
		}

		int roll(int a, int b, int salt, int mod) {
			return (int) Math.floorMod(Noise.hash(seed ^ (salt * 0x9E3779B1L), a, b), (long) mod);
		}

		synchronized void look() {
			if (looked) {
				return;
			}
			for (int i = 0; i < SHOPS.length; i++) {
				shops[i] = StructureSpec.load(SHOPS[i]);
			}
			warehouse = StructureSpec.load("jetty_warehouse");
			customs = StructureSpec.load("jetty_customs");
			chapel = StructureSpec.load("jetty_chapel");
			inn = StructureSpec.load(INN);
			boat = StructureSpec.load(BOAT);
			looked = true;
		}

		/** Lays one column of the city. */
		void lay(Column c, At at) {
			if (!looked) {
				look();
			}
			int lx = c.x - px, lz = c.z - pz;
			double half = riverHalf(lx);
			double q = Math.abs(lz + 0.5);
			if (q < half) {
				river(c, lx, lz, half, q);
				return;
			}
			boolean south = lz >= 0;
			int zz = south ? lz : -1 - lz;
			int g = south ? ground(lx, lz) : 0;
			int gy = y0 + g;
			if (g > 0) {
				c.fill(y0 + 1, gy - 1, coarse);
				c.set(gy, c.get(y0));
			}
			int limit = south ? EAST_WALL : NORTH_EAST_WALL, back = south ? SOUTH_WALL : NORTH_WALL;
			if (Math.abs(lx) > limit + 6 || zz > back + 6 || zz < RIVER) {
				country(c, lx, lz, gy);
				return;
			}
			if (walls(c, lx, lz, zz, south, gy, limit, back)) {
				return;
			}
			if (Math.abs(lx) >= limit - 6 || zz >= back - 6) {
				yard(c, lx, lz, gy);
				return;
			}
			if (south && cathedral.lay(c, lx, zz - CATHEDRAL_Z, y0)) {
				return;
			}
			grid(c, lx, lz, zz, south, gy, limit, back);
		}

		// the river and what crosses it

		void river(Column c, int lx, int lz, double half, double q) {
			double e = half - q;
			int bed = quay(lx) ? y0 - DEPTH : y0 - (int) Math.min(DEPTH, Math.ceil(e / 2.5));
			int waterY = y0 + WATER;
			boolean bridge = Math.abs(lx) <= 19 && quay(lx);
			if (bed >= y0) {
				return;
			}
			c.fill(bed + 1, y0, air);
			BlockState floor = roll(lx, lz, 3, 38) == 0 ? shroom : roll(lx, lz, 4, 3) == 0 ? p.clinker() : gravel;
			c.set(bed, floor);
			if (bed < waterY) {
				c.fill(bed + 1, waterY, water);
			}
			if (bridge) {
				bridge(c, lx, lz, bed, waterY);
				return;
			}
			if (quay(lx) && e < 2) {
				c.fill(bed, y0, stone);
				if (roll(lx, lz, 5, 9) == 0) {
					c.set(y0 + 1, wall);
				}
				if (roll(lx, lz, 6, 40) == 0) {
					c.set(y0 + 2, lantern);
				}
			}
			if (quay(lx) && e < 12 && Math.floorMod(lx - 53, 90) < 12 && Math.abs(lx) > 25) {
				int top = y0 - 1 - (int) Math.floor(e);
				if (top >= bed) {
					c.fill(bed, top, stone);
					c.fill(top + 1, y0, air);
				}
			}
			if (quay(lx) && e > 3 && e < 17) {
				moor(c, lx, lz, e, waterY);
			}
		}

		/** The bridge: piers and arches under a deck that rises to the middle, and a house to every bay on each side of the road. */
		void bridge(Column c, int lx, int lz, int bed, int waterY) {
			int t = lz + RIVER, bay = Math.floorDiv(t, SPAN), inBay = Math.floorMod(t, SPAN);
			int deck = y0 + deckRise(lz);
			c.fill(deck - 3, deck, stone);
			if (inBay < 2 || inBay >= SPAN - 2) {
				c.fill(bed + 1, deck - 4, stone);
			} else {
				double u = (inBay - (SPAN - 1) / 2.0) / ((SPAN - 4) / 2.0);
				int crown = deck - 5, spring = waterY;
				int top = crown > spring ? (int) Math.floor(spring + (crown - spring) * Math.sqrt(Math.max(0, 1 - u * u))) : spring - 1;
				c.fill(Math.max(bed + 1, top + 1), deck - 4, stone);
				if (inBay == 2 || inBay == SPAN - 3) {
					c.fill(waterY - 1, Math.max(waterY - 1, top), stone);
				}
			}
			int hb = Math.floorDiv(lz + RIVER, 16), within = Math.floorMod(lz + RIVER, 16);
			int ix = lx >= 3 ? lx - 3 : lx + 19;
			boolean housed = (lx >= 3 || lx <= -4) && hb < 35;
			if (!housed) {
				c.set(deck, lx >= -3 && lx <= 2 ? (roll(lx, lz, 7, 3) == 0 ? gravel : p.clinker()) : stone);
				if (Math.abs(lx) == 19 && roll(lx, lz, 8, 6) == 0) {
					c.set(deck + 1, wall);
				}
				if (lx >= -3 && lx <= 2 && roll(lx, lz, 9, 140) == 0) {
					c.set(deck + 1, p.flame());
				}
				return;
			}
			int start = -RIVER + hb * 16;
			int floor = y0 + deckRise(start >= 0 ? start : start + 15);
			c.fill(Math.min(deck + 1, floor), floor - 1, stone);
			c.set(floor, lx >= -3 && lx <= 2 ? p.clinker() : stone);
			int plan = roll(hb, lx >= 0 ? 1 : 0, 10, SMALL.length);
			layIn(c, shopFor(SMALL[plan]), ix, within, floor, lx >= 3 ? 3 : 1, roll(hb, lx >= 0 ? 1 : 0, 11, 3));
		}

		/** A boat moored along the quay with furniture in it, one to a berth. */
		void moor(Column c, int lx, int lz, double e, int waterY) {
			if (boat == null) {
				return;
			}
			int berth = Math.floorDiv(lx + 5, 44);
			int at = Math.floorMod(lx + 5, 44);
			if (roll(berth, lz >= 0 ? 1 : 0, 12, 10) > 6 || at >= boat.sizeX() || Math.abs(lx) < 24) {
				return;
			}
			int depth = (int) Math.floor(e) - 4;
			if (depth < 0 || depth >= boat.sizeZ()) {
				return;
			}
			int sz = lz >= 0 ? boat.sizeZ() - 1 - depth : depth;
			for (int sy = 0; sy < boat.sizeY(); sy++) {
				BlockState s = boat.state(at, sy, sz);
				if (!s.isAir()) {
					c.set(waterY - 1 + sy, s);
				}
			}
		}

		// walls and what stands outside them

		/** Lays a column of the wall, its gates and its stair, and says whether it did. */
		boolean walls(Column c, int lx, int lz, int zz, boolean south, int gy, int limit, int back) {
			int across, along;
			if (zz >= back && zz < back + 6) {
				across = zz - back;
				along = lx;
			} else if (Math.abs(lx) >= limit && Math.abs(lx) < limit + 6 && zz >= RIVER) {
				across = Math.abs(lx) - limit;
				along = zz;
			} else {
				return false;
			}
			boolean gate = across < 6 && (south ? (zz >= back ? Math.abs(lx) <= 9 : zz >= 791 && zz <= 809) : (zz >= back ? Math.abs(lx) <= 9 : zz >= 380 && zz <= 392));
			int top = gy + 11;
			if (gate) {
				c.fill(gy, gy + 8, air);
				c.set(gy, lane[roll(lx, lz, 20, lane.length)]);
				c.fill(gy + 9, top, stone);
				c.set(top + 1, roll(lx, lz, 21, 3) == 0 ? p.flame() : air);
				if (across == 0 || across == 5) {
					c.fill(gy + 1, gy + 8, air);
				}
				if (across == 2 && Math.abs(lx) % 2 == 0 && gate) {
					c.set(gy + 7, bars);
				}
				return true;
			}
			c.fill(gy, top, roll(lx, lz, 22, 7) == 0 ? mossy : stone);
			c.set(top, across == 0 || across == 5 ? stone : cobble);
			if ((across == 0 || across == 5) && Math.floorMod(along, 3) != 0) {
				c.set(top + 1, stone);
				c.set(top + 2, Math.floorMod(along, 3) == 1 ? stone : air);
			}
			if (across == 5 && roll(lx, lz, 23, 12) == 0) {
				c.set(top + 3, p.flame());
			}
			if (across == 0 && Math.floorMod(along, 24) == 12) {
				c.set(top + 1, wall);
				c.set(top + 2, p.flame());
			}
			if (across == 1 && Math.floorMod(along, 14) == 3) {
				c.set(gy + 6, bars);
			}
			return true;
		}

		/** The strip inside the wall: lane, stair up to the wall's top and a brazier now and then. */
		void yard(Column c, int lx, int lz, int gy) {
			int zz = lz >= 0 ? lz : -1 - lz;
			boolean south = lz >= 0;
			int limit = south ? EAST_WALL : NORTH_EAST_WALL, back = south ? SOUTH_WALL : NORTH_WALL;
			c.set(gy, lane[roll(lx, lz, 24, lane.length)]);
			int d, a;
			if (zz >= back - 5 && zz < back) {
				d = back - zz;
				a = lx;
			} else {
				d = limit - Math.abs(lx);
				a = zz;
			}
			int along = Math.floorMod(a - 40, 150);
			if (d >= 1 && d <= 3 && along < 11) {
				int h = 1 + along;
				c.fill(gy + 1, gy + h, stone);
			}
			if (d == 5 && Math.floorMod(a, 30) == 0) {
				c.set(gy + 1, wall);
				c.set(gy + 2, p.flame());
			}
		}

		/** What lies outside the wall: grass gone to ash, hedges, a haystack with a flame on it and the road out of the gate. */
		void country(Column c, int lx, int lz, int gy) {
			if (Math.abs(lx) <= 6 && lz > SOUTH_WALL) {
				c.set(gy, lane[roll(lx, lz, 25, lane.length)]);
				if (Math.abs(lx) == 6 && Math.floorMod(lz, 20) == 0) {
					c.fill(gy + 1, gy + 3, fence);
					c.set(gy + 4, lantern);
				}
				return;
			}
			int r = roll(lx, lz, 26, 900);
			if (r == 0) {
				c.fill(gy + 1, gy + 2, hay);
				c.set(gy + 3, p.flame());
			} else if (r < 6) {
				c.set(gy + 1, Blk.of("short_grass"));
			} else if (r == 7) {
				c.set(gy + 1, p.flame());
			}
			if (Math.floorMod(lx, 60) == 0 && Math.floorMod(lz, 4) != 0) {
				c.set(gy + 1, fence);
			}
		}

		// the lanes and the houses

		void grid(Column c, int lx, int lz, int zz, boolean south, int gy, int limit, int back) {
			if (zz < AVENUE + 286) {
				lane(c, lx, lz, zz, gy);
				return;
			}
			int kx = cellX(lx), kz = cellZ(zz);
			if (kx == NONE || kz == NONE) {
				lane(c, lx, lz, zz, gy);
				return;
			}
			int ox = originX(kx), oz = originZ(kz);
			boolean inside = ox >= -(limit - 8) && ox + CELL - 1 <= limit - 8 && oz + CELL - 1 <= back - 8;
			boolean precinct = south && ox + CELL > -84 && ox < 84 && oz + CELL > 1195 && oz < 1445;
			if (!inside) {
				lane(c, lx, lz, zz, gy);
				return;
			}
			if (precinct) {
				churchyard(c, lx, lz, gy);
				return;
			}
			int inX = lx - ox, inZ = zz - oz;
			boolean innCell = south && kx == innK && kz == innKz, bakerCell = south && kx == bakerK && kz == bakerKz;
			int floor = south ? y0 + cellFloor(ox, oz, true) : y0;
			if (roll(kx, kz + (south ? 0 : 5000), 30, 31) == 0 && !innCell && !bakerCell) {
				square(c, lx, lz, gy, inX, inZ);
				return;
			}
			int ix = inX - 1, iz = (south ? inZ : CELL - 1 - inZ) - 1;
			c.fill(Math.min(gy + 1, floor), floor - 1, stone);
			if (innCell) {
				c.set(floor, stone);
				layIn(c, inn, inX, inZ, floor, 0, 0);
				return;
			}
			int plan = pick(kx, kz, south);
			StructureSpec spec = bakerCell ? shopFor("jetty_baker") : plan == -2 ? warehouse : plan == -1 ? special(kx, kz, south) : shops[plan];
			int turn = bakerCell ? 0 : roll(kx, kz + (south ? 0 : 5000), 31, 4);
			if (kz == 0 && !bakerCell) {
				turn = south ? 0 : 2;
			}
			c.set(floor, lane[roll(lx, lz, 33, lane.length)]);
			if (spec == null || ix < 0 || iz < 0 || ix >= 16 || iz >= 16) {
				return;
			}
			layIn(c, spec, ix, iz, floor, turn, roll(kx, kz, 32, 3));
		}

		int pick(int kx, int kz, boolean south) {
			int salt = south ? 0 : 7000;
			int raw = roll(kx, kz + salt, 40, SHOPS.length);
			if (kz == 0 && roll(kx, kz + salt, 42, 10) < 6) {
				return -2;
			}
			if (roll(kx, kz + salt, 41, 34) == 0) {
				return -1;
			}
			if (raw == roll(kx - 1, kz + salt, 40, SHOPS.length) || raw == roll(kx, kz - 1 + salt, 40, SHOPS.length)) {
				raw = (raw + 5) % SHOPS.length;
			}
			return raw;
		}

		StructureSpec special(int kx, int kz, boolean south) {
			return roll(kx, kz, 43, 2) == 0 ? chapel : customs;
		}

		StructureSpec shopFor(String id) {
			for (int i = 0; i < SHOPS.length; i++) {
				if (SHOPS[i].equals(id)) {
					return shops[i];
				}
			}
			return null;
		}

		/** One spec laid into a column at a turn. The plaster is one of three and some of the flames are left out. */
		void layIn(Column c, StructureSpec spec, int ix, int iz, int floor, int turn, int variant) {
			if (spec == null) {
				return;
			}
			int q = Math.floorMod(turn, 4);
			int sx = switch (q) {
				case 1 -> iz;
				case 2 -> spec.sizeX() - 1 - ix;
				case 3 -> spec.sizeX() - 1 - iz;
				default -> ix;
			};
			int sz = switch (q) {
				case 1 -> spec.sizeZ() - 1 - ix;
				case 2 -> spec.sizeZ() - 1 - iz;
				case 3 -> ix;
				default -> iz;
			};
			if (sx < 0 || sz < 0 || sx >= spec.sizeX() || sz >= spec.sizeZ()) {
				return;
			}
			Rotation turned = Rotation.values()[q];
			for (int sy = 0; sy < spec.sizeY(); sy++) {
				BlockState state = spec.state(sx, sy, sz);
				if (state.isAir()) {
					continue;
				}
				if (state.is(p.flame().getBlock())) {
					if (Math.floorMod(Noise.hash(seed, c.x * 31L + sy, c.z), 5) == 0) {
						continue;
					}
				} else if (state.is(plaster[0].getBlock()) && variant > 0) {
					state = plaster[variant];
				}
				c.set(floor + sy, turned == Rotation.NONE ? state : state.rotate(turned));
			}
		}

		/** The wide lane along the quay: setts, bollards, a crane now and then and a fire in a basket. */
		void quayside(Column c, int lx, int lz, int gy) {
			c.set(gy, roll(lx, lz, 50, 3) == 0 ? gravel : stone);
			int zz = lz >= 0 ? lz : -1 - lz;
			if (zz == RIVER + 1 && Math.floorMod(lx, 9) == 0) {
				c.set(gy + 1, wall);
				c.set(gy + 2, roll(lx, lz, 51, 3) == 0 ? p.flame() : lantern);
			}
			if (zz == RIVER + 5 && Math.floorMod(lx + 3, 31) == 0) {
				c.fill(gy + 1, gy + 3, fence);
				c.set(gy + 4, p.flame());
			}
		}

		void lane(Column c, int lx, int lz, int zz, int gy) {
			if (zz < 296) {
				quayside(c, lx, lz, gy);
				return;
			}
			c.set(gy, lane[roll(lx, lz, 52, lane.length)]);
			int r = roll(lx, lz, 53, 400);
			if (r < 6) {
				c.set(gy + 1, p.flame());
			} else if (r == 3 || r == 4) {
				c.set(gy + 1, barrel);
			} else if (r == 5) {
				c.set(gy + 1, crate);
			} else if (r == 6) {
				c.fill(gy + 1, gy + 3, fence);
				c.set(gy + 4, lantern);
			}
			if (lx == 57 && zz < 340 && Math.floorMod(zz, 3) == 0 && lz >= 0) {
				c.set(gy + 1, cauldron);
			}
		}

		/** An open square: paving, a well with a roof of beams, four stalls and a brazier at each corner. */
		void square(Column c, int lx, int lz, int gy, int inX, int inZ) {
			c.set(gy, (inX + inZ) % 4 == 0 ? stone : cobble);
			int dx = inX - 8, dz = inZ - 8;
			double r = Math.hypot(dx + 0.5, dz + 0.5);
			if (r < 4.1 && r > 2.2) {
				c.set(gy + 1, stone);
				c.set(gy + 2, r < 3.3 ? air : wall);
			} else if (r <= 2.2) {
				c.set(gy, water);
				c.set(gy - 1, stone);
			}
			if (Math.abs(dx) == 3 && Math.abs(dz) == 3) {
				c.fill(gy + 1, gy + 5, fence);
			}
			if (Math.abs(dx) <= 3 && Math.abs(dz) <= 3 && (Math.abs(dx) == 3 || Math.abs(dz) == 3) && r > 4.3) {
				c.set(gy + 5, planks);
			}
			if ((inX == 1 || inX == 16) && (inZ == 1 || inZ == 16)) {
				c.set(gy + 1, wall);
				c.set(gy + 2, p.flame());
			}
			if (inZ == 14 && inX >= 3 && inX <= 14 && inX % 4 != 0) {
				c.set(gy + 1, inX % 2 == 0 ? spruce : barrel);
				if (inX % 4 == 1) {
					c.set(gy + 3, Blk.of("red_wool"));
				}
			}
		}

		void churchyard(Column c, int lx, int lz, int gy) {
			c.set(gy, roll(lx, lz, 54, 3) == 0 ? mossy : stone);
			if (Math.floorMod(lx + 7, 24) == 0 && Math.floorMod(lz, 24) == 0) {
				c.set(gy + 1, wall);
				c.set(gy + 2, p.flame());
			}
		}
	}

	/** Every plan's id, for tests. */
	public static List<String> plans() {
		return List.of(SHOPS);
	}
}
