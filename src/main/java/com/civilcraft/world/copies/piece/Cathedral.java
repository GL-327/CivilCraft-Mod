package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The cathedral of D12 on its hill at the south end of the city: a nave 160 long with a gallery along each side, a crossing with a
 * transept either side, a choir and an apse, under a slate roof that burns along its ridge. Over the crossing stands a hollow tower
 * and a spire that tapers 232 higher, with a stair winding up inside it to a gallery under the needle and a flame on the tip.
 * Every column is worked out from its own position, as everything else in the city is.
 * <p>
 * Coordinates are {@code dx} east of the nave's middle and {@code dz} south from the cathedral's centre mark, the nave's door
 * being at {@code dz} -80 and the crossing's middle at 56.
 */
final class Cathedral {
	static final int DOOR = -80;
	static final int CROSS_FROM = 40;
	static final int CROSS_TO = 72;
	static final int CROSS_MID = 56;
	static final int TOWER = 60;
	static final int TIP = 292;
	static final int STEP = 12;
	static final int LANDING = 193;
	/** How far above the floor the gallery along the nave stands, and how far along the nave it runs. */
	static final int GALLERY = 16;

	private final int floor;
	private final BlockState flame, stone, slate, glassOrange, glassRed, glassYellow, shroom, carpet, andesite, planks, rib, bars, wall, fence, lantern, chain, pew, stall, quartz,
		candle, air = Blk.of("air");

	Cathedral(BurningCity.Palette p, int floor) {
		this.floor = floor;
		this.flame = p.flame();
		this.stone = Blk.of("stone_bricks");
		this.slate = Blk.of("deepslate_tiles");
		this.glassOrange = Blk.of("orange_stained_glass");
		this.glassRed = Blk.of("red_stained_glass");
		this.glassYellow = Blk.of("yellow_stained_glass");
		this.shroom = Blk.of("shroomlight");
		this.carpet = Blk.of("red_carpet");
		this.andesite = Blk.of("polished_andesite");
		this.planks = Blk.of("spruce_planks");
		this.rib = Blk.of("dark_oak_planks");
		this.bars = Blk.of("iron_bars");
		this.wall = Blk.of("stone_brick_wall");
		this.fence = Blk.of("dark_oak_fence");
		this.lantern = Blk.of("lantern[hanging=true]");
		this.chain = Blk.of("iron_chain[axis=y]");
		this.pew = Blk.of("spruce_stairs[facing=north,half=bottom]");
		this.stall = Blk.of("dark_oak_stairs[facing=north,half=bottom]");
		this.quartz = Blk.of("quartz_block");
		this.candle = Blk.of("candle[candles=4,lit=true]");
	}

	static boolean foot(int dx, int dz) {
		int a = Math.abs(dx);
		if (a <= 16 && dz >= DOOR && dz <= 40) {
			return true;
		}
		if (a <= 52 && dz >= CROSS_FROM && dz <= CROSS_TO) {
			return true;
		}
		if (a <= 16 && dz >= CROSS_TO && dz <= 110) {
			return true;
		}
		return dz > 110 && Math.hypot(dx, dz - 110) <= 16;
	}

	static boolean crossing(int dx, int dz) {
		return Math.abs(dx) <= 16 && dz >= CROSS_FROM && dz <= CROSS_TO;
	}

	/** How far over the floor the roof's top is at a column: 38 at the eaves and 54 along the ridge. */
	static int roof(int dx, int dz) {
		int a = Math.abs(dx);
		if (a > 16 && dz >= CROSS_FROM && dz <= CROSS_TO) {
			return 38 + 16 - Math.abs(dz - CROSS_MID);
		}
		return 38 + 16 - Math.min(16, a);
	}

	/** The height over the floor at which the spire's outer face is a distance {@code r} from its middle. */
	static double spireAt(double r) {
		return TOWER + 232 * (1 - Math.pow(Math.min(1, r / 16), 1 / 0.9));
	}

	/** The spire's radius at a height over the floor. */
	static double radius(double h) {
		return 16 * Math.pow(Math.max(0, 1 - (h - TOWER) / 232), 0.9);
	}

	/** The height over the floor of the step at a column of the winding stair: {@code turn} is how many turns up, 0 to 15. */
	static int stepAt(int dx, int dz, int turn) {
		double a = Math.atan2(dz - CROSS_MID, dx);
		return 1 + (int) Math.floor((a + Math.PI) / (2 * Math.PI) * STEP) + turn * STEP;
	}

	/** Lays a column of the cathedral and says whether the column is part of it. */
	boolean lay(Column c, int dx, int dz, int base) {
		if (!foot(dx, dz)) {
			return false;
		}
		int f = floor;
		c.fill(base + 1, f - 1, stone);
		c.set(f, (dx + dz) % 2 == 0 ? andesite : stone);
		if (Math.abs(dx) <= 2 && dz >= DOOR + 2 && dz <= 100) {
			c.set(f + 1, carpet);
		}
		if (crossing(dx, dz)) {
			crossing(c, dx, dz);
			return true;
		}
		boolean edge = !foot(dx + 2, dz) || !foot(dx - 2, dz) || !foot(dx, dz + 2) || !foot(dx, dz - 2);
		int top = f + roof(dx, dz);
		if (edge) {
			outerWall(c, dx, dz, top);
		} else {
			c.fill(top - 1, top, slate);
			interior(c, dx, dz);
		}
		trim(c, dx, dz, top);
		return true;
	}

	private void outerWall(Column c, int dx, int dz, int top) {
		int f = floor;
		c.fill(f + 1, top, stone);
		boolean north = dz <= DOOR + 1, side = Math.abs(dx) >= 15 && dz < CROSS_FROM, arm = Math.abs(dx) >= 51;
		int m = Math.floorMod(side ? dz : arm ? dz : dx, 8);
		if (side && dz >= -70 && dz <= 36 && m >= 2 && m <= 5) {
			BlockState g = ((dz + 80) / 8) % 3 == 0 ? glassOrange : ((dz + 80) / 8) % 3 == 1 ? glassRed : glassYellow;
			c.fill(f + 9, f + (m == 3 || m == 4 ? 33 : 31), g);
		}
		if (arm && dz >= 45 && dz <= 67) {
			double r = Math.hypot(dz - CROSS_MID, 0);
			double rr = Math.hypot(dz - CROSS_MID, 0);
			for (int h = f + 18; h <= f + 34; h++) {
				double d = Math.hypot(dz - CROSS_MID, h - (f + 26));
				if (d <= 8) {
					c.set(h, d < 3 ? glassYellow : d < 6 ? glassOrange : glassRed);
				}
			}
		}
		if (north) {
			for (int h = f + 1; h <= top; h++) {
				double d = Math.hypot(dx, h - (f + 30));
				if (d <= 7) {
					c.set(h, d < 2.5 ? glassYellow : d < 5 ? glassOrange : glassRed);
					if (Math.abs(Math.sin(Math.atan2(h - (f + 30), dx) * 4)) < 0.12) {
						c.set(h, bars);
					}
				}
			}
			if (Math.abs(dx) <= 3) {
				c.fill(f + 1, f + (Math.abs(dx) == 3 ? 8 : 11), air);
			}
		}
		if (dz >= 98 && Math.hypot(dx, dz - 110) >= 14.5 && dz >= 100 && Math.floorMod((int) (Math.atan2(dz - 110, dx) * 6), 3) == 0) {
			c.fill(f + 10, f + 28, glassOrange);
		}
	}

	private void interior(Column c, int dx, int dz) {
		int f = floor, a = Math.abs(dx);
		if (dz >= DOOR + 2 && dz <= 38 && a <= 14) {
			boolean pier = (a == 11 || a == 12) && Math.floorMod(dz + 80, 10) <= 1;
			if (pier) {
				c.fill(f + 1, f + 15, stone);
			}
			if (a == 11 || a == 12) {
				c.fill(f + 14, f + 15, stone);
			}
			if (a >= 11 && dz >= -62) {
				c.set(f + GALLERY, planks);
				if (a == 11) {
					c.set(f + GALLERY + 1, wall);
					if (Math.floorMod(dz, 5) == 0) {
						c.set(f + GALLERY + 2, flame);
					}
				}
			}
			if (a >= 13 && dz >= -78 && dz <= -63) {
				c.fill(f + 1, f + 1 + (dz + 78), planks);
			}
			if (a >= 3 && a <= 8 && dz >= -60 && dz <= 20 && Math.floorMod(dz, 4) == 0) {
				c.set(f + 1, pew);
			}
			if (a == 0 && Math.floorMod(dz, 20) == 0 && dz >= -60 && dz <= 20) {
				c.fill(f + 30, f + 52, chain);
				c.set(f + 29, lantern);
			}
			if (a == 1 && Math.floorMod(dz, 20) == 0 && dz >= -60 && dz <= 20) {
				c.set(f + 31, lantern);
			}
			if (a == 14 && Math.floorMod(dz + 3, 12) == 0 && dz >= -50) {
				c.set(f + 1, wall);
				c.set(f + 2, flame);
			}
		}
		if (dz >= 74 && dz <= 100 && (a == 5 || a == 6)) {
			c.set(f + 1, stall);
		}
		if (dz >= 103 && dz <= 106 && a <= 3) {
			c.fill(f + 1, f + 2, quartz);
			if (a == 3 || (a == 0 && dz == 104)) {
				c.set(f + 3, candle);
			}
		}
		if (Math.abs(dx) >= 17 && dz >= 45 && dz <= 67 && a == 25 && dz == 56) {
			c.fill(f + 1, f + 2, quartz);
			c.set(f + 3, candle);
		}
	}

	private void trim(Column c, int dx, int dz, int top) {
		int a = Math.abs(dx);
		boolean armRidge = a > 16 && dz == CROSS_MID && Math.floorMod(dx, 3) == 0;
		boolean ridge = a == 0 && (dz < CROSS_FROM || dz > CROSS_TO) && Math.floorMod(dz, 3) == 0;
		if (armRidge || ridge) {
			c.set(top + 1, flame);
		}
		if ((a == 16 || (a > 16 && (dz == CROSS_FROM || dz == CROSS_TO))) && Math.floorMod(a + dz, 5) == 0 && dz > DOOR) {
			c.set(top + 1, flame);
		}
	}

	/** The crossing under the tower: four arches in a square ring, the winding stair in the middle and the spire above. */
	private void crossing(Column c, int dx, int dz) {
		int f = floor, a = Math.abs(dx);
		double r = Math.hypot(dx, dz - CROSS_MID);
		boolean ringX = a >= 15, ringZ = dz <= CROSS_FROM + 1 || dz >= CROSS_TO - 1;
		if (ringX || ringZ) {
			boolean openX = ringX && dz >= 44 && dz <= 68, openZ = ringZ && a <= 12;
			int from = (openX ? 30 : openZ ? 38 : 1);
			c.fill(f + from, f + TOWER, stone);
			if (openX || openZ) {
				c.fill(f + 1, f + from - 1, air);
			}
			if (openZ && dz <= CROSS_FROM + 1 && a <= 12) {
				c.fill(f + 1, f + 37, air);
			}
		}
		if (!ringX && !ringZ || r < 15) {
			stair(c, dx, dz, r);
		}
		if (r <= 16) {
			spire(c, dx, dz, r);
		}
		if (r >= 15 && r <= 16.5 && dz >= CROSS_FROM && dz <= CROSS_TO && Math.floorMod(dx + dz, 4) == 0 && (ringX || ringZ)) {
			c.set(f + TOWER + 1, flame);
		}
	}

	private void stair(Column c, int dx, int dz, double r) {
		int f = floor;
		if (r < 1.5) {
			c.fill(f + 1, f + LANDING, bars);
		} else if (r >= 2.5 && r <= 4.5) {
			for (int turn = 0; turn < 16; turn++) {
				int y = f + stepAt(dx, dz, turn);
				if (y < f + LANDING) {
					c.set(y, planks);
					if (r >= 4 && (y - f) % 6 == 0) {
						c.set(y + 1, flame);
					}
				}
			}
		}
		// The landing is the stair's next turn made flat: half a disc over the half of the turn that is already climbed.
		double frac = (Math.atan2(dz - CROSS_MID, dx) + Math.PI) / (2 * Math.PI);
		if (r <= 4.8 && frac < 0.5) {
			c.set(f + LANDING, planks);
			if (r >= 4.2) {
				c.set(f + LANDING + 1, wall);
				if (Math.floorMod(dx + dz, 3) == 0) {
					c.set(f + LANDING + 2, flame);
				}
			}
		}
		if (r <= 4.8 && r >= 1.5 && frac >= 0.46 && frac < 0.5) {
			c.set(f + LANDING + 1, wall);
		}
	}

	private void spire(Column c, int dx, int dz, double r) {
		int f = floor;
		double high = spireAt(r), low = r + 2 >= 16 ? TOWER + 1 : spireAt(r + 2);
		double ang = Math.atan2(dz - CROSS_MID, dx);
		boolean ribbed = Math.abs(Math.sin(ang * 4)) < 0.14;
		for (int h = (int) Math.ceil(low); h <= (int) Math.floor(high); h++) {
			BlockState b = Math.floorMod(h, 26) < 3 ? shroom : ribbed ? rib : stone;
			if (h > 70 && h < LANDING + 20 && Math.floorMod(h, 52) >= 30 && Math.floorMod(h, 52) <= 36 && Math.abs(Math.sin(ang * 2)) < 0.1 && r > 4) {
				b = glassOrange;
			}
			c.set(f + h, b);
		}
		if (r <= 1.5 && Math.abs(dx) + Math.abs(dz - CROSS_MID) <= 1) {
			c.fill(f + TIP + 1, f + TIP + 6, flame);
		}
	}
}
