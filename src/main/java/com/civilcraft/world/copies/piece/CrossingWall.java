package com.civilcraft.world.copies.piece;

import static com.civilcraft.world.copies.land.Noise.at;
import static com.civilcraft.world.copies.land.Noise.step;

import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Random;
import java.util.concurrent.atomic.AtomicReferenceArray;
import org.jspecify.annotations.Nullable;

/**
 * The great wall of E12 without its road, its snow or anything on it: for each column of it from west to east how far out to the south the
 * rock stands at every height. A wall this steep is drawn this way round, since a height for each spot of ground could give it no ledges, no
 * roofs and no chimneys. The road is in it already, as five wide places and six ramps where the rock stands back by the width of the road.
 *
 * <p>It is the same wall in every world, so that somebody who is too far off for its blocks can be shown a picture of it.
 */
public final class CrossingWall {
	static final long ROCK = 0x3712C0L;
	/** Where the wall begins and ends from west to east. Past that the mountains are like all the others. */
	public static final int WEST = -790, EAST = 830;
	static final int LOW = -64, HIGH = 320;
	/** What a face is made of. */
	static final byte STONE = 0, SLATE = 1, WARM = 2, ICE = 3, BLUE = 4, WHITE = 5, RIME = 6;

	/** One column of the wall from west to east. */
	static final class Slice {
		/** How far south the rock stands at each height. */
		final float[] front = new float[HIGH - LOW];
		final byte[] look = new byte[HIGH - LOW];
		/** The top of the ridge, how far back it lies and where the wall stands on the valley. */
		double ridge, back, foot;
		/** How deep in a gully this is at each height, from 0 to 1. */
		final double[] gully = new double[HIGH - LOW];
		/** The same for the six great ones alone. Old ice only lies in those. */
		final double[] main = new double[HIGH - LOW];
		/** Which storey of the wall each height belongs to: the number of the ramp over it, or six for what is over the last. */
		final byte[] storey = new byte[HIGH - LOW];

		float at(int y) {
			return y < LOW ? front[0] : y >= HIGH ? -1e6f : front[y - LOW];
		}
	}

	/** A place where the rock stands back: how high the ground is at its outer and its inner edge and where those lie. {@code width} is nought for one that is only remembered. */
	private record Shelf(double yOut, double out, double yIn, double in, boolean road, int level) {
	}

	private static final AtomicReferenceArray<Slice> SLICES = new AtomicReferenceArray<>(EAST - WEST + 1);
	/** The turning places and the last turn: the outer and inner edge of each for every column of the wall. */
	private static final double[][] BEND_OUT = new double[6][], BEND_IN = new double[6][];
	private static final int[] BEND_FROM = new int[6];

	static {
		for (int b = 0; b < 6; b++) {
			double from = b < 5 ? CrossingRoad.rampTo(b) : CrossingRoad.rampTo(5), to = b < 5 ? CrossingRoad.rampFrom(b + 1) : CrossingRoad.OVER;
			double low = 1e9, high = -1e9;
			for (double s = from; s <= to; s += 0.5) {
				double x = CrossingRoad.at(s).x;
				low = Math.min(low, x);
				high = Math.max(high, x);
			}
			int first = (int) Math.floor(low - CrossingRoad.HALF), last = (int) Math.ceil(high + CrossingRoad.HALF);
			BEND_FROM[b] = first;
			BEND_OUT[b] = new double[last - first + 1];
			BEND_IN[b] = new double[last - first + 1];
			for (int i = first; i <= last; i++) {
				double out = -1e9, in = 1e9;
				for (double s = from; s <= to; s += 0.5) {
					var p = CrossingRoad.at(s);
					double dx = p.x - i - 0.5, r = CrossingRoad.HALF * CrossingRoad.HALF - dx * dx;
					if (r > 0) {
						out = Math.max(out, p.z + Math.sqrt(r));
						in = Math.min(in, p.z - Math.sqrt(r));
					}
				}
				BEND_OUT[b][i - first] = out;
				BEND_IN[b][i - first] = in;
			}
		}
	}

	private CrossingWall() {
	}

	static Slice slice(int px) {
		int i = Math.clamp(px - WEST, 0, EAST - WEST);
		Slice made = SLICES.get(i);
		if (made == null) {
			made = make(i + WEST);
			SLICES.set(i, made);
		}
		return made;
	}

	/** The outer and inner edge of a turning place at a column, or null when it does not reach so far. */
	static double[] plateau(int bend, int px) {
		int i = px - BEND_FROM[bend];
		return i < 0 || i >= BEND_OUT[bend].length || BEND_OUT[bend][i] < -1e8 ? null : new double[] {BEND_OUT[bend][i], BEND_IN[bend][i]};
	}

	/** Which turning place a column is in, or -1. */
	public static int plateauAt(int px, int pz) {
		for (int b = 0; b < 5; b++) {
			double[] edge = plateau(b, px);
			if (edge != null && pz + 0.5 <= edge[0] && pz + 0.5 >= edge[1]) {
				return b;
			}
		}
		return -1;
	}

	/** The outer edge of a ramp and of the turning place it leads to: how high somebody's feet are there and how far south it is. Null where that storey has none. */
	static double @Nullable [] rim(int level, int px) {
		double[] edge = level < 5 ? plateau(level, px) : null;
		double x = px + 0.5, a = CrossingRoad.at(CrossingRoad.rampFrom(level)).x, b = CrossingRoad.at(CrossingRoad.rampTo(level)).x;
		if (x < Math.min(a, b) || x > Math.max(a, b)) {
			return edge == null ? null : new double[] {CrossingRoad.BENDS[level], edge[0]};
		}
		double along = CrossingRoad.across(level, x), out = CrossingRoad.at(along).z + CrossingRoad.HALF / Math.abs(Math.cos(CrossingRoad.heading(along)));
		// Where a turning place begins it is round and lies inside the ramp for some blocks.
		return edge != null && edge[0] > out ? new double[] {CrossingRoad.BENDS[level], edge[0]} : new double[] {CrossingRoad.high(along), out};
	}

	/** The inner edge of a ramp, where the rock begins, or nought where that ramp does not go. */
	static double inner(int ramp, double x) {
		double along = CrossingRoad.across(ramp, x);
		return CrossingRoad.at(along).z - CrossingRoad.HALF / Math.abs(Math.cos(CrossingRoad.heading(along)));
	}

	// the hanging ice

	/**
	 * A nose of old ice that hangs over the inner side of the road where the castles go by: which ramp it is over, its middle from west to east,
	 * and the height of the floor of the hollow in it.
	 */
	public record Nose(int ramp, int x, int floor) {
		static final int HALF = 13;
		/** How far a castle that goes by is from it. Somebody can take that in one stride if he means it. */
		static final double STEP = 1.4;

		/** How far south it comes: the castles have shaved it off, so it bends with the road. */
		double lip(double px) {
			return CrossingLane.inner(ramp, (int) Math.floor(px), 1) - STEP;
		}

		/** How far south it reaches at a place, or far away when it is not there. */
		double front(double px, double y) {
			double off = Math.abs(px - x - 0.5) / HALF;
			if (off >= 1) {
				return -1e6;
			}
			double wide = Math.sqrt(1 - off * off), teeth = 0.5 + 0.5 * CrossingWall.run(700 + ramp * 9, px + x * 3, 2.7), low = floor - 2 - 3 * wide - 9 * wide * teeth * teeth, high = floor + 8 + 6 * wide;
			if (y < low || y > high + 22) {
				return -1e6;
			}
			double out = lip(px) - (1 - wide) * 5 + 0.7 * CrossingWall.run(701, px * 1.3 + y * 0.7, 7);
			// Its back goes up to the snow it came from. Its lower end is all teeth.
			return y > high ? out - (y - high) * 1.5 : y < floor - 2 ? out - (floor - 2 - y) * 0.22 : out;
		}
	}

	private static final List<Nose> NOSES = new ArrayList<>();

	static {
		// Two between each pair of gullies on the three highest ramps, wherever the rock over the road is high enough.
		for (int ramp = 2; ramp <= 4; ramp++) {
			for (int n = -3; n <= 2; n++) {
				for (int side = 0; side < 2; side++) {
					int x = (int) Math.round(CrossingRoad.gully(n, ramp) + (side == 0 ? 56 : 152));
					double a = CrossingRoad.at(CrossingRoad.rampFrom(ramp)).x, b = CrossingRoad.at(CrossingRoad.rampTo(ramp)).x;
					if (x < Math.min(a, b) + 26 || x > Math.max(a, b) - 26) {
						continue;
					}
					double[] over = rim(ramp + 1, x);
					double road = CrossingRoad.high(CrossingRoad.across(ramp, x)), roof = over != null ? over[0] : ridge(x);
					if (roof - road > 78) {
						NOSES.add(new Nose(ramp, x, (int) Math.floor(road + ElephantCastle.WALK)));
					}
				}
			}
		}
	}

	public static List<Nose> noses() {
		return NOSES;
	}

	// the ridge and the foot

	private static double curve(double x, double... xy) {
		if (x <= xy[0]) {
			return xy[1];
		}
		for (int i = 2; i < xy.length; i += 2) {
			if (x <= xy[i]) {
				double t = (x - xy[i - 2]) / (xy[i] - xy[i - 2]);
				t = t * t * (3 - 2 * t);
				return xy[i - 1] + (xy[i + 1] - xy[i - 1]) * t;
			}
		}
		return xy[xy.length - 1];
	}

	/** How high the ridge is. It comes down to both sides over a shoulder behind every turning place, and every spur of the face ends in a summit of its own. */
	static double ridge(double x) {
		double y = curve(x, -790, 12, -700, 56, -640, 104, -585, 166, -522, 226, -456, 206, -372, 290, -300, 258, -246, 307, -205, 304, -130, 307, -84, 309, -20, 287, 55, 304, 110, 276, 176, 309, 240, 266, 318, 299, 352, 288, 420, 238, 480, 214, 560, 166, 630, 84, 700, 40, 830, 6);
		double free = step(30, 66, Math.abs(x + 170)), peak = tooth(spurs(x, y)), small = tooth(ribs(x, y));
		double wild = 2.6 * at(ROCK + 42, x, 9, 27) + 1.6 * at(ROCK + 43, x, 5, 9);
		return Math.min(317.4, y + wild * (0.4 + 0.6 * free) + free * (9 * Math.pow(peak, 1.25) + 5.5 * small * (0.35 + 0.65 * peak)));
	}

	/** Where a place is between two spurs of the face. A whole number is the bottom of the hollow between them and a half is the edge of one. */
	private static double spurs(double x, double y) {
		return (x + 17 * at(ROCK + 73, x, y * 0.42, 96)) / 67 + 0.31;
	}

	/** The same for the small ribs. */
	private static double ribs(double x, double y) {
		return (x + 10 * at(ROCK + 74, x, y * 0.6, 44)) / 24.5;
	}

	/** Up to an edge and down again. */
	private static double tooth(double v) {
		return 1 - 2 * Math.abs(v - Math.floor(v) - 0.5);
	}

	/** Whether somebody who goes east climbs out of a hollow here: those sides look west. */
	private static boolean west(double v) {
		return v - Math.floor(v) < 0.5;
	}

	/** How much bare rock there is about a place, from 0 for a field of snow to 1 for a buttress. */
	static double bare(double x, double y) {
		return step(-0.20, 0.16, at(ROCK + 70, x - 0.3 * y, y * 0.55, 122) + 0.55 * at(ROCK + 71, x - 0.2 * y, y * 0.7, 47));
	}

	/** How far back the ridge lies. */
	static double back(double x) {
		double z = curve(x, -790, -120, -700, -128, -630, -160, -560, -196, -500, -214, -425, -272, -340, -262, -250, -252, -90, -252, 60, -262, 200, -276, 352, -314, 430, -250, 485, -238, 560, -196, 620, -160, 700, -124, 830, -110);
		return z + 5 * at(ROCK + 45, x, 2, 66) + 2.4 * at(ROCK + 46, x, 7, 21);
	}

	/** Where the wall stands on the valley. */
	private static double foot(double x) {
		double z = curve(x, -790, 40, -700, 34, -620, 30, -560, 26, -470, 12, -360, 2, -200, -6, -60, -11, CrossingRoad.START - 4, -12, CrossingRoad.START + 12, 13, 160, 17, 380, 24, 532, 31, 640, 46, 720, 52, 830, 60);
		double loose = Math.min(1, Math.max(step(CrossingRoad.START + 20, CrossingRoad.START + 90, x), step(-60, -160, x)));
		return z + loose * (3.4 * at(ROCK + 47, x, 1, 48) + 1.6 * at(ROCK + 48, x, 4, 15));
	}

	// the face

	private static Slice make(int px) {
		Slice s = new Slice();
		double x = px + 0.5;
		s.ridge = ridge(x);
		s.back = back(x);
		s.foot = foot(x);
		List<Shelf> shelves = new ArrayList<>();
		for (int k = 0; k < 6; k++) {
			double a = CrossingRoad.at(CrossingRoad.rampFrom(k)).x, b = CrossingRoad.at(CrossingRoad.rampTo(k)).x;
			if (x >= Math.min(a, b) && x <= Math.max(a, b)) {
				double along = CrossingRoad.across(k, x), z = CrossingRoad.at(along).z, y = CrossingRoad.high(along), half = CrossingRoad.HALF / Math.abs(Math.cos(CrossingRoad.heading(along)));
				shelves.add(new Shelf(y, z + half, y, z - half, true, k));
			}
		}
		for (int b = 0; b < 5; b++) {
			double[] edge = plateau(b, px);
			double y = CrossingRoad.BENDS[b];
			if (edge != null) {
				shelves.removeIf(each -> Math.abs(each.yOut - y) < 9 && each.out <= edge[0] + 1 && each.in >= edge[1] - 1);
				shelves.add(new Shelf(y, edge[0], y, edge[1], true, b));
			}
		}
		double[] edge = plateau(5, px);
		if (edge != null) {
			CrossingRoad.Spot out = CrossingRoad.near(x, edge[0] - 0.5, 14), in = CrossingRoad.near(x, Math.max(edge[1] + 0.5, -330), 14);
			shelves.removeIf(each -> each.out <= edge[0] + 1 && each.out > edge[1]);
			shelves.add(new Shelf(out == null ? 288 : out.y(), edge[0], in == null ? 300 : in.y(), Math.max(edge[1], s.back), true, 5));
		}
		shelves.sort(Comparator.comparingDouble(Shelf::yOut));
		remember(shelves, s, x);
		double y0 = CrossingRoad.LAKE - 4, z0 = s.foot;
		boolean road = false;
		for (int y = LOW; y < CrossingRoad.LAKE - 4; y++) {
			s.front[y - LOW] = (float) s.foot;
		}
		for (Shelf shelf : shelves) {
			cliff(s, x, y0, z0, shelf.yOut, shelf.out, road, false);
			// Where the road turns away from somebody its inner edge is higher than its outer one.
			for (int y = (int) Math.floor(shelf.yOut + 0.01); y < Math.floor(shelf.yIn + 0.01); y++) {
				s.front[y - LOW] = (float) (shelf.out + (shelf.in - shelf.out) * (y + 0.5 - shelf.yOut) / (shelf.yIn - shelf.yOut));
			}
			y0 = shelf.yIn;
			z0 = shelf.in;
			road = shelf.road;
		}
		if (s.ridge > y0 + 1) {
			cliff(s, x, y0, z0, s.ridge, s.back, road, true);
		} else {
			s.ridge = y0;
		}
		for (int y = (int) Math.floor(s.ridge + 0.01); y < HIGH; y++) {
			s.front[y - LOW] = -1e6f;
		}
		for (int y = LOW; y < HIGH; y++) {
			byte storey = 6;
			for (int i = shelves.size() - 1; i >= 0; i--) {
				if (shelves.get(i).level >= 0 && shelves.get(i).yOut > y + 0.5) {
					storey = (byte) shelves.get(i).level;
				}
			}
			s.storey[y - LOW] = storey;
		}
		looks(s, x);
		for (Nose nose : NOSES) {
			if (Math.abs(nose.x - px) < Nose.HALF + 1) {
				for (int y = nose.floor - 16; y < Math.min(HIGH, nose.floor + 38); y++) {
					double z = nose.front(x, y + 0.5);
					if (z > s.front[y - LOW] && s.storey[y - LOW] > nose.ramp) {
						double vein = at(ROCK + 68, x * 1.4, y * 0.3, 5);
						s.front[y - LOW] = (float) z;
						s.look[y - LOW] = y > nose.floor + 15 ? WHITE : vein > 0.06 ? BLUE : ICE;
					}
				}
			}
		}
		// Where the road bends their heads and tails swing out over its edge. They have rubbed the rock away there long ago.
		double[] worn = CrossingLane.north(px, LOW, HIGH);
		for (int i = 0; i < worn.length; i++) {
			s.front[i] = (float) Math.min(s.front[i], worn[i] - 0.1);
		}
		return shrink(s, much(x));
	}

	/** How much of the wall there is at a place from west to east. It comes down to nothing at both ends. */
	static double much(double x) {
		return step(WEST, WEST + 150, x) * step(EAST, EAST - 150, x);
	}

	/** The same column, as much lower as {@code much} says. */
	private static Slice shrink(Slice s, double much) {
		if (much >= 1) {
			return s;
		}
		Slice low = new Slice();
		low.back = s.back;
		low.foot = s.foot;
		low.ridge = CrossingRoad.LAKE + (s.ridge - CrossingRoad.LAKE) * much;
		for (int y = LOW; y < HIGH; y++) {
			int from = y <= CrossingRoad.LAKE ? y : much <= 0 ? HIGH - 1 : (int) Math.min(HIGH - 1, CrossingRoad.LAKE + (y - CrossingRoad.LAKE) / much);
			low.front[y - LOW] = y >= low.ridge ? -1e6f : s.front[from - LOW];
			low.look[y - LOW] = s.look[from - LOW];
			low.storey[y - LOW] = 6;
			low.gully[y - LOW] = s.gully[from - LOW];
			low.main[y - LOW] = s.main[from - LOW];
		}
		return low;
	}

	/** Past the tip of a turning place its shoulder goes on for a while and runs out into the wall, so that nothing ends in a corner. */
	private static void remember(List<Shelf> shelves, Slice s, double x) {
		List<Shelf> more = new ArrayList<>();
		for (int b = 0; b < 6; b++) {
			boolean east = b % 2 == 0 && b < 5;
			double tip = b == 5 ? CrossingRoad.PASS - 2 * CrossingRoad.ROUND - 12 + CrossingRoad.ROUND : CrossingRoad.ENDS[b] + (east ? 1 : -1) * (CrossingRoad.ROUND + CrossingRoad.HALF), far = east ? x - tip : tip - x, reach = b == 5 ? 80 : 96;
			if (far <= 0 || far >= reach) {
				continue;
			}
			double y = (b == 5 ? 291 : CrossingRoad.BENDS[b]) - far * 0.42, z = b == 5 ? -238 : -CrossingRoad.BACK * b - CrossingRoad.ROUND, w = 1 - step(0, 1, far / reach);
			if (y > s.ridge - 8) {
				continue;
			}
			double y0 = CrossingRoad.LAKE, z0 = s.foot, y1 = s.ridge, z1 = s.back;
			for (Shelf each : shelves) {
				if (each.yIn <= y) {
					y0 = each.yIn;
					z0 = each.in;
				} else {
					y1 = each.yOut;
					z1 = each.out;
					break;
				}
			}
			if (y - y0 < 10 || y1 - y < 10) {
				continue;
			}
			double plain = z0 + (z1 - z0) * (y - y0) / (y1 - y0), at = Math.clamp(plain + (z - plain) * w, z1 + 1, z0 - 1);
			more.add(new Shelf(y, at, y, at - 0.5, false, -1));
		}
		shelves.addAll(more);
		shelves.sort(Comparator.comparingDouble(Shelf::yOut));
	}

	/** A gully or a branch of one: where it comes out below, how far it leans over for each block up, how far up it goes, how wide it is below and how deep. */
	private record Run(double x, double y, double lean, double high, double wide, double deep, boolean branch, int seed) {
		double at(double px, double py) {
			double t = (py - y) / high;
			if (t < 0 || t > 1) {
				return 0;
			}
			double off = px - x - lean * (py - y) - (branch ? 5 : 9) * CrossingWall.run(seed, py, branch ? 30 : 74);
			double w = wide * (branch ? 1 - 0.7 * t : 0.85 + 0.45 * CrossingWall.run(seed + 1, py, 50));
			if (Math.abs(off) > 2.6 * w) {
				return 0;
			}
			return deep * (branch ? step(1, 0.55, t) : Math.clamp(0.95 + 0.4 * CrossingWall.run(seed + 2, py, 62), 0, 1)) * Math.exp(-off * off / (w * w));
		}
	}

	private static final List<Run> RUNS = new ArrayList<>();

	static {
		// The snow of the mountain comes down in six of them, and no two are alike.
		double[] wide = {6.0, 11.5, 7.5, 5.5, 12.0, 8.5}, deep = {0.8, 1.0, 0.9, 0.72, 1.0, 0.85};
		for (int n = -3; n <= 2; n++) {
			int i = n + 3;
			Run main = new Run(CrossingRoad.gully(n, 0), CrossingRoad.FOOT, 7.0 / 62, 380, wide[i], deep[i], false, 900 + i * 40);
			RUNS.add(main);
			Random r = new Random(ROCK + n * 7);
			boolean left = r.nextBoolean();
			for (double y = CrossingRoad.FOOT + 14 + r.nextDouble() * 20; y < 250; y += 17 + r.nextDouble() * 34) {
				double lean = 0.42 + 0.75 * r.nextDouble();
				RUNS.add(new Run(main.x + main.lean * (y - main.y) + 9 * run(main.seed, y, 74), y, left ? -lean : lean, 34 + 62 * r.nextDouble(), wide[i] * (0.42 + 0.25 * r.nextDouble()), 0.62 + 0.3 * r.nextDouble(), true, 905 + i * 40 + RUNS.size()));
				left = r.nextInt(4) > 0 != left;
			}
		}
	}

	private static double run(int seed, double y, double size) {
		return at(ROCK + seed, y, 0, size);
	}

	/** How much of one of the six great gullies there is at a place on the wall. */
	private static double great(double x, double y) {
		double best = 0;
		for (Run run : RUNS) {
			if (!run.branch) {
				best = Math.max(best, run.at(x, y));
			}
		}
		return best;
	}

	/** The gullies: how much of one there is at a place on the wall. */
	static double gully(double x, double y) {
		double best = 0;
		for (Run run : RUNS) {
			best = Math.max(best, run.at(x, y));
		}
		return best;
	}

	/**
	 * The rock between two shelves: from {@code y0, z0}, the inner edge of the lower one, up to {@code y1, z1}, the outer edge of the upper one.
	 * Beds of rock a little aslant make ledges, and gullies, cracks and bulges do the rest. {@code open} is the last of it, up to the ridge.
	 */
	private static void cliff(Slice s, double x, double y0, double z0, double y1, double z1, boolean road, boolean open) {
		double high = Math.max(0.5, y1 - y0), deep = z0 - z1;
		boolean lowest = !road;
		// Snow lies against the foot of it.
		double lean = 0.75 + 0.5 * at(ROCK + 50, x, y0, 58), bent = open ? 0.86 + 0.3 * at(ROCK + 51, x, y0, 90) : 0.9 + 0.3 * at(ROCK + 52, x, y0, 64);
		double drift = Math.min(high * 0.3, lowest ? 5 + 3 * at(ROCK + 53, x, 1, 25) : 2.6 + 1.6 * at(ROCK + 53, x, y0, 25));
		double most = open ? 9 : Math.clamp(deep * 0.42, 1.5, 6.5), steep = Math.clamp((high - 14) / 40, 0, 1);
		int from = (int) Math.max(LOW, Math.floor(y0 + 0.01)), to = (int) Math.min(HIGH - 1, Math.floor(y1 + 0.01) - 1);
		for (int y = from; y <= to; y++) {
			double up = y + 0.5 - y0, u = Math.clamp(up / high, 0, 1), g = gully(x, y), rock = bare(x, y);
			double bank = drift + g * (road ? Math.min(high * 0.3, 11) : 4);
			double w0 = step(0, lowest ? 9 : 6, up), w1 = step(0, open ? 3 : 5, y1 - y - 0.5);
			// Which bed of rock this is and where it began.
			double bed = open ? 13 : 8.5, q = y - 0.26 * x + 8 * at(ROCK + 54, x, y * 0.4, 130), n = Math.floor(q / bed), under = Math.max(0, up - (q - n * bed));
			// A buttress stands up straight and leans back at its head, a field of snow does it the other way round.
			double power = open ? bent : bent * (1 + steep * (rock * 1.35 - 0.28));
			double base = Math.pow(u, power), below = Math.pow(under / high, power), kept = (open ? 0.3 : 0.9) * (0.2 + 0.8 * rock) * Math.clamp(0.5 + 1.5 * at(ROCK + 55, x + n * 37, n * 11, 34), 0, 1);
			double z = z0 - deep * (base + (below - base) * kept);
			double rough = at(ROCK + 56, x, y, open ? 44 : 25) * (open ? 4 : 0.8 + 1.7 * rock) + (at(ROCK + 57, x, y, 11) * 1.2 + at(ROCK + 58, x, y * 0.8, 5) * 0.6) * (0.3 + 0.7 * rock);
			double crack = step(0.78, 0.98, Noise.ridge(ROCK + 59, x + 3 * at(ROCK + 60, y, 2, 24), y * 0.16, 19)) * 2.2 * rock;
			double tall = tooth(spurs(x, y)), small = tooth(ribs(x, y));
			double rib = open ? ((tall - 0.4) * 11 + (small - 0.4) * 3.6) * (0.25 + 0.75 * step(0, 34, y1 - y)) : ((small - 0.45) * 3.4 + (tall - 0.45) * 2.4) * steep * (0.3 + 0.7 * rock);
			z += (rough - crack + rib) * w0 * w1 - g * most * w0 * w1;
			if (road) {
				// Nothing comes further out over the road than somebody on an elephant has room for.
				z = Math.min(z, z0 + Math.clamp((up - 7) * 0.3, 0, 2.6));
			}
			if (up < bank) {
				z = Math.max(z, z0 + (road ? 2.2 + g * 2.6 : 3.4) * (1 - up / bank) - g * most * w0 * 0.3 - lean * 0.2);
			}
			s.front[y - LOW] = (float) z;
			s.gully[y - LOW] = g;
			s.main[y - LOW] = great(x, y);
		}
	}

	/** What each face is made of. */
	private static void looks(Slice s, double x) {
		int top = (int) Math.min(HIGH - 1, s.ridge);
		for (int y = LOW; y < HIGH; y++) {
			int i = y - LOW;
			double g = s.gully[i], q = y - 0.26 * x + 8 * at(ROCK + 54, x, y * 0.4, 130);
			double band = at(ROCK + 63, q * 1.0, 0.13 * x, 17), big = at(ROCK + 64, x, y, 150), fine = at(ROCK + 65, x, y, 7);
			byte stone = band + 0.3 * fine > 0.34 ? SLATE : big + 0.35 * fine > 0.3 ? WARM : STONE;
			boolean open = s.storey[i] == 6;
			double rock = bare(x, y), cold = (y + 60) / 380.0, white = at(ROCK + 66, x, y * 1.3, 21) + 0.5 * at(ROCK + 67, x, y, 8);
			// Where the face lies back snow stays on it. The wind comes from the west and leaves it bare on the sides that look east.
			double lies = y > LOW + 4 && y < top - 3 ? (s.front[Math.max(0, i - 3)] - s.front[Math.min(top - LOW, i + 3)]) / 6 : 0;
			boolean lee = open ? west(spurs(x, y)) : west(ribs(x, y));
			double tall = tooth(spurs(x, y)), small = tooth(ribs(x, y)), fall = at(ROCK + 75, x + 0.3 * y, y * 0.36, 13);
			double shows = open ? 0.34 + 0.34 * rock + (lee ? -0.20 : 0.24) + 0.46 * (tall - 0.5) + 0.36 * (small - 0.5) : 0.17 + 0.62 * rock + (lee ? -0.08 : 0.10) + 0.56 * (small - 0.5) + 0.26 * (tall - 0.5);
			shows += 0.42 * fall + 0.20 * white - 0.05 * cold;
			byte look = shows > 0.55 ? stone : shows > 0.42 ? RIME : WHITE;
			if (look != WHITE && lies > 1.05 - 0.3 * cold) {
				look = WHITE;
			}
			if (g > 0.3) {
				double vein = at(ROCK + 68, x, y * 0.22, 5);
				double blue = s.main[i] - 0.5 * fall;
				look = blue > 0.74 && vein > -0.3 ? BLUE : blue > 0.5 && vein > -0.35 ? ICE : g > 0.6 && vein > 0.34 ? ICE : WHITE;
			}
			if (open && top - y < 3) {
				look = WHITE;
			}
			s.look[i] = look;
		}
	}
}
