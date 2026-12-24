package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The circle of A11 The Longest Day: thirty sarsen uprights 48 high in a ring 320 across with a closed ring of
 * lintels on top, a horseshoe of five trilithons inside it open to the sun (the tallest 64 high), a ditch and bank 500 across with a
 * way through at each of the four axes, an avenue of two low banks running 2,400 out to the east with one stone 30 high in it at the
 * 800 mark, a fallen stone, an altar stone and a hole the shape of a postage stamp. The sun stands in the east and never moves, so
 * every stone throws a shadow to the west and it is painted on the turf. Everything can be walked: stairs of half blocks climb to the
 * lintel ring from the north and the south, and a bridge runs from the lintel ring to the top of each trilithon.
 */
public final class StoneCircle {
	/** The outer radius of the ring of uprights, how many stand in it, how high they are and how high the lintels end. */
	public static final int R = 160;
	public static final int STONES = 30;
	public static final int UPRIGHT = 48;
	public static final int TOP = 56;
	/** The ditch and bank, from the outer edge in. */
	public static final int BANK_OUT = 250;
	public static final int BANK_IN = 210;
	/** The avenue starts at the bank and runs this far, with its stone this far along it. */
	public static final int AVENUE_START = 250;
	public static final int AVENUE = 2400;
	public static final int HEEL_AT = 800;
	public static final int HEEL = 30;
	/** How high the tops of the trilithons are: the apex, the pair beside it and the pair at the open end. */
	public static final int APEX = 64;
	public static final int MID = 58;
	public static final int OUTER = 52;
	/** How far from the middle the trilithons stand and how long each is. */
	static final int HORSESHOE = 66;
	static final int TRILITHON = 36;
	static final int GAP = 16;
	private static final int LEG = 12;
	private static final int LINTEL = 8;
	private static final int RAMP_RISE = 56;
	/** The ground the stones throw their shadows on lies this far west of each of them. */
	private static final double SHADOW = 84;
	/** Where each trilithon's middle is from the circle's middle and how high its top is. */
	private static final double[] TRI_ANGLE = {Math.PI, Math.PI - Math.PI / 3, Math.PI + Math.PI / 3, Math.PI - 2 * Math.PI / 3, Math.PI + 2 * Math.PI / 3};
	private static final int[] TRI_TOP = {APEX, MID, MID, OUTER, OUTER};
	/** Middles of the thirty uprights, from the middle of the circle. */
	private static final double[] UP_X = new double[STONES];
	private static final double[] UP_Z = new double[STONES];

	static {
		for (int k = 0; k < STONES; k++) {
			double t = (k + 0.5) / STONES * Math.PI * 2;
			UP_X[k] = (R - LEG / 2.0) * Math.cos(t);
			UP_Z[k] = (R - LEG / 2.0) * Math.sin(t);
		}
	}

	private StoneCircle() {
	}

	/** The blocks that belong to the copy itself. The rest of what it is built of is looked up here. */
	public record Palette(BlockState sarsen, BlockState chalk, BlockState turf) {
	}

	/** The circle on a copy's land: its middle 700 to 1,300 blocks out to the east side of the world, so the avenue runs away from the way in. */
	public static SetPiece circle(long seed, int base, Palette palette) {
		int[] at = SetPiece.spot(seed, 21, 700, 1300);
		return circle(Math.max(700, Math.abs(at[0])), at[1] / 2, base, palette);
	}

	public static SetPiece circle(int x, int z, int base, Palette palette) {
		Stuff s = new Stuff(palette);
		SetPiece.Builder b = SetPiece.at("The Circle", x, z, base).apron(64);
		b.add(new Ring(x, z, BANK_OUT, BANK_OUT, BANK_IN, BANK_IN).reaches(8, 12).section((c, at) -> bank(c, at, s)));
		int start = x + AVENUE_START, end = start + AVENUE;
		b.add(new Strip(start, z - 22, end, z - 22, 14).reaches(0, 7).section((c, at) -> avenueBank(c, at, s)));
		b.add(new Strip(start, z + 22, end, z + 22, 14).reaches(0, 7).section((c, at) -> avenueBank(c, at, s)));
		b.add(new Strip(start + HEEL_AT - 2, z, x - 30, z, 5).reaches(0, 0).section((c, at) -> c.set(at.base, s.shade)));
		b.add(Ring.whole(x, z, R - LEG, R - LEG).reaches(0, 0).section((c, at) -> floor(c, at, s)));
		b.add(new Ring(x, z, R, R, R - LEG, R - LEG).bays(STONES).reaches(0, TOP + 1).section((c, at) -> uprights(c, at, s)));
		b.add(new Strip(x, z - 272, x, z - R, 12).reaches(10, TOP + 1).section((c, at) -> ramp(c, at, s)));
		b.add(new Strip(x, z + 272, x, z + R, 12).reaches(10, TOP + 1).section((c, at) -> ramp(c, at, s)));
		for (int k = 0; k < TRI_ANGLE.length; k++) {
			double a = TRI_ANGLE[k], cx = x + HORSESHOE * Math.cos(a), cz = z + HORSESHOE * Math.sin(a), tx = -Math.sin(a), tz = Math.cos(a);
			int top = TRI_TOP[k];
			b.add(new Strip((int) Math.round(cx - tx * TRILITHON / 2), (int) Math.round(cz - tz * TRILITHON / 2), (int) Math.round(cx + tx * TRILITHON / 2),
				(int) Math.round(cz + tz * TRILITHON / 2), 8).reaches(0, top + 1).section((c, at) -> trilithon(c, at, s, top)));
		}
		for (int k = 0; k < TRI_ANGLE.length; k++) {
			double a = TRI_ANGLE[k];
			int top = TRI_TOP[k];
			b.add(new Strip((int) Math.round(x + 146 * Math.cos(a)), (int) Math.round(z + 146 * Math.sin(a)), (int) Math.round(x + (HORSESHOE + 2) * Math.cos(a)),
				(int) Math.round(z + (HORSESHOE + 2) * Math.sin(a)), 6).reaches(3, Math.max(top, TOP) + 3).section((c, at) -> bridge(c, at, s, top)));
		}
		b.add(new Rect(start + HEEL_AT, z, 9, 6).reaches(0, HEEL).section((c, at) -> heel(c, at, s)));
		b.add(new Rect(x - 30, z, 24, 9).reaches(0, 4).section((c, at) -> altar(c, at, s)));
		b.add(new Strip(x - 130, z - 130, x - 96, z - 146, 10).reaches(0, 10).section((c, at) -> fallen(c, at, s)));
		b.add(new Rect(x - 70, z - 178, 12, 16).reaches(6, 2).section((c, at) -> stamp(c, at, s)));
		return b.zone("subject", -30, 4, 0).zone("thin", -70, 1, -178).zone("post", -(BANK_OUT - 12), 11, 22).build();
	}

	/** The blocks, looked up once for each circle. */
	private static final class Stuff {
		final BlockState air = Blk.of("air"), sarsen, chalk, turf, lichen = Blk.of("sandstone"), moss = Blk.of("moss_block"), worn = Blk.of("andesite"),
			shade = Blk.of("green_terracotta"), stone = Blk.of("polished_diorite"), slab = Blk.of("polished_diorite_slab[type=bottom]"), kerb = Blk.of("stone_bricks"),
			red = Blk.of("red_terracotta"), glass = Blk.of("red_stained_glass"), glow = Blk.of("shroomlight"), chair = Blk.of("oak_stairs[facing=west]"),
			blanket = Blk.of("red_carpet"), top = Blk.of("smooth_stone"), log = Blk.of("lectern[facing=east]"), flask = Blk.of("flower_pot");

		Stuff(Palette p) {
			this.sarsen = p.sarsen();
			this.chalk = p.chalk();
			this.turf = p.turf();
		}
	}

	/** How far off the nearer of the two axes, where the four ways through are. */
	private static double offAxis(At at) {
		return Math.min(Math.abs(at.lx), Math.abs(at.lz));
	}

	/** One block of stone: mostly sarsen, with patches of lichen in pale yellow and pale green and a few worn grey ones. */
	private static BlockState rock(Stuff s, int x, int y, int z) {
		double r = Noise.unit(Noise.hash(31, x >> 1, y >> 1, z >> 1));
		return r < 0.05 ? s.lichen : r < 0.09 ? s.moss : r > 0.93 ? s.worn : s.sarsen;
	}

	// bank, ditch and avenue

	/** The bank on the outside, a triangle 10 high with a slope of one, and the ditch inside it with a chalk floor 8 down. Four ways run through. */
	private static void bank(Column c, At at, Stuff s) {
		if (offAxis(at) < GAP) {
			return;
		}
		int y0 = at.base;
		double v = at.v;
		if (v < 20) {
			int h = (int) Math.round(10 - Math.abs(v - 10));
			if (h > 0) {
				c.fill(y0 + 1, y0 + h - 1, s.chalk);
				c.set(y0 + h, s.turf);
				// Folding chairs on the crest of the western bank, each with a blanket beside it, facing the sun.
				double angle = Math.atan2(at.lz, at.lx), off = Math.abs(Math.abs(angle) - Math.PI);
				if (off > 0.07 && off < 0.2 && v >= 9.2 && v < 10.8) {
					int along = Math.floorMod((int) at.u, 5);
					if (along == 0) {
						c.set(y0 + h + 1, s.chair);
					} else if (along == 2) {
						c.set(y0 + h + 1, s.blanket);
					} else if (along == 3 && Math.floorMod((int) at.u / 5, 4) == 0) {
						c.set(y0 + h + 1, s.flask);
					} else if (along == 4 && Math.floorMod((int) at.u / 5, 11) == 0) {
						c.set(y0 + h + 1, s.log);
					}
				}
			}
		} else {
			int depth = (int) Math.round(8 - Math.abs(v - 30) * 0.8);
			if (depth > 0) {
				c.fill(y0 - depth + 1, y0, s.air);
				c.set(y0 - depth, s.chalk);
			}
		}
	}

	/** One of the two low banks along the avenue, a triangle 6 high. */
	private static void avenueBank(Column c, At at, Stuff s) {
		int y0 = at.base, h = (int) Math.round(6 - Math.abs(at.v - 7) * 6 / 7.0);
		if (h > 0) {
			c.fill(y0 + 1, y0 + h - 1, s.chalk);
			c.set(y0 + h, s.turf);
		}
	}

	/** The shadow of each upright and each trilithon lies to the west of it on the turf: cold, dewy and dark green. */
	private static void floor(Column c, At at, Stuff s) {
		double x = at.lx, z = at.lz;
		for (int k = 0; k < STONES; k++) {
			if (x < UP_X[k] && x > UP_X[k] - SHADOW && Math.abs(z - UP_Z[k]) < 6.5) {
				c.set(at.base, s.shade);
				return;
			}
		}
		for (int k = 0; k < TRI_ANGLE.length; k++) {
			double cx = HORSESHOE * Math.cos(TRI_ANGLE[k]), cz = HORSESHOE * Math.sin(TRI_ANGLE[k]);
			if (x < cx && x > cx - 70 && Math.abs(z - cz) < 18 * Math.abs(Math.cos(TRI_ANGLE[k])) + 4) {
				c.set(at.base, s.shade);
				return;
			}
		}
	}

	// the ring and the horseshoe

	/** The uprights, 12 wide, with the lintels laid along the top of all of them in one closed ring and a kerb on the outer edge of the walk. */
	private static void uprights(Column c, At at, Stuff s) {
		int y0 = at.base;
		double mid = at.fromBayMiddle();
		boolean stone = mid < 7 && !(mid > 5.5 && (at.v < 1.5 || at.v > 10.5));
		if (stone) {
			for (int h = 1; h <= UPRIGHT; h++) {
				c.set(y0 + h, rock(s, at.x, y0 + h, at.z));
			}
		}
		for (int h = UPRIGHT + 1; h <= TOP; h++) {
			c.set(y0 + h, mid < 0.6 ? s.worn : rock(s, at.x, y0 + h, at.z));
		}
		if (at.v < 0.8 && Math.abs(at.lx) > 9 && Math.abs(at.lz) > 9) {
			c.set(y0 + TOP + 1, s.kerb);
		}
	}

	/** Half block steps: every column is half a block higher than the one before, so it can be walked up. */
	private static void climb(Column c, At at, Stuff s, int half, int from) {
		int y0 = at.base, full = half >> 1;
		c.fill(from, y0 + full, s.stone);
		if ((half & 1) == 1) {
			c.set(y0 + full + 1, s.slab);
		}
		if (at.v < 0.8 || at.v > at.width - 0.8) {
			c.set(y0 + full + ((half & 1) == 1 ? 2 : 1), s.kerb);
		}
	}

	/** A ramp of steps from the ground up to the lintel ring: 112 long and 56 up. */
	private static void ramp(Column c, At at, Stuff s) {
		climb(c, at, s, Math.min(2 * RAMP_RISE, (int) at.u), at.base - 10);
	}

	/** A trilithon: two legs 12 wide and a gap 12 wide between them, with a lintel 8 deep laid across the three. */
	private static void trilithon(Column c, At at, Stuff s, int top) {
		int y0 = at.base;
		double u = at.u;
		if (u < LEG || u > TRILITHON - LEG) {
			for (int h = 1; h <= top - LINTEL; h++) {
				c.set(y0 + h, rock(s, at.x, y0 + h, at.z));
			}
		}
		for (int h = top - LINTEL + 1; h <= top; h++) {
			c.set(y0 + h, u > LEG - 0.5 && u < LEG + 0.5 || u > TRILITHON - LEG - 0.5 && u < TRILITHON - LEG + 0.5 ? s.worn : rock(s, at.x, y0 + h, at.z));
		}
	}

	/** A bridge of half block steps from the walk on the lintel ring to the top of one trilithon, level at both ends. */
	private static void bridge(Column c, At at, Stuff s, int top) {
		double u = at.u, from = 28, to = 68;
		double t = u <= from ? 0 : u >= to ? 1 : (u - from) / (to - from);
		int half = 2 * TOP + (int) Math.round(t * 2 * (top - TOP)), full = half >> 1, y0 = at.base;
		c.fill(y0 + full - 2, y0 + full, s.stone);
		if ((half & 1) == 1) {
			c.set(y0 + full + 1, s.slab);
		}
		if (at.v < 0.8 || at.v > at.width - 0.8) {
			c.set(y0 + full + ((half & 1) == 1 ? 2 : 1), s.kerb);
		}
	}

	// the things in it

	/** The stone in the avenue, 30 high, leaning in a little at the top. */
	private static void heel(Column c, At at, Stuff s) {
		int h = HEEL - (int) (Math.max(0, 2.5 - at.edge) * 3), y0 = at.base;
		for (int y = 1; y <= h; y++) {
			c.set(y0 + y, rock(s, at.x, y0 + y, at.z));
		}
	}

	private static void altar(Column c, At at, Stuff s) {
		int y0 = at.base;
		c.fill(y0 + 1, y0 + 2, rock(s, at.x, y0 + 1, at.z));
		c.set(y0 + 3, s.top);
	}

	/** The stone that fell, lying on its side with its ends worn round. */
	private static void fallen(Column c, At at, Stuff s) {
		int h = 9 - (at.edge < 1.5 ? 2 : at.edge < 3 ? 1 : 0), y0 = at.base;
		for (int y = 1; y <= h; y++) {
			c.set(y0 + y, rock(s, at.x, y0 + y, at.z));
		}
	}

	/** A hole the shape of a postage stamp with a perforated edge, floored with red glass over a lamp so it glows the colour of carmine ink. */
	private static void stamp(Column c, At at, Stuff s) {
		int y0 = at.base;
		if (at.edge < 1.2) {
			if (Math.floorMod((int) (at.u + at.v), 2) == 0) {
				return;
			}
			c.set(y0, s.red);
			return;
		}
		if (at.edge < 2.2) {
			c.set(y0, s.red);
			return;
		}
		c.fill(y0 - 2, y0, s.air);
		c.set(y0 - 3, s.glass);
		c.set(y0 - 4, s.glow);
	}
}
