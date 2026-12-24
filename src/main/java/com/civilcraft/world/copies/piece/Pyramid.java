package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import java.util.List;
import java.util.function.Consumer;
import java.util.stream.Stream;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.StairsShape;
import org.jspecify.annotations.Nullable;

/**
 * The pyramid of F11: 1,000 by 1,000 at its foot and half built at 230. A course is five blocks high and stands four blocks further in
 * than the one under it, which is the slope the real one has. The lower courses have their white casing on, the ones above are bare. Four
 * ramps of mud brick go up it, each along the whole of one side, round the corner and half way along the next. Turned by a quarter the
 * pyramid is the same again but for its doors.
 *
 * <p>Places are counted from the middle: {@code px} east and {@code pz} south, each half a block off a whole number, so that all four sides
 * are alike. {@code h} is blocks over the desert, and people stand at {@code h + 1}.
 */
public final class Pyramid {
	public static final int HALF = 500;
	public static final int RISE = 5;
	public static final int RUN = 4;
	/** How many courses are laid, how high that is and how far the edge of the open field on top is from its middle. */
	public static final int COURSES = 46;
	public static final int TOP = COURSES * RISE;
	public static final int FIELD = HALF - COURSES * RUN;
	/** How wide a ramp is and how many blocks along it take it one block up. */
	public static final int WIDE = 30;
	public static final int SLOPE = 6;
	/** How far along a ramp the corner is, how high it is there and how far from the middle the side is at that height. */
	public static final int TURN = 882;
	public static final int CORNER = TURN / SLOPE;
	public static final double BEND = HALF - CORNER * RUN / (double) RISE;
	/** How far along a ramp its head is, without the level corner, and how far on it stays level with the field. */
	public static final int HEAD = TOP * SLOPE;
	public static final int LANDING = 36;
	/** About how many courses have their casing. */
	static final int CASED = 17;
	/** How much ground round its foot belongs to it. */
	static final int ROUND = 44;

	/** The blocks of the copy it is built of. {@code stair} is a stair of the casing. */
	public record Palette(BlockState sand, BlockState chalk, BlockState casing, BlockState stair, BlockState core, BlockState marked, BlockState painted, BlockState brick, BlockState ropeX, BlockState ropeZ, BlockState level) {
	}

	/** Where a column falls on a ramp: which one, how far along it, how far in from its outer edge and how high it is there, in half blocks. */
	public record Way(int ramp, double along, double in, int half) {
		public double high() {
			return half / 2.0;
		}
	}

	/** The first loaded sledge below the head of a ramp, how far apart they stand and how many there are on each. */
	public static final int FIRST_SLEDGE = HEAD - 60, SLEDGES_APART = 66, SLEDGES = 20;
	/** The middle of the lane the sledges wait in and of the one they go up by, from a ramp's outer edge. */
	public static final double WAITING = 22.5, GOING = 9.5;
	/** The camp of the people sent here: the inner corner of the first level corner of ramp 0, which they called the third. */
	public static final int CAMP = (int) Math.ceil(BEND);
	/** The sledge of theirs that stands just below it, counted from the head of that ramp. */
	public static final int CAMP_SLEDGE = 7;
	/** How far from the middle of a side the first flights of loose bricks begin, and how far it is from one to the next. */
	static final int FLIGHTS = 58, FLIGHTS_APART = 100;
	/** The posts between the two lanes of a ramp: how far in they stand, where the first is and how far it is to the next. */
	public static final int ARM = 16, ARMS_FROM = 8, ARMS_APART = 33;
	/** How far down the first and the second ledge of a ramp's outer wall are. */
	static final int LEDGE = 12;

	public final long seed;
	public final int x, z, base;
	private final Palette p;
	private final PyramidInside inside;
	private final PyramidTop field;
	private final PyramidCamp camp;
	private final BlockState air = Blocks.AIR.defaultBlockState(), wet = Blk.of("packed_mud"), slab = Blk.of("mud_brick_slab"), logX = Blk.of("stripped_oak_log[axis=x]"), logZ = Blk.of("stripped_oak_log[axis=z]"),
		post = Blk.of("stripped_oak_log"), plank = Blk.of("oak_slab"), candle = Blk.of("candle[candles=3,lit=true]"), glow = Blk.of("light[level=13]"), lantern = Blk.of("lantern"),
		pot = Blk.of("decorated_pot"), basket = Blk.of("composter"), roughStep = Blk.of("sandstone_slab"), hay = Blk.of("hay_block");
	private final BlockState[][] stairs = new BlockState[4][3];

	public Pyramid(long seed, int x, int z, int base, Palette palette) {
		this.seed = seed;
		this.x = x;
		this.z = z;
		this.base = base;
		this.p = palette;
		StairsShape[] shapes = {StairsShape.STRAIGHT, StairsShape.OUTER_LEFT, StairsShape.OUTER_RIGHT};
		for (int side = 0; side < 4; side++) {
			for (int i = 0; i < 3; i++) {
				stairs[side][i] = palette.stair.setValue(StairBlock.FACING, inward(side)).setValue(StairBlock.SHAPE, shapes[i]);
			}
		}
		this.inside = new PyramidInside(this, palette);
		this.field = new PyramidTop(this, palette);
		this.camp = new PyramidCamp(this, palette);
	}

	public PyramidInside inside() {
		return inside;
	}

	public PyramidTop field() {
		return field;
	}

	public PyramidCamp camp() {
		return camp;
	}

	/** The way in from a side: 0 is the east side, 1 the south, 2 the west and 3 the north. */
	static Direction inward(int side) {
		return switch (side) {
			case 0 -> Direction.WEST;
			case 1 -> Direction.NORTH;
			case 2 -> Direction.EAST;
			default -> Direction.SOUTH;
		};
	}

	public SetPiece piece() {
		return piece(List.of());
	}

	/** The piece, with whatever hangs from the arms that stand round it. */
	public SetPiece piece(List<Bobs.Hook> hooks) {
		int size = 2 * (HALF + ROUND) + 1;
		return SetPiece.at("The Pyramid", x, z, base).apron(40)
			.add(new Rect(x, z, size, size).reaches(60, TOP + 48).section((c, at) -> lay(c)))
			.zone("subject", 0, PyramidInside.LEVEL_H + 3, PyramidInside.LEVEL_B - 1)
			.zone("thin", 0, TOP + 1, 0)
			.zone("post", CAMP + 6, CORNER + 1, CAMP + 6)
			.zone("door", 0, 1, PyramidInside.DOOR + 3)
			.mover(Bobs.level(at(0, PyramidInside.LEVEL_H + 3, PyramidInside.LEVEL_B)))
			.mover(Bobs.at(Stream.concat(Stream.of(camp.hook()), hooks.stream()).toList()))
			.mover(Bobs.ramps(this))
			.mover(inside.lintels())
			.build();
	}

	// sums

	double roll(long a, long b, int salt) {
		return Noise.unit(Noise.hash(seed, a, b, salt));
	}

	/** Which side of the pyramid a place is on. */
	static int side(double px, double pz) {
		return Math.abs(px) >= Math.abs(pz) ? px > 0 ? 0 : 2 : pz > 0 ? 1 : 3;
	}

	/** How far along its side a place is, from left to right for somebody who looks at that side from the desert. */
	static double along(int side, double px, double pz) {
		return switch (side) {
			case 0 -> -pz;
			case 1 -> px;
			case 2 -> pz;
			default -> -px;
		};
	}

	/** How many blocks in from the foot of its side a place is, 0 the outermost and less than that out on the sand. */
	static int in(double px, double pz) {
		return (int) Math.floor(HALF - Math.max(Math.abs(px), Math.abs(pz)));
	}

	/** How many courses have their casing at a place along a side. */
	int cased(int side, double along) {
		double bend = Noise.at(seed + 51, along + side * 4000, 0, 130) * 3.4 + Noise.at(seed + 52, along + side * 4000, 9, 34) * 1.7;
		return CASED + (int) Math.round(bend);
	}

	/** How high the bare courses are at a place so far in. */
	static int bare(int in) {
		return in < 0 ? 0 : Math.min(COURSES, in / RUN) * RISE;
	}

	/** How high the casing is over the desert at a place so far in, one or two blocks up for each block in. */
	static int smooth(int in) {
		return in / RUN * RISE + (in % RUN == 3 ? RISE : in % RUN + 1);
	}

	/** The way up a column is on, or null. Ramp 0 starts at the north east corner and goes down the east side, and each of the others is that one turned. */
	public Way way(double px, double pz) {
		if (Math.max(Math.abs(px), Math.abs(pz)) > HALF + WIDE + 1 || Math.max(Math.abs(px), Math.abs(pz)) < FIELD - 8) {
			return null;
		}
		for (int ramp = 0; ramp < 4; ramp++) {
			Way way = first(ramp, px, pz);
			if (way != null) {
				return way;
			}
			// A quarter back, so that the next ramp falls where the first one is.
			double old = px;
			px = pz;
			pz = -old;
		}
		return null;
	}

	/** The first ramp: along the east side from north to south, round the south east corner and along the south side to the west. */
	private static Way first(int ramp, double px, double pz) {
		if (px >= Math.abs(pz) - 0.01 && pz < BEND) {
			double along = pz + HALF;
			if (along < 0) {
				return null;
			}
			int half = (int) Math.min(2 * CORNER, Math.floor(along * 2 / SLOPE));
			double inner = HALF - half * 0.5 * RUN / RISE, in = inner + WIDE - px;
			return in >= 0 && in < WIDE + 6 ? new Way(ramp, along, in, half) : null;
		}
		if (px >= BEND - 0.01 && pz >= BEND && px < BEND + WIDE && pz < BEND + WIDE) {
			return new Way(ramp, TURN, Math.min(BEND + WIDE - px, BEND + WIDE - pz), 2 * CORNER);
		}
		if (pz > Math.abs(px) - 0.01 && px < BEND) {
			double along = TURN + BEND - px;
			if (along > HEAD + LANDING) {
				return null;
			}
			int half = (int) Math.min(2 * TOP, 2 * CORNER + Math.floor((along - TURN) * 2 / SLOPE));
			double inner = HALF - half * 0.5 * RUN / RISE, in = inner + WIDE - pz;
			return in >= 0 && in < WIDE + 6 ? new Way(ramp, along, in, half) : null;
		}
		return null;
	}

	/** The height people walk at over a column, in half blocks: the ramp where there is one, or else the stone. */
	public int walk(int cx, int cz) {
		double px = cx - x + 0.5, pz = cz - z + 0.5;
		int in = in(px, pz), stone = 2 * stone(px, pz, in);
		Way way = way(px, pz);
		return way != null && way.half > stone ? way.half : stone;
	}

	private int stone(double px, double pz, int in) {
		int side = side(px, pz);
		return in < 0 ? 0 : in / RUN < cased(side, along(side, px, pz)) ? smooth(in) : bare(in);
	}

	/** How high the casing is over the desert in the middle of the south side, {@code b} blocks south of the middle of the pyramid. */
	int casingTop(int b) {
		return smooth(Math.max(0, in(0.5, b + 0.5)));
	}

	/** The end of the arm on every post of the ramps within a range of a column. */
	void arms(int cx, int cz, int range, Consumer<BlockPos> into) {
		double px = cx - x, pz = cz - z;
		if (Math.max(Math.abs(px), Math.abs(pz)) > HALF + WIDE + range || Math.max(Math.abs(px), Math.abs(pz)) < FIELD - range) {
			return;
		}
		for (int ramp = 0; ramp < 4; ramp++) {
			for (int at = ARMS_FROM; at < HEAD; at += ARMS_APART) {
				int[] arm = spot(ramp, at, ARM - 1);
				if (Math.abs(arm[0] - px) <= range && Math.abs(arm[1] - pz) <= range) {
					Way way = way(arm[0] + 0.5, arm[1] + 0.5);
					if (way != null && way.half < 2 * TOP && way.along != TURN) {
						into.accept(at(arm[0], (way.half + 1) / 2 + 2, arm[1]));
					}
				}
			}
		}
	}

	/** The column of a ramp that is so many blocks along it and so many in from its outer edge. */
	public static int[] spot(int ramp, double along, int in) {
		return spot(ramp, along, in, half(along));
	}

	/**
	 * The column of a loaded sledge that is so many blocks ahead of its middle and so many in from its outer side. A ramp leans in as it climbs
	 * and a sledge on it does not, so all of a sledge goes by where its middle is.
	 */
	public static int[] onSledge(int ramp, int k, int ahead, int across) {
		return spot(ramp, along(k) + ahead + 0.5, (int) (WAITING - 2.5) + across, half(along(k)));
	}

	/** How high a ramp is at a place along it, in half blocks. */
	private static int half(double along) {
		double at = Math.floor(along) + 0.5;
		return (int) (along < TURN ? Math.min(2 * CORNER, Math.floor(at * 2 / SLOPE)) : Math.min(2 * TOP, 2 * CORNER + Math.floor((at - TURN) * 2 / SLOPE)));
	}

	private static int[] spot(int ramp, double along, int in, int half) {
		boolean first = along < TURN;
		double at = Math.floor(along) + 0.5, across = HALF - half * 0.5 * RUN / RISE + WIDE - in - 0.5;
		int a = (int) Math.floor(first ? across : TURN + BEND - at), b = (int) Math.floor(first ? at - HALF : across);
		for (int i = 0; i < ramp; i++) {
			int old = a;
			a = -b - 1;
			b = old;
		}
		return new int[] {a, b};
	}

	// laying it

	void lay(Column c) {
		lay(c, true);
	}

	/** A column of it as it was made, on top of whatever is in the column. */
	public void whole(Column c) {
		lay(c, true);
	}

	/** A column of it as it is when no sledge stands there. */
	public void bare(Column c) {
		lay(c, false);
	}

	private void lay(Column c, boolean sledges) {
		int a = c.x - x, b = c.z - z;
		double px = a + 0.5, pz = b + 0.5;
		int in = in(px, pz), side = side(px, pz);
		double along = along(side, px, pz);
		int stone = 0;
		if (in >= 0) {
			boolean cased = in / RUN < cased(side, along);
			stone = cased ? casing(c, px, pz, in, side, along) : course(c, in, side, along, in / RUN == cased(side, along));
		} else {
			apron(c, in, side, along);
		}
		Way way = way(px, pz);
		if (way != null && way.half > 2 * stone) {
			ramp(c, way, stone, sledges);
		} else if (Math.max(Math.abs(px), Math.abs(pz)) < FIELD) {
			field.lay(c, a, b);
		}
		inside.lay(c, a, b);
	}

	/** Where the stones of a course meet: whether a place along it is in the gap between two of them, and which stone it is in. */
	private double stoneAt(int side, int course, double along) {
		return (along + 600 + 7 * roll(side, course, 5)) / 7;
	}

	private static boolean gap(double stone) {
		return stone - Math.floor(stone) < 1 / 7.0;
	}

	/** The white casing: a slope of stairs, one block to a step and two at the fourth, where a course ends. */
	private int casing(Column c, double px, double pz, int in, int side, double along) {
		int course = in / RUN, high = smooth(in);
		double stone = stoneAt(side, course, along);
		c.fill(base + 1, base + high, p.casing);
		if (course > 6 && roll((long) Math.floor(stone) * 5 + side, course, 6) < 0.012 * (course - 5)) {
			// This one was never brought, or it was brought and did not stay.
			int left = course * RISE + (in % RUN == 3 ? 2 : 0);
			c.fill(base + left + 1, base + high, air);
			c.set(base + Math.max(1, left), in % RUN == 1 && roll(c.x, c.z, 7) < 0.3 ? p.sand : p.core);
			return left;
		}
		int corner = Math.abs(Math.abs(px) - Math.abs(pz)) < 0.6 ? along > 0 ? 2 : 1 : 0;
		c.set(base + high, stairs[side][corner]);
		return high;
	}

	/**
	 * A bare course: stones seven blocks long, with a gap between two of them where the mortar has gone, and what the wind left on the
	 * ledge. The first one over the casing has no gaps, since the casing would make a hole of each.
	 */
	private int course(Column c, int in, int side, double along, boolean first) {
		int course = in / RUN, high = bare(in), row = in % RUN;
		if (in >= COURSES * RUN + RUN) {
			c.fill(base + 1, base + high, p.core);
			return high;
		}
		double stone = stoneAt(side, course, along);
		long which = (long) Math.floor(stone) * 5 + side;
		if (row == 0 && course > 0 && !first && gap(stone) && (flight(along) > 13 && flight(along) < FLIGHTS_APART - 3)) {
			high -= RISE;
		}
		c.fill(base + 1, base + high, p.core);
		if (row == 0 && high == bare(in)) {
			// Now and then a white one, now and then one with the masons' mark on its face.
			double kind = roll(which, course, 8);
			double at = (stone - Math.floor(stone)) * 7;
			if (kind < 0.05) {
				c.fill(base + high - 4, base + high, p.casing);
			} else if (kind < 0.09 && at >= 3 && at < 4) {
				c.set(base + high - 2, p.marked);
			}
		} else if (row == 3 && high > 0 && climb(c, course, high, along)) {
			return high;
		} else if (row == 3 && high > 0) {
			double drift = Noise.at(seed + 53, along + side * 3000, course * 40, 17);
			if (drift > 0.35) {
				c.set(base + high, p.sand);
				if (drift > 0.62) {
					c.set(base + high + 1, p.sand);
				}
			} else if (roll(c.x, c.z, 9) < 0.012) {
				c.set(base + high + 1, roughStep);
			}
		}
		return high;
	}

	/** How far along the nearest flight of loose bricks a place is. The flight itself is the first eleven blocks. */
	private static int flight(double along) {
		return Math.floorMod((int) Math.floor(Math.abs(along)) - FLIGHTS, FLIGHTS_APART);
	}

	/** Every hundred blocks the masons put loose bricks against each course, half a block higher each, so that they could go up without the ramp. */
	private boolean climb(Column c, int course, int high, double along) {
		int off = flight(along), step = off > 10 ? -1 : course % 2 == 0 ? off : 10 - off;
		if (step < 0 || course >= COURSES) {
			return false;
		}
		int half = Math.min(9, step + 1);
		c.fill(base + high + 1, base + high + half / 2, p.brick);
		if (half % 2 == 1) {
			c.set(base + high + half / 2 + 1, slab);
		}
		return true;
	}

	/** Round its foot there is a pavement of white stone, with the desert coming in over it. */
	private void apron(Column c, int in, int side, double along) {
		int out = -1 - in;
		if (out >= 14) {
			return;
		}
		double drift = Noise.at(seed + 54, c.x, c.z, 21) + out * 0.05;
		if (drift > 0.55) {
			return;
		}
		boolean seam = Math.floorMod((int) Math.floor(along), 5) == 0 || out % 5 == 4;
		c.set(base, out == 13 ? p.core : seam ? p.chalk : p.casing);
		c.set(base - 1, p.core);
		if (out == 13 && Math.floorMod((int) Math.floor(along), 24) == 12) {
			c.set(base + 1, p.casing);
			c.set(base + 2, candle);
			c.set(base + 3, glow);
		}
	}

	/** Which way a ramp goes at a place on it: true where it goes north or south. */
	static boolean northSouth(Way way) {
		return way.ramp % 2 == 0 == way.along < TURN;
	}

	private void ramp(Column c, Way way, int stone, boolean sledges) {
		int in = (int) way.in, down = in < 2 ? 2 * LEDGE : in < 4 ? LEDGE : 0, half = way.half - 2 * down, full = half / 2, at = (int) Math.floor(way.along);
		boolean odd = half % 2 == 1, alongZ = northSouth(way), corner = way.along == TURN && way.half == 2 * CORNER;
		int along = corner ? Math.floorMod(c.x + c.z, 1000) : at;
		if (half <= 2 * stone) {
			return;
		}
		boolean pier = Math.floorMod(along, 12) < 3;
		if (!pier && (in == 0 || in == 2) && full > stone + 3) {
			// Between two piers the wall stands back by a block, and the ledge over it is carried on timber. The upper one stands on the lower.
			c.fill(base + stone + 1, base + full - (in == 2 ? LEDGE : full), p.brick);
			c.fill(base + full - 1, base + full, p.brick);
			c.set(base + full - 2, alongZ ? logZ : logX);
		} else {
			c.fill(base + stone + 1, base + full, p.brick);
			boolean face = in == 1 || in == 3 || in == 4 || pier;
			if (face && Math.floorMod(along, 12) % 4 == 1) {
				// The ends of the beams that tie the bricks to the stone.
				for (int h = full - 5; h > stone + 1; h -= 6) {
					c.set(base + h, alongZ ? logX : logZ);
				}
			}
		}
		if (odd) {
			c.set(base + full + 1, slab);
		}
		if (down > 0) {
			return;
		}
		if (in == 4) {
			// A kerb, so that nothing rolls off, with a post now and then to tie a rope to.
			c.set(base + full + 1, p.brick);
			boolean bollard = Math.floorMod(along, 33) == 16;
			if (bollard) {
				c.fill(base + full + 2, base + full + 3, post);
			} else if (Math.floorMod(along, 33) == 0) {
				c.set(base + full + 2, lantern);
			} else if (odd) {
				c.set(base + full + 2, slab);
			}
			return;
		}
		if (corner) {
			if (way.ramp == 0) {
				camp.lay(c, c.x - x - PyramidCamp.FIRST, c.z - z - PyramidCamp.FIRST);
			}
			return;
		}
		boolean lane = in >= 6 && in < 14 || in >= 18 && in < 27;
		if (lane) {
			boolean sleeper = at % 3 == 0;
			if (odd) {
				c.set(base + full + 1, sleeper ? plank : slab);
			} else {
				c.set(base + full, sleeper ? alongZ ? logX : logZ : wet);
			}
		} else if (in == ARM && at < HEAD && Math.floorMod(at, ARMS_APART) == ARMS_FROM) {
			c.fill(base + full + 1, base + full + 3 + (odd ? 1 : 0), post);
		} else if (in == ARM - 1 && at < HEAD && Math.floorMod(at, ARMS_APART) == ARMS_FROM) {
			// An arm with a line on it, to see which way it leans before letting go of a rope.
			c.set(base + full + 3 + (odd ? 1 : 0), alongZ ? logX : logZ);
		}
		if (in >= 27 && at < HEAD - 8) {
			stores(c, way, full + (odd ? 1 : 0), at);
		}
		if (sledges) {
			sledge(c, way, full, odd);
		}
	}

	/** Along the inner edge of a ramp stands what people wanted on the way up: water, straw, baskets. */
	private void stores(Column c, Way way, int floor, int at) {
		int spot = Math.floorDiv(at, 22), into = Math.floorMod(at, 22);
		if (way.in >= WIDE - 1 || into > 4 || roll(spot, way.ramp, 10) > 0.6) {
			return;
		}
		double kind = roll(spot, way.ramp, 11);
		if (kind < 0.4) {
			if (into != 2) {
				c.set(base + floor + 1, pot);
			}
		} else if (kind < 0.7) {
			c.set(base + floor + 1, into % 2 == 0 ? basket : air);
		} else if (into < 3) {
			c.set(base + floor + 1, hay);
			if (into == 1) {
				c.set(base + floor + 2, hay);
			}
		}
	}

	/** How high the ground is under a sledge that stands at a place on a ramp, in blocks. */
	public static int stand(double along) {
		double upper = along + 4;
		return (int) Math.ceil(upper >= HEAD ? TOP : Math.floor(upper * 2 / SLOPE) / 2);
	}

	/** Whether something has to be drawn here for a loaded sledge: runners, a stone on them and the ropes laid out ahead. */
	private void sledge(Column c, Way way, int full, boolean odd) {
		int k = (int) Math.round((FIRST_SLEDGE - way.along) / SLEDGES_APART);
		double u = way.along - along(k);
		if (k < 0 || k >= SLEDGES || u < -4 || u >= 20) {
			return;
		}
		int iu = (int) Math.floor(u + 4), iv = across(way, k);
		if (iv < 0 || iv > 4 || corner(along(k))) {
			return;
		}
		boolean alongZ = northSouth(way);
		if (iu >= 8) {
			if (iv == 1 || iv == 3) {
				c.set(base + full + (odd ? 2 : 1), alongZ ? p.ropeZ : p.ropeX);
			}
			return;
		}
		int floor = stand(along(k));
		if (full + (odd ? 1 : 0) < floor) {
			c.fill(base + full + 1, base + floor, alongZ ? logX : logZ);
		}
		load(c, floor, iu, iv, alongZ, white(way.ramp, k) ? p.casing : p.core, p.marked);
	}

	/** How far in from the outer side of a sledge a place on its ramp is. */
	private static int across(Way way, int k) {
		return (int) Math.floor(way.in + (way.half - half(along(k))) * 0.5 * RUN / RISE - WAITING + 2.5);
	}

	/** Whether the stone on a sledge is one for the casing. */
	public boolean white(int ramp, int k) {
		return roll(ramp, k, 12) < 0.7;
	}

	/** How far along its ramp a sledge stands, counted from the head down. */
	public static int along(int k) {
		return FIRST_SLEDGE - k * SLEDGES_APART;
	}

	/** The ramp and the number of the sledge a block belongs to, or null when it is part of none. */
	public int @Nullable [] sledgeAt(BlockPos at) {
		Way way = way(at.getX() - x + 0.5, at.getZ() - z + 0.5);
		if (way == null) {
			return null;
		}
		int k = (int) Math.round((FIRST_SLEDGE - way.along) / SLEDGES_APART), across = across(way, k);
		double u = way.along - along(k);
		int up = at.getY() - base - stand(along(k));
		return k < 0 || k >= SLEDGES || u < -4 || u >= 4 || across < 0 || across > 4 || up < 1 || up > 4 ? null : new int[] {way.ramp, k};
	}

	/** Whether a place on the way is too near the turn of its ramp for a sledge to stand there. */
	public static boolean corner(double along) {
		return Math.abs(along - TURN) < 12;
	}

	/** One column of a loaded sledge: eight long, five wide, a stone of five by five by three on two runners. */
	void load(Column c, int floor, int iu, int iv, boolean alongZ, BlockState stone, BlockState mark) {
		BlockState runner = alongZ ? logZ : logX, cross = alongZ ? logX : logZ;
		if (iv == 0 || iv == 4) {
			c.set(base + floor + 1, runner);
			if (iu == 7) {
				c.set(base + floor + 2, plank);
			}
		} else if (iu == 1 || iu == 6) {
			c.set(base + floor + 1, cross);
		}
		if (iu >= 1 && iu <= 5) {
			c.fill(base + floor + 2, base + floor + 4, stone);
			if (iu == 5 && iv == 2) {
				c.set(base + floor + 3, mark);
			}
		}
	}

	/** A place counted from the middle and the desert as a block of the world. */
	public BlockPos at(int px, int h, int pz) {
		return new BlockPos(x + px, base + h, z + pz);
	}
}
