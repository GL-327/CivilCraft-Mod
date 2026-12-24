package com.civilcraft.world.copies.piece;

import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Display;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The launch site of A12 The Launch, built as three set pieces on one ground level.
 *
 * <p>The pad: a low hill of concrete 300 across with a flame trench cut under it, a launch platform on it, the rocket (240 high,
 * white with black bands, fins and five engine bells over the trench) and a red steel tower 260 high beside it with a spiral stair
 * of 240 blocks inside and five swing arms across to the rocket. The last arm opens into the capsule. A causeway of white stone
 * runs 1,000 south across the lagoon to the stand.
 *
 * <p>The crawlerway: a road of white stone 40 wide and 3,000 long running east from the pad to the assembly building, a hall
 * 300 by 200 and 220 high with a door the rocket fits through, a stage of the rocket standing in it and a stair along the walls
 * that climbs two turns to the roof.
 *
 * <p>The stand: tiers for 8,000 empty seats facing the pad over the water, a gallery under them, a roof on masts, a board for the
 * clock, a press deck with a camera on a tripod and a roll of film, and on the back walk a hole the shape of a folded brochure.
 *
 * <p>The countdown has no place of its own. {@link #phase} and {@link #number} give what the clock reads from the game time, and
 * the stand's board, the voices and the frost all go by it.
 */
public final class LaunchPad {
	/** How high the rocket is, how high its platform's top is, and how high the tower is, all above the ground. */
	public static final int ROCKET = 240;
	public static final int DECK = 20;
	public static final int TOWER = 260;
	/** The tower's middle is this far east of the rocket's, and the stand this far south of the pad. */
	public static final int TOWER_AT = 62;
	public static final int STAND_FROM_PAD = 1200;
	public static final int HILL = 150;
	public static final int ROAD = 3000;
	public static final int HALL_X = 300;
	public static final int HALL_Z = 200;
	public static final int HALL_Y = 220;
	/** The swing arms: the height of each walkway above the ground. They sit on the tower's west landings. */
	static final int[] ARMS = {60, 100, 140, 180, 220};
	/** A whole count: ticks of counting, holding and venting, frost, burning off and quiet. */
	public static final int CYCLE = 4800;
	public static final int COUNTING = 1600;
	public static final int VENT = 2000;
	public static final int FROST = 3000;
	public static final int THAW = 3600;

	private static final String[] FONT = {"111101101101111", "010110010010111", "111001111100111", "111001111001111", "101101111001001", "111100111001111", "111100111101111",
		"111001001001001", "111101111101111", "111101111001111"};
	private static final String[] SHIP = {
		"........bb..bb........",
		"........ww..ww........",
		".....wwwwwwwwwwww.....",
		"..wwwwwwwwwwwwwwwwww..",
		".bbbbbbbbbbbbbbbbbbbb.",
		"..bbbbbbbbbbbbbbbbbb..",
		"w..w..w..w..w..w..w..w",
		".ww..ww..ww..ww..ww..."};

	private LaunchPad() {
	}

	/** Where the three pieces stand. The stand is picked from the seed 700 to 1,100 blocks out and the pad lies north of it across the water. */
	public record Places(int standX, int standZ, int padX, int padZ) {
		/** The middle of the lagoon between them. */
		public int lagoonX() {
			return standX;
		}

		public int lagoonZ() {
			return standZ - STAND_FROM_PAD / 2;
		}
	}

	public static Places places(long seed) {
		int[] at = SetPiece.spot(seed, 51, 700, 1100);
		int x = Math.max(700, Math.abs(at[0])), z = at[1] / 2;
		return new Places(x, z, x, z - STAND_FROM_PAD);
	}

	/** The blocks the copy itself has, and the rest of what the site is built of looked up here. */
	public record Palette(BlockState pad, BlockState sand) {
	}

	// the clock

	/** 0 counting down, 1 holding at one while the tanks vent, 2 frost lying, 3 frost burning off, 4 quiet. */
	public static int phase(long tick) {
		long t = Math.floorMod(tick, (long) CYCLE);
		return t < COUNTING ? 0 : t < VENT ? 1 : t < FROST ? 2 : t < THAW ? 3 : 4;
	}

	/** What the clock reads: ten down to one while counting and one while it holds, and nought when it is standing by. */
	public static int number(long tick) {
		long t = Math.floorMod(tick, (long) CYCLE);
		return t < COUNTING ? 10 - (int) (t / (COUNTING / 10)) : t < THAW ? 1 : 0;
	}

	/** The tick of the cycle a count's one begins at, so something can wait for it. */
	public static long untilVent(long tick) {
		return Math.floorMod(COUNTING - tick, (long) CYCLE);
	}

	// the blocks

	private static final class Stuff {
		final BlockState air = Blk.of("air"), pad, sand, white = Blk.of("white_concrete"), grey = Blk.of("light_gray_concrete"), dark = Blk.of("gray_concrete"),
			black = Blk.of("black_concrete"), yellow = Blk.of("yellow_concrete"), blue = Blk.of("blue_concrete"), red = Blk.of("red_concrete"),
			girder = Blk.of("red_terracotta"), frost = Blk.of("snow_block"), ice = Blk.of("packed_ice"), steel = Blk.of("polished_andesite"),
			bars = Blk.of("iron_bars"), lamp = Blk.of("sea_lantern"), burnt = Blk.of("polished_blackstone_bricks"), basalt = Blk.of("smooth_basalt"),
			scorch = Blk.of("blackstone"), gold = Blk.of("gold_block"), glass = Blk.of("tinted_glass"), clear = Blk.of("glass"), stone = Blk.of("stone_bricks"),
			calcite = Blk.of("calcite"), gravel = Blk.of("gravel"), quartz = Blk.of("smooth_quartz"), carpet = Blk.of("white_carpet"), lapis = Blk.of("lapis_block"),
			rod = Blk.of("end_rod[facing=up]"), lantern = Blk.of("lantern"), hang = Blk.of("lantern[hanging=true]"), plank = Blk.of("spruce_planks"),
			log = Blk.of("stripped_spruce_log[axis=y]"), darklog = Blk.of("stripped_dark_oak_log[axis=y]"), pillar = Blk.of("quartz_pillar[axis=y]"),
			seat = Blk.of("smooth_quartz_stairs[facing=south]"), chair = Blk.of("smooth_quartz_stairs[facing=east]"), stepS = Blk.of("polished_andesite_stairs[facing=south]"),
			stepE = Blk.of("polished_andesite_stairs[facing=east]"), stepN = Blk.of("polished_andesite_stairs[facing=north]"),
			stepW = Blk.of("polished_andesite_stairs[facing=west]"), riserS = Blk.of("smooth_quartz_stairs[facing=south]"), riserN = Blk.of("smooth_quartz_stairs[facing=north]"),
			riserE = Blk.of("smooth_quartz_stairs[facing=east]"), riserW = Blk.of("smooth_quartz_stairs[facing=west]"), plankS = Blk.of("spruce_stairs[facing=south]"),
			plankN = Blk.of("spruce_stairs[facing=north]"), plankE = Blk.of("spruce_stairs[facing=east]"), plankW = Blk.of("spruce_stairs[facing=west]"),
			barrel = Blk.of("barrel[facing=up]"), table = Blk.of("smithing_table"), cloud = Blk.of("white_stained_glass"), slab = Blk.of("smooth_quartz_slab[type=bottom]");

		Stuff(Palette p) {
			this.pad = p.pad();
			this.sand = p.sand();
		}
	}

	// painted numbers

	/** Whether a pixel of a number painted {@code scale} blocks to the dot is ink. {@code a} runs along the line of text from its left and {@code b} down from the top. */
	private static boolean ink(int number, double a, double b, int scale) {
		String text = Integer.toString(number);
		int width = (4 * text.length() - 1) * scale;
		if (a < 0 || b < 0 || a >= width || b >= 5 * scale) {
			return false;
		}
		int col = (int) (a / scale), digit = col / 4, within = col % 4, row = (int) (b / scale);
		return within < 3 && FONT[text.charAt(digit) - '0'].charAt(row * 3 + within) == '1';
	}

	// the pad

	/** The hill's height at a distance from its middle. */
	static int dome(double rho) {
		return (int) Math.round(14 * (1 - rho * rho / ((double) HILL * HILL)));
	}

	/** How wide the rocket is at a height above the platform, nought where it is not. */
	public static double radius(int h) {
		if (h < 0 || h > ROCKET) {
			return 0;
		}
		if (h < 14) {
			return 11.5;
		}
		if (h < 100) {
			return 13;
		}
		if (h < 108) {
			return 13 - 2 * (h - 100) / 8.0;
		}
		if (h < 156) {
			return 11;
		}
		if (h < 164) {
			return 11 - 2 * (h - 156) / 8.0;
		}
		if (h < 190) {
			return 9;
		}
		if (h < 194) {
			return 9.5;
		}
		if (h < 212) {
			return 9 - 0.5 * (h - 194) / 18.0;
		}
		if (h < 232) {
			return 8.5 - 6.0 * (h - 212) / 20.0;
		}
		return Math.max(0, 1.4 - 1.4 * (h - 232) / 8.0);
	}

	/** The pad, platform, rocket, tower and arms, and the causeway to the stand. */
	public static SetPiece pad(Places p, int base, Palette palette) {
		Stuff s = new Stuff(palette);
		int x = p.padX(), z = p.padZ(), tx = x + TOWER_AT;
		SetPiece.Builder b = SetPiece.at("The Pad", x, z, base).apron(64);
		b.add(Ring.whole(x, z, HILL, HILL).reaches(0, 16).section((c, at) -> hill(c, at, s)));
		b.add(new Strip(x, z - 170, x, z + 62, 35).reaches(12, 20).section((c, at) -> trench(c, at, s, x, z)));
		b.add(new Rect(x + 22, z, 117, 71).reaches(0, DECK + 6).section((c, at) -> deck(c, at, s, x, z)));
		b.add(new Strip(x - 112, z, x - 36, z, 9).reaches(0, DECK + 4).section((c, at) -> ramp(c, at, s, x, z)));
		b.add(Ring.whole(x, z, 19, 19).reaches(12, DECK + ROCKET + 4).section((c, at) -> rocket(c, at, s)));
		b.add(new Rect(tx, z, 35, 35).reaches(0, TOWER + 12).section((c, at) -> tower(c, at, s)));
		for (int y : ARMS) {
			int reach = (int) Math.ceil(radius(y - DECK));
			b.add(new Strip(tx - 17, z, x + reach, z, 7).reaches(2, y + 6).section((c, at) -> arm(c, at, s, y)));
		}
		b.add(new Strip(x, z + HILL - 2, x, p.standZ() - 16, 12).reaches(0, 12).section((c, at) -> causeway(c, at, s)));
		List<BlockPos> vents = new ArrayList<>();
		for (int i = 0; i < 14; i++) {
			double a = Math.PI * 2 * i / 14 + 0.2, r = 46 + 34 * (i % 3);
			int vx = (int) Math.round(x + Math.cos(a) * r), vz = (int) Math.round(z + Math.sin(a) * r);
			vents.add(new BlockPos(vx, base + dome(Math.hypot(vx - x, vz - z)) + 1, vz));
		}
		b.mover(Mover.at(3, vents, (scene, spot) -> vapour(scene, s, spot)));
		return b.zone("rocket", 0, DECK + 1, 0).zone("tower_top", TOWER_AT, TOWER + 1, 0).zone("hatch", 11, ARMS[4] + 1, 0).build();
	}

	private static void hill(Column c, At at, Stuff s) {
		int y0 = at.base, h = dome(Math.hypot(at.lx, at.lz));
		if (h <= 0) {
			return;
		}
		double rho = Math.hypot(at.lx, at.lz);
		c.fill(y0 + 1, y0 + h - 1, s.grey);
		BlockState top;
		if (rho >= 118 && rho < 134) {
			top = Math.floorMod((int) Math.floor((at.lx + at.lz) / 4.0), 2) == 0 ? s.yellow : s.black;
		} else if (rho > 20 && rho % 30 < 1.2) {
			top = s.white;
		} else {
			top = Noise.unit(Noise.hash(5, at.x, at.z)) < 0.08 ? s.grey : s.pad;
		}
		c.set(y0 + h, top);
	}

	/** The flame trench: a cut 34 wide that runs from outside the hill's north side down to 10 under the ground and out under the platform. */
	private static void trench(Column c, At at, Stuff s, int px, int pz) {
		int y0 = at.base, f = -(int) Math.min(10, Math.floor(at.u / 6));
		double across = Math.abs(at.lz);
		int top = Math.max(0, dome(Math.hypot(at.x - px, at.z - pz)));
		int along = (int) Math.floor(at.u);
		if (across <= 13.5) {
			c.fill(y0 + f + 1, y0 + DECK - 3, s.air);
			c.set(y0 + f, Noise.unit(Noise.hash(6, at.x, at.z)) < 0.2 ? s.scorch : s.basalt);
			c.fill(y0 + f - 1, y0 + f - 1, s.dark);
		} else if (across <= 15.5) {
			c.fill(y0 + f, y0 + Math.max(top, 1), s.burnt);
			if (across <= 14.5 && Math.floorMod(along, 12) == 0 && f < -2) {
				c.set(y0 + f + 4, s.lamp);
			}
		}
	}

	/** The launch platform: a deck 117 by 71 at 20 on piers over the trench, with a hole 23 across under the rocket and a rail round it. */
	private static void deck(Column c, At at, Stuff s, int px, int pz) {
		int y0 = at.base, ix = at.x - px, iz = at.z - pz;
		double rho = Math.hypot(ix, iz);
		c.fill(y0 + DECK - 2, y0 + DECK - 1, s.steel);
		BlockState top = s.pad;
		if (at.edge < 2) {
			top = s.yellow;
		} else if (rho > 12.5 && rho < 14.5) {
			top = Math.floorMod((int) Math.floor((ix + iz) / 2.0), 2) == 0 ? s.yellow : s.black;
		} else if (Math.floorMod(ix, 16) == 0 || Math.floorMod(iz, 16) == 0) {
			top = s.grey;
		}
		c.set(y0 + DECK, top);
		if (Math.floorMod(ix, 12) == 0 || Math.floorMod(iz, 12) == 0) {
			c.set(y0 + DECK - 3, s.girder);
		}
		boolean corner = (at.u < 6 || at.u > at.length - 6) && (at.v < 6 || at.v > at.width - 6);
		boolean mid = Math.abs(at.u - at.length / 2) < 3 && (at.v < 5 || at.v > at.width - 5);
		if (corner || mid) {
			c.fill(y0 + 1, y0 + DECK - 3, s.red);
		}
		if (rho <= 11.5) {
			c.fill(y0 + DECK - 3, y0 + DECK, s.air);
		}
		if (at.edge < 1 && !(ix < -30 && Math.abs(iz) <= 4)) {
			c.set(y0 + DECK + 1, s.bars);
			c.set(y0 + DECK + 2, s.bars);
		}
		if (Math.floorMod(ix, 24) == 0 && at.edge < 1 && Math.floorMod(iz, 2) == 0) {
			c.fill(y0 + DECK + 1, y0 + DECK + 4, s.red);
			c.set(y0 + DECK + 5, s.lamp);
		}
	}

	/** Half block steps from the hill up to the deck's west edge, so people walk up 20 blocks in 76. */
	private static void ramp(Column c, At at, Stuff s, int px, int pz) {
		int y0 = at.base, half = 12 + (int) Math.round(28 * at.u / 76.0), full = half >> 1;
		c.fill(y0 + 1, y0 + full, s.steel);
		if ((half & 1) == 1) {
			c.set(y0 + full + 1, s.slab);
		}
		if (at.v < 1 || at.v > at.width - 1) {
			c.set(y0 + full + ((half & 1) == 1 ? 2 : 1), s.stone);
			c.set(y0 + full + ((half & 1) == 1 ? 3 : 2), s.bars);
		}
	}

	// the rocket

	private static boolean quadrant(double theta) {
		return (int) Math.floor((theta + Math.PI) / (Math.PI / 2)) % 2 == 0;
	}

	private static boolean black(int h, double theta) {
		if (h >= 14 && h < 22) {
			return true;
		}
		if (h >= 56 && h < 76) {
			return quadrant(theta);
		}
		if (h >= 94 && h < 108) {
			return true;
		}
		if (h >= 112 && h < 120) {
			return true;
		}
		if (h >= 134 && h < 148) {
			return quadrant(theta);
		}
		if (h >= 156 && h < 164) {
			return true;
		}
		if (h >= 174 && h < 180) {
			return true;
		}
		return h >= 190 && h < 194;
	}

	private static boolean fin(int ix, int iz, int h) {
		if (h < 6 || h >= 54) {
			return false;
		}
		double reach = 11.5 + 6.5 * (1 - (h - 6) / 48.0);
		return Math.abs(Math.abs(ix) - Math.abs(iz)) <= 1 && Math.hypot(ix, iz) <= reach;
	}

	private static BlockState skin(Stuff s, int h, double theta, double rho, int ix, int iz, int y) {
		if (h < 14) {
			return s.dark;
		}
		if (black(h, theta)) {
			return s.black;
		}
		if (h >= 194 && h < 212 && h % 6 < 1) {
			return s.blue;
		}
		if (h < 64) {
			double share = (64 - h) / 50.0 * 0.75;
			if (Noise.unit(Noise.hash(77, ix + 99, y, iz + 99)) < share) {
				return Noise.unit(Noise.hash(78, ix, y, iz)) < 0.35 ? s.ice : s.frost;
			}
		}
		double sector = (theta + Math.PI) / (Math.PI / 12);
		boolean seam = Math.abs(sector - Math.round(sector)) * (Math.PI / 12) * rho < 0.5 || h % 24 == 0;
		return seam ? s.grey : s.white;
	}

	private static void rocket(Column c, At at, Stuff s) {
		int y0 = at.base, ix = (int) Math.round(at.lx), iz = (int) Math.round(at.lz), floor = y0 + DECK + 1;
		double rho = Math.hypot(ix, iz), theta = Math.atan2(iz, ix);
		// Five engine bells hang in the hole, and four hold-down posts stand round the skirt.
		for (int h = -11; h <= -1; h++) {
			double bell = 1.6 + 1.6 * (-h - 1) / 10.0;
			for (int[] at5 : new int[][] {{0, 0}, {5, 5}, {-5, 5}, {5, -5}, {-5, -5}}) {
				double d = Math.hypot(ix - at5[0], iz - at5[1]);
				if (d <= bell) {
					c.set(floor + h, d > bell - 1 ? s.steel : s.dark);
				}
			}
		}
		if (Math.abs(ix) >= 12 && Math.abs(ix) <= 13 && Math.abs(iz) >= 12 && Math.abs(iz) <= 13) {
			c.fill(floor, floor + 5, s.red);
		}
		if (rho > 19) {
			return;
		}
		for (int h = 0; h <= ROCKET; h++) {
			double r = radius(h);
			int y = floor + h;
			if (fin(ix, iz, h)) {
				c.set(y, s.black);
				continue;
			}
			if (rho > r) {
				continue;
			}
			// The capsule's room, reached from the last arm by a hatch on the east side.
			if (h == 199 && rho < 7) {
				c.set(y, rho < 3 ? s.quartz : s.carpet);
				continue;
			}
			if (h >= 200 && h <= 206 && rho < 6.4) {
				c.set(y, h == 206 && Math.floorMod(ix + iz, 3) == 0 ? s.lamp : s.air);
				if (h == 200 && rho > 4 && rho < 6 && Math.floorMod(ix + iz, 2) == 0) {
					c.set(y, s.chair);
				}
				continue;
			}
			if (h >= 200 && h <= 202 && ix > 0 && Math.abs(iz) <= 1 && rho >= 6.4) {
				c.set(y, s.air);
				continue;
			}
			c.set(y, rho > r - 1.3 ? skin(s, h, theta, rho, ix, iz, y) : s.white);
		}
		if (rho < 0.7) {
			for (int h = 233; h <= 240; h++) {
				c.set(floor + h, h == 240 ? s.red : s.steel);
			}
		}
	}

	// the tower

	/** How far along the loop of the stair a column is, from the middle of the west side going south: 96 to the turn. */
	private static int perimeter(int dx, int dz) {
		if (Math.abs(dx) >= Math.abs(dz)) {
			return dx < 0 ? (dz >= 0 ? dz : 96 + dz) : 48 - dz;
		}
		return dz > 0 ? 24 + dx : 72 - dx;
	}

	private static BlockState step(Stuff s, int dx, int dz) {
		if (Math.abs(dx) >= Math.abs(dz)) {
			return dx < 0 ? s.stepS : s.stepN;
		}
		return dz > 0 ? s.stepE : s.stepW;
	}

	private static void tower(Column c, At at, Stuff s) {
		int y0 = at.base, dx = (int) Math.round(at.lx), dz = (int) Math.round(at.lz), ax = Math.abs(dx), az = Math.abs(dz), rho = Math.max(ax, az);
		int floor = y0 + DECK;
		if (ax >= 14 && az >= 14) {
			c.fill(floor + 1, y0 + TOWER, s.red);
			if (ax == 14 && az == 14) {
				for (int g = 10; g < TOWER - DECK; g += 20) {
					c.set(floor + g, s.lamp);
				}
			}
			return;
		}
		if (rho >= 16) {
			shell(c, s, dx, dz, floor);
		} else if (rho >= 10 && rho <= 14) {
			stairs(c, s, y0, dx, dz, rho);
		}
		if (rho <= 17) {
			c.set(y0 + TOWER, rho >= 14 ? s.girder : s.steel);
		}
		if (dx == 0 && dz == 0) {
			c.fill(y0 + TOWER + 1, y0 + TOWER + 9, s.bars);
			c.set(y0 + TOWER + 10, s.lamp);
			c.set(y0 + TOWER + 11, s.rod);
		}
	}

	/** The lattice that walls the tower: girders every 20, a post in the middle of each face and crossed braces in every panel. */
	private static void shell(Column c, Stuff s, int dx, int dz, int floor) {
		int t = Math.abs(dx) >= Math.abs(dz) ? dz : dx;
		boolean west = dx <= -16 && Math.abs(dz) <= 3;
		int q = t < 0 ? t + 13 : t - 1;
		for (int g = 1; g <= TOWER - DECK - 1; g++) {
			int h = g % 20;
			if (west) {
				boolean open = false;
				for (int y : ARMS) {
					open |= g > y - DECK && g <= y - DECK + 4;
				}
				if (open) {
					continue;
				}
			}
			boolean girder = h == 0 || t == 0 || Math.abs(t) < 14 && t != 0 && (Math.abs(q * 20 / 12.0 - h) < 1.2 || Math.abs((12 - q) * 20 / 12.0 - h) < 1.2);
			if (girder) {
				c.set(floor + g, s.girder);
			} else if (h == 10 && Math.abs(t) == 13) {
				c.set(floor + g, s.lamp);
			}
		}
	}

	/** The stair: three wide round the inside of the tower, a rise of 10 along each side, flat at the turns, 40 for every time round. */
	private static void stairs(Column c, Stuff s, int y0, int dx, int dz, int rho) {
		int p = perimeter(dx, dz), j = p / 24, m = p % 24;
		boolean corner = Math.abs(dx) >= 11 && Math.abs(dz) >= 11, stair = m >= 1 && m <= 10 && !corner;
		int rise = 10 * j + Math.min(m, 10);
		BlockState step = step(s, dx, dz);
		for (int k = 0; k < 6; k++) {
			int y = y0 + DECK + 40 * k + rise;
			if (rho >= 11 && rho <= 13) {
				c.set(y, stair ? step : s.steel);
				c.set(y - 1, s.girder);
			} else if (!(rho == 14 && dx < 0 && Math.abs(dz) <= 3)) {
				c.set(y + 1, s.bars);
				c.set(y + 2, s.bars);
			}
		}
	}

	/** A swing arm: a walkway 7 wide at the height of one of the tower's west landings, with a truss on each side, out to the rocket. */
	private static void arm(Column c, At at, Stuff s, int y) {
		int y0 = at.base, v = (int) Math.floor(at.v), post = Math.floorMod((int) Math.floor(at.u), 4);
		c.set(y0 + y, s.steel);
		c.set(y0 + y - 1, s.girder);
		if (Math.abs(v - 3) <= 1 && post == 0) {
			c.set(y0 + y - 2, s.girder);
		}
		if (v == 0 || v == 6) {
			for (int h = 1; h <= 4; h++) {
				c.set(y0 + y + h, post == 0 ? s.red : h == 4 ? s.girder : s.bars);
			}
		}
		if (v == 3 && post == 2) {
			c.set(y0 + y + 1, s.lantern);
		}
	}

	/** The causeway: white stone 12 wide with a kerb, a lamp every 40 and its number painted in blue at 100, 500 and 900. */
	private static void causeway(Column c, At at, Stuff s) {
		int y0 = at.base, v = (int) Math.floor(at.v), u = (int) Math.floor(at.u);
		boolean kerb = v < 1 || v >= 11;
		BlockState top = kerb ? s.stone : v == 5 || v == 6 ? (Math.floorMod(u, 8) < 4 ? s.white : s.calcite) : s.calcite;
		c.set(y0, top);
		for (int n = 0; n < 3; n++) {
			int u0 = 100 + 400 * n;
			if (v >= 3 && v < 9 && u >= u0 && u < u0 + 10 && ink(n + 1, v - 3, u0 + 9 - u, 2)) {
				c.set(y0, s.blue);
			}
		}
		if (kerb) {
			c.set(y0 + 1, s.stone);
			if (v == 0 && Math.floorMod(u, 40) == 0) {
				c.fill(y0 + 2, y0 + 5, s.bars);
				c.set(y0 + 6, s.lamp);
			}
		}
	}

	/** A little cloud of vapour at a spot on the hill: three cubes of glass that swell and drift out and in again. */
	private static void vapour(Scene scene, Stuff s, BlockPos spot) {
		long h = Noise.hash(9, spot.getX(), spot.getZ());
		List<BlockDisplayElement> cubes = new ArrayList<>();
		List<Xf> in = new ArrayList<>(), out = new ArrayList<>();
		for (int i = 0; i < 3; i++) {
			double size = 5 + 4 * Noise.unit(Noise.hash(h, i, 3)), side = (i - 1) * 4.0;
			Xf a = Xf.at(side - size / 2, 0, -size / 2).scale((float) size, (float) (size * 0.6), (float) size);
			Xf b = Xf.at(side * 1.7 - size * 0.7, 1.4, -size * 0.7).scale((float) (size * 1.4), (float) (size * 0.9), (float) (size * 1.4));
			in.add(a);
			out.add(b);
			cubes.add(scene.add(Displays.fullBright(Displays.block(s.cloud, a))));
		}
		boolean[] swell = {false};
		scene.every(70, () -> {
			swell[0] = !swell[0];
			for (int i = 0; i < cubes.size(); i++) {
				scene.tween(cubes.get(i), swell[0] ? out.get(i) : in.get(i), 66);
			}
		});
	}

	// the crawlerway and the hall

	/** The road and the hall at the end of it. {@code from} is the pad's middle: the road starts at its east edge. */
	public static SetPiece crawlerway(Places p, int base, Palette palette) {
		Stuff s = new Stuff(palette);
		int x = p.padX() + HILL + 12, z = p.padZ(), end = x + ROAD, hx = end + HALL_X / 2, hz = z;
		SetPiece.Builder b = SetPiece.at("The Crawlerway", x, z, base).apron(64);
		b.add(new Strip(x, z, end, z, 40).reaches(0, 8).section((c, at) -> road(c, at, s)));
		b.add(new Rect(hx, hz, HALL_X, HALL_Z).reaches(2, HALL_Y + 2).section((c, at) -> hall(c, at, s)));
		b.add(Ring.whole(hx - 70, hz, 14, 14).reaches(0, 90).section((c, at) -> stage(c, at, s)));
		return b.zone("hall", HALL_X / 2 + ROAD, 1, 0).zone("door", ROAD, 1, 0).build();
	}

	/** Two lanes of white stone with a median and a kerb, a lamp every 60, and a number in blue every 250. */
	private static void road(Column c, At at, Stuff s) {
		int y0 = at.base, v = (int) Math.floor(at.v), u = (int) Math.floor(at.u);
		BlockState top;
		if (v < 2 || v >= 38) {
			top = s.stone;
		} else if (v < 5 || v >= 35 || v >= 19 && v < 21) {
			top = s.gravel;
		} else if (v >= 8 && v < 10 || v >= 30 && v < 32) {
			top = s.grey;
		} else {
			top = Noise.unit(Noise.hash(8, at.x, at.z)) < 0.06 ? s.white : s.calcite;
		}
		int number = (u - 20) / 250 + 1, mile = Math.floorMod(u - 20, 250);
		if (u >= 20 && number <= 12 && mile < 20) {
			int width = (4 * Integer.toString(number).length() - 1) * 4;
			if (ink(number, v - (40 - width) / 2.0, 19 - mile, 4)) {
				top = s.blue;
			}
		}
		c.set(y0, top);
		if (v < 2) {
			c.set(y0 + 1, s.stone);
			if (u % 60 == 0) {
				c.fill(y0 + 2, y0 + 7, s.bars);
				c.set(y0 + 8, s.lamp);
			}
		}
		if (v >= 38 && u % 60 == 30) {
			c.fill(y0 + 1, y0 + 6, s.bars);
			c.set(y0 + 7, s.lamp);
		}
	}

	/** How far round the walk along the inside of the hall's wall a column is, from the middle of its west side going south. */
	private static double lap(double dx, double dz, double hx, double hz) {
		double west = hz, south = 2 * hx, east = 2 * hz;
		if (Math.abs(dx) / hx >= Math.abs(dz) / hz) {
			if (dx < 0) {
				return dz >= 0 ? dz : 2 * (2 * hx + 2 * hz) + dz;
			}
			return west + south + (hz - dz);
		}
		return dz > 0 ? west + (dx + hx) : west + south + east + (hx - dx);
	}

	private static void hall(Column c, At at, Stuff s) {
		int y0 = at.base, dx = (int) Math.round(at.lx), dz = (int) Math.round(at.lz);
		double edge = at.edge;
		c.set(y0, Noise.unit(Noise.hash(4, at.x, at.z)) < 0.05 ? s.grey : s.pad);
		if (edge < 4) {
			boolean doorway = dx < 0 && Math.abs(dz) <= 38;
			c.fill(y0 + 1, y0 + HALL_Y - 5, Math.floorMod(dx + dz, 20) < 2 ? s.grey : s.white);
			c.fill(y0 + 118, y0 + 125, s.blue);
			c.fill(y0 + HALL_Y - 4, y0 + HALL_Y - 1, s.pad);
			if (edge < 1) {
				c.fill(y0 + HALL_Y, y0 + HALL_Y + 1, s.white);
			}
			if (doorway) {
				c.fill(y0 + 1, y0 + 190, s.air);
				c.fill(y0 + 191, y0 + 196, s.dark);
				c.set(y0, s.basalt);
			} else if (dx < 0 && Math.abs(dz) <= 41 && edge < 1) {
				c.fill(y0 + 1, y0 + 196, s.black);
			}
			return;
		}
		double hx = HALL_X / 2.0 - 6, hz = HALL_Z / 2.0 - 6, around = 4 * hx + 4 * hz, pitch = 2 * around / 219;
		double lap = lap(dx, dz, hx, hz);
		boolean walk = edge < 9;
		int low = (int) Math.floor(lap / pitch), high = (int) Math.floor((lap + around) / pitch);
		boolean stair = Math.floor(lap / pitch) != Math.floor((lap - 1) / pitch);
		boolean skylight = Math.abs(dz) < 20 && Math.floorMod(dx, 40) < 30;
		if (!(walk && high >= 205)) {
			c.fill(y0 + HALL_Y - 4, y0 + HALL_Y - 1, skylight ? s.clear : s.pad);
		}
		if (walk) {
			BlockState step = stair ? stairFor(s, dx, dz) : s.steel;
			for (int y : new int[] {low, high}) {
				if (y > 0 && y < HALL_Y) {
					c.set(y0 + y, step);
					c.set(y0 + y - 1, s.girder);
					if (edge < 4.5 || edge >= 8) {
						c.set(y0 + y + 1, s.bars);
						c.set(y0 + y + 2, s.bars);
					}
				}
			}
		} else {
			if (Math.floorMod(dx, 20) == 0 && Math.floorMod(dz, 20) == 0) {
				c.set(y0 + HALL_Y - 5, s.hang);
			}
			if (Math.floorMod(dx, 40) == 20 && Math.floorMod(dz, 40) == 20) {
				c.set(y0, s.lamp);
			}
			// The crane: two rails along the hall high up, each on a column at both ends.
			if ((Math.abs(dx) == 100 || Math.abs(dx) == 101) && Math.abs(dz) < 92) {
				c.fill(y0 + 170, y0 + 172, s.girder);
			}
			if (Math.abs(dz) >= 80 && Math.abs(dz) < 84 && Math.abs(Math.abs(dx) - 100) < 3) {
				c.fill(y0 + 1, y0 + 169, s.red);
			}
		}
	}

	private static BlockState stairFor(Stuff s, int dx, int dz) {
		if (Math.abs(dx) / (HALL_X / 2.0) >= Math.abs(dz) / (HALL_Z / 2.0)) {
			return dx < 0 ? s.stepS : s.stepN;
		}
		return dz > 0 ? s.stepE : s.stepW;
	}

	/** One stage of the rocket standing in the hall, waiting for the rest. */
	private static void stage(Column c, At at, Stuff s) {
		int y0 = at.base, ix = (int) Math.round(at.lx), iz = (int) Math.round(at.lz);
		double rho = Math.hypot(ix, iz), theta = Math.atan2(iz, ix);
		if (rho > 13.5) {
			return;
		}
		for (int h = 14; h < 100 && rho <= 13; h++) {
			c.set(y0 + 1 + h - 14, rho > 11.7 ? skin(s, h, theta, rho, ix, iz, y0 + h) : s.white);
		}
	}

	// the stand

	/** The stand, its board, the press deck and the brochure, built round {@code standX, standZ} with the tiers facing north. */
	public static SetPiece stand(Places p, int base, Palette palette) {
		Stuff s = new Stuff(palette);
		int x = p.standX(), z = p.standZ(), bx = x - 110, bz = z - 14, px = x - 220, pz = z + 30, cx = x + 100, cz = z + 120;
		SetPiece.Builder b = SetPiece.at("The Stand", x, z, base).apron(64);
		b.add(new Rect(x, z - 14, 341, 28).reaches(0, 16).section((c, at) -> plaza(c, at, s)));
		b.add(new Rect(x, z + 70, 321, 140).reaches(0, 62).section((c, at) -> tiers(c, at, s)));
		b.add(new Rect(cx, cz, 22, 34).reaches(0, 26).section((c, at) -> brochure(c, at, s)));
		b.add(new Rect(bx, bz, 40, 4).reaches(0, 22).section((c, at) -> board(c, at, s)));
		b.add(new Rect(px, pz, 69, 49).reaches(0, 18).section((c, at) -> press(c, at, s)));
		b.mover(Mover.at(3, List.of(new BlockPos(x, base + 15, z + 50)), (scene, spot) -> pass(scene, s)));
		b.mover(Mover.at(2, List.of(new BlockPos(bx, base + 13, bz + 1)), (scene, spot) -> clock(scene, s)));
		return b.zone("subject", 0, 15, 50).zone("thin", 100, 26, 122).zone("post", -220, 4, 30).zone("board", -110, 12, -14).zone("camera", -220, 4, 16).build();
	}

	private static void plaza(Column c, At at, Stuff s) {
		int y0 = at.base, u = (int) Math.floor(at.u), v = (int) Math.floor(at.v);
		double r = Noise.unit(Noise.hash(3, at.x, at.z));
		c.set(y0, Math.floorMod(u, 24) < 2 ? s.grey : r < 0.1 ? s.sand : s.calcite);
		if (v < 1 && Math.floorMod(u, 40) == 20) {
			// A loudspeaker on a pole: a black box with a grille toward the pad.
			c.fill(y0 + 1, y0 + 11, s.bars);
			c.fill(y0 + 12, y0 + 14, s.black);
			c.set(y0 + 13, s.clear);
			c.set(y0 + 15, s.lamp);
		}
	}

	/** The tiers: 25 rows 4 deep rising 1 each, seats on the third block of every row, aisles every 24, a hall under the middle ones and a back walk. */
	private static void tiers(Column c, At at, Stuff s) {
		int y0 = at.base, u = (int) Math.floor(at.u), v = (int) Math.floor(at.v), w = (int) at.length;
		boolean walk = v >= 100;
		int row = walk ? 24 : v / 4, col = v % 4, y = y0 + 1 + row;
		boolean aisle = Math.floorMod(u - 8, 24) < 3;
		boolean hall = v >= 44 && v < 92;
		c.fill(y0 + 1, y - 1, s.pad);
		if (hall) {
			boolean end = u < 2 || u >= w - 2, door = aisle && Math.floorMod(v, 16) < 3 || end && v >= 66 && v < 71;
			if (!end && (!aisle || door) || end && door) {
				c.fill(y0 + 1, y - 2, s.air);
				if (Math.floorMod(u, 12) == 6 && Math.floorMod(v, 8) == 4) {
					c.set(y - 1, s.lamp);
				}
				if (!aisle && Math.floorMod(u, 12) < 3 && Math.floorMod(v, 24) == 12) {
					c.set(y0 + 1, s.barrel);
				}
			}
		}
		if (walk) {
			c.set(y, Math.floorMod(u, 6) < 3 ? s.blue : s.white);
			if (v >= 138) {
				c.set(y + 1, s.bars);
				c.set(y + 2, s.bars);
			}
			if (v == 100) {
				c.set(y, s.riserS);
			}
		} else if (col == 0) {
			c.set(y, s.riserS);
		} else {
			c.set(y, Math.floorMod(u / 6, 2) == 0 ? s.white : s.blue);
			if (col == 2 && !aisle && u > 1 && u < w - 2) {
				c.set(y + 1, s.seat);
			}
		}
		if (aisle && !walk && col != 0 && row % 4 == 3) {
			c.set(y, s.lamp);
		}
		// The roof over the back two thirds, pitched down toward the front, on masts, with stripes of the pass's blue.
		if (v >= 28) {
			int roof = y0 + 38 + (v - 28) * 14 / 110;
			BlockState stripe = Math.floorMod(u / 12, 3) == 0 ? s.blue : s.white;
			c.set(roof, stripe);
			c.set(roof + 1, stripe);
			if ((v >= 28 && v < 30 || v >= 136 && v < 138) && Math.floorMod(u, 40) < 2) {
				c.fill(walk || v >= 100 ? y0 + 26 : y + 1, roof - 1, s.red);
			}
			if (Math.floorMod(u, 16) == 8 && Math.floorMod(v, 16) == 8) {
				c.set(roof - 1, s.hang);
			}
		}
	}

	/** A hole the shape of a folded brochure on the back walk: the cover printed round it and the night sea in the bottom. */
	private static void brochure(Column c, At at, Stuff s) {
		int y = at.base + 25, u = (int) Math.floor(at.u), v = (int) Math.floor(at.v);
		boolean hole = u >= 7 && u < 15 && v >= 10 && v < 28;
		boolean wall = !hole && u >= 6 && u < 16 && v >= 9 && v < 29;
		if (hole) {
			int depth = u < 11 ? 14 : 10;
			c.fill(y - depth + 1, y, s.air);
			c.set(y - depth, Noise.unit(Noise.hash(2, u, v)) < 0.08 ? s.lamp : s.lapis);
			return;
		}
		if (wall) {
			c.fill(y - 14, y, s.blue);
			return;
		}
		BlockState top = s.blue;
		if (v < 8 && u < 22) {
			char ink = SHIP[v].charAt(u);
			top = ink == 'w' ? s.white : ink == 'b' ? s.black : ink == 'r' ? s.red : s.blue;
		} else if ((v == 31 || v == 33) && Math.floorMod(u, 5) < 4 && u > 1 && u < 20) {
			top = s.white;
		}
		c.set(y, top);
	}

	/** The board's frame: a black slab 40 wide on two pylons. The numbers on it are a moving text. */
	private static void board(Column c, At at, Stuff s) {
		int y0 = at.base, u = (int) Math.floor(at.u), v = (int) Math.floor(at.v);
		if (u < 2 || u >= 38) {
			c.fill(y0 + 1, y0 + 20, s.red);
			c.set(y0 + 21, s.lamp);
		}
		if (v == 1) {
			c.fill(y0 + 8, y0 + 19, u < 1 || u >= 39 || Math.floorMod(u, 20) == 0 ? s.black : s.dark);
		}
	}

	/** The press deck: planks at 3 on posts, steps on every side, a camera on a tripod at the front pointed at the pad and a roll of film unrolled across the planks. */
	private static void press(Column c, At at, Stuff s) {
		int y0 = at.base, lx = (int) Math.round(at.lx), lz = (int) Math.round(at.lz);
		int dxo = Math.abs(lx) - 30, dzo = Math.abs(lz) - 20;
		if (dxo > 0 || dzo > 0) {
			int far = Math.max(dxo, dzo);
			if (far <= 2) {
				int y = y0 + 3 - far;
				c.fill(y0 + 1, y - 1, s.plank);
				c.set(y, dxo >= dzo ? (lx < 0 ? s.plankE : s.plankW) : (lz < 0 ? s.plankS : s.plankN));
			}
			return;
		}
		c.set(y0 + 3, s.plank);
		if (Math.abs(lx) >= 29 && Math.abs(lz) >= 19) {
			c.fill(y0 + 1, y0 + 2, s.log);
		}
		boolean frame = Math.abs(lx) == 30 || Math.abs(lz) == 20;
		boolean gap = lz == -20 || Math.abs(lz) < 6 && Math.abs(lx) == 30 || lz == 20 && Math.abs(lx) < 6;
		if (frame && !gap) {
			c.set(y0 + 4, s.bars);
			c.set(y0 + 5, s.bars);
		}
		// The tripod: three legs of dark log meeting under the camera, which has its lens toward the north.
		for (int a = 0; a < 360; a += 120) {
			for (int h = 1; h <= 10; h++) {
				double r = (10 - h) * 0.7;
				int ix = (int) Math.round(Math.cos(Math.toRadians(a + 90)) * r), iz = (int) Math.round(Math.sin(Math.toRadians(a + 90)) * r) - 14;
				if (lx == ix && lz == iz) {
					c.set(y0 + 3 + h, s.darklog);
				}
			}
		}
		if (Math.abs(lx) <= 2 && lz >= -17 && lz <= -12) {
			c.fill(y0 + 14, y0 + 16, s.black);
		}
		if (Math.abs(lx) <= 1 && lz >= -19 && lz <= -18) {
			c.fill(y0 + 14, y0 + 16, s.clear);
		}
		// The film: frames of the same second, one after another, with a hole down each edge.
		if (lz >= 10 && lz < 17 && lx >= -26 && lx < 14) {
			int u = lx + 26, v = lz - 10;
			boolean holes = v == 0 || v == 6;
			BlockState here = s.black;
			if (!holes && Math.floorMod(u, 10) < 9) {
				here = s.white;
				int fu = Math.floorMod(u, 10), fv = v - 1;
				if (fu == 4 && fv >= 1 && fv <= 3 || (fu == 3 || fu == 5) && fv == 4) {
					here = s.black;
				}
			} else if (holes && Math.floorMod(u, 4) < 2) {
				here = s.white;
			}
			c.set(y0 + 3, here);
		}
		double reel = Math.hypot(lx - 21, lz - 13);
		if (reel < 6) {
			c.set(y0 + 3, reel < 1.5 ? s.steel : reel < 4 ? s.black : s.dark);
			if (reel >= 1.5 && reel < 4) {
				c.set(y0 + 4, s.black);
			}
		}
		if (lx >= -12 && lx <= -4 && lz == 18) {
			c.set(y0 + 4, s.table);
		}
		if (Math.floorMod(lx, 12) == 0 && Math.abs(lz) == 20) {
			c.fill(y0 + 4, y0 + 6, s.log);
			c.set(y0 + 7, s.lamp);
		}
	}

	/** The pass: a blue card on a black lanyard that turns slowly in the air over the seat where it was left. */
	private static void pass(Scene scene, Stuff s) {
		BlockDisplayElement card = scene.add(Displays.fullBright(Displays.block(s.blue, Xf.at(-0.45, 0.3, -0.04).scale(0.9f, 1.3f, 0.08f))));
		BlockDisplayElement strip = scene.add(Displays.fullBright(Displays.block(s.white, Xf.at(-0.35, 0.95, -0.05).scale(0.7f, 0.18f, 0.1f))));
		BlockDisplayElement cord = scene.add(Displays.block(s.black, Xf.at(-0.05, 1.6, -0.03).scale(0.1f, 0.9f, 0.06f)));
		boolean[] up = {false};
		scene.every(60, () -> {
			up[0] = !up[0];
			float lift = up[0] ? 0.25f : 0;
			scene.tween(card, Xf.at(-0.45, 0.3 + lift, -0.04).scale(0.9f, 1.3f, 0.08f).rotY(up[0] ? 25 : -25), 56);
			scene.tween(strip, Xf.at(-0.35, 0.95 + lift, -0.05).scale(0.7f, 0.18f, 0.1f).rotY(up[0] ? 25 : -25), 56);
			scene.tween(cord, Xf.at(-0.05, 1.6 + lift, -0.03).scale(0.1f, 0.9f, 0.06f).rotY(up[0] ? 25 : -25), 56);
		});
	}

	/** The board's numbers: what the count reads, drawn large and changed once a second. */
	private static void clock(Scene scene, Stuff s) {
		TextDisplayElement text = Displays.billboard(Displays.fullBright(Displays.text(Txt.of("&fT minus 10"), Xf.at(0, 0, 0).scale(9f))), Display.BillboardConstraints.CENTER);
		scene.add(text);
		scene.every(20, () -> {
			long now = scene.level().getGameTime();
			int n = number(now);
			String line = n == 0 ? "&7Standing by" : phase(now) >= 1 ? "&bT minus 1 and holding" : "&fT minus " + n;
			text.setText(Txt.of(line));
			scene.touch();
		});
	}
}
