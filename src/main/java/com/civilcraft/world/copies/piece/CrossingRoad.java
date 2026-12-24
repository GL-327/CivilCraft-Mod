package com.civilcraft.world.copies.piece;

import java.util.Arrays;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The way up in E12, as a line and nothing else: out of the frozen lake, along the foot of the wall, up six ramps with five wide places to
 * turn in between them and through the snow at the top, 6,000 blocks to the last inch and 360 up. Everything that has to do with the road
 * asks here: the land that is cut for it, the column that walks on it, the snow that comes down across it.
 *
 * <p>Places are counted from the middle of the wall, {@code px} east and {@code pz} south. The wall looks south, so every ramp lies further
 * north than the one below. {@code s} is blocks along the road from where it leaves the ice. What comes before that is on the lake.
 */
public final class CrossingRoad {
	/** The ice, and the height of somebody's feet on it. */
	public static final int LAKE = -60, FOOT = LAKE + 1;
	/** Half the width of the road. */
	public static final double HALF = 12;
	/** How much further in each ramp lies than the one below. */
	public static final int BACK = 38;
	/** How round the road goes in a turning place. The elephants are boards and need the room. */
	public static final double ROUND = 48;
	/** How long the road is from the ice to the saddle, and where the line begins and ends. */
	public static final int LONG = 6000, OUT = -440, OVER = 6096;
	/** Where each ramp ends, by the middle of the turning place there. The odd ones end in the west. */
	static final int[] ENDS = {620, -560, 485, -425, 350};
	/** How high somebody's feet are in each turning place. */
	public static final int[] BENDS = {-19, 53, 118, 175, 226};
	/** Where the road leaves the last ramp to go over, and the height of the saddle. */
	static final int PASS = -122, SADDLE = FOOT + 360;
	/** How far west of its end a ramp is level already. */
	static final int LEVEL = 88;
	/** How high somebody stands in the yard of the inn, where the road ends on the far side. */
	public static final int INN = 272;

	private static final int N = OVER - OUT + 1;
	private static final double[] X = new double[N], Z = new double[N], Y = new double[N], TURN = new double[N];
	/** Where each ramp and each turning place begins and ends along the road. The last ramp ends where the road turns north. */
	private static final double[] RAMP0 = new double[6], RAMP1 = new double[6], BEND0 = new double[5], BEND1 = new double[5];
	/** Where the road leaves the ice. */
	public static final double START;

	/** Which numbers of {@link #X} lie near each square of sixteen blocks. */
	private static final int CELL = 16, WEST = -900, NORTH = -420, WIDE = 112, DEEP = 48;
	private static final int[][] NEAR = new int[WIDE * DEEP][];

	/** Where a place falls on the road: how far along, how far to the right of the middle for somebody going up, and how high the feet are there. */
	public record Spot(double s, double v, double y, double heading) {
	}

	private CrossingRoad() {
	}

	// drawing it

	/** Walks along and writes down where it is, twice for every block. */
	private static final class Pen {
		static final double STEP = 0.5;
		double[] x = new double[16000], z = new double[16000];
		int n;
		double at, px, pz, way;

		void dot() {
			x[n] = px;
			z[n] = pz;
			n++;
		}

		void line(double far) {
			int steps = (int) Math.max(1, Math.round(far / STEP));
			for (int i = 0; i < steps; i++) {
				px += Math.cos(way) * far / steps;
				pz += Math.sin(way) * far / steps;
				at += far / steps;
				dot();
			}
		}

		/** Turns right for more than nought. */
		void arc(double radius, double turn) {
			double far = Math.abs(radius * turn);
			int steps = (int) Math.max(1, Math.round(far / STEP));
			for (int i = 0; i < steps; i++) {
				double half = turn / steps / 2, chord = 2 * radius * Math.sin(Math.abs(half));
				way += half;
				px += Math.cos(way) * chord;
				pz += Math.sin(way) * chord;
				way += half;
				at += far / steps;
				dot();
			}
		}

		/** Along a ramp to a place further on, following the wall in and out. */
		void ramp(int k, double to) {
			double dir = Math.signum(to - px);
			while (Math.abs(to - px) > 1e-6) {
				double slope = (aside(k, px + 0.01) - aside(k, px - 0.01)) / 0.02, step = Math.min(STEP / Math.hypot(1, slope), Math.abs(to - px)) * dir;
				double nx = px + step, nz = -BACK * k + aside(k, nx);
				at += Math.hypot(nx - px, nz - pz);
				px = nx;
				pz = nz;
				dot();
			}
		}
	}

	/** How far out of its line a ramp stands here: round the ribs of the wall and into the gullies between them. */
	static double aside(int k, double px) {
		double from = k == 0 ? -1e9 : ENDS[k - 1] + (k % 2 == 1 ? -LEVEL : LEVEL), to = k == 5 ? PASS : ENDS[k] + (k % 2 == 0 ? -LEVEL : LEVEL);
		double low = Math.min(from, to), high = Math.max(from, to), t = Math.min(px - low, high - px);
		if (t <= 0) {
			return 0;
		}
		double in = Math.clamp(t / 96, 0, 1);
		return in * in * (3 - 2 * in) * (8 * Math.sin((px - gully(0, k)) / 210 * Math.PI * 2 - Math.PI / 2) + (k == 5 ? 0 : 2.2 * Math.sin(px / 97 * Math.PI * 2 + 1.3)));
	}

	/** Where the gully with a number crosses the height of a ramp. They run down the wall 210 blocks apart and a little aslant. */
	public static double gully(int n, double k) {
		return 60 + 210 * n + 7 * k;
	}

	static {
		Pen pen = new Pen();
		double back = 2 * ROUND - BACK, bow = Math.acos(1 - back / (2 * ROUND));
		// The first ramp is as long as it has to be for the whole to be as long as it is. So it is drawn from a guess, measured and drawn again.
		double x0 = 0;
		double[] marks = new double[20];
		for (int pass = 0; pass < 6; pass++) {
			pen.n = 0;
			pen.at = 0;
			pen.way = 0;
			pen.px = x0;
			pen.pz = aside(0, x0);
			int m = 0;
			for (int k = 0; k < 5; k++) {
				boolean east = k % 2 == 0;
				double end = ENDS[k], dir = east ? 1 : -1;
				pen.ramp(k, end - dir * LEVEL);
				marks[m++] = pen.at;
				pen.way = east ? 0 : Math.PI;
				pen.line(LEVEL);
				pen.arc(ROUND, -dir * Math.PI);
				pen.arc(ROUND, -dir * bow);
				pen.arc(ROUND, dir * bow);
				marks[m++] = pen.at;
			}
			pen.ramp(5, PASS);
			marks[m] = pen.at;
			pen.way = Math.PI;
			pen.arc(ROUND, Math.PI / 2);
			pen.line(110);
			double crest = marks[m] + ROUND * Math.PI / 2 + 14;
			x0 -= LONG - crest;
		}
		double start = x0;
		START = start;
		for (int k = 0; k < 5; k++) {
			RAMP1[k] = BEND0[k] = marks[2 * k];
			BEND1[k] = RAMP0[k + 1] = marks[2 * k + 1];
		}
		RAMP1[5] = marks[10];
		// The way over the ice: a straight line that bends into the first ramp.
		Pen ice = new Pen();
		ice.px = start;
		ice.pz = aside(0, start);
		ice.way = Math.atan((aside(0, start + 0.01) - aside(0, start - 0.01)) / 0.02) + Math.PI;
		ice.arc(170, -0.36 - (ice.way - Math.PI));
		ice.line(-OUT + 40);
		int ahead = 0, behind = 0;
		double sum = 0;
		double[] along = new double[pen.n], before = new double[ice.n];
		for (int i = 0; i < pen.n; i++) {
			sum += i == 0 ? Math.hypot(pen.x[0] - start, pen.z[0] - aside(0, start)) : Math.hypot(pen.x[i] - pen.x[i - 1], pen.z[i] - pen.z[i - 1]);
			along[i] = sum;
		}
		sum = 0;
		for (int i = 0; i < ice.n; i++) {
			sum += i == 0 ? Math.hypot(ice.x[0] - start, ice.z[0] - aside(0, start)) : Math.hypot(ice.x[i] - ice.x[i - 1], ice.z[i] - ice.z[i - 1]);
			before[i] = sum;
		}
		for (int i = 0; i < N; i++) {
			double s = i + OUT;
			if (s == 0) {
				X[i] = start;
				Z[i] = aside(0, start);
			} else if (s > 0) {
				while (ahead < pen.n - 1 && along[ahead] < s) {
					ahead++;
				}
				double t = ahead == 0 ? 1 : Math.clamp((s - along[ahead - 1]) / (along[ahead] - along[ahead - 1]), 0, 1);
				X[i] = ahead == 0 ? pen.x[0] : pen.x[ahead - 1] + (pen.x[ahead] - pen.x[ahead - 1]) * t;
				Z[i] = ahead == 0 ? pen.z[0] : pen.z[ahead - 1] + (pen.z[ahead] - pen.z[ahead - 1]) * t;
			}
		}
		for (int i = -OUT - 1; i >= 0; i--) {
			double s = -(i + OUT);
			while (behind < ice.n - 1 && before[behind] < s) {
				behind++;
			}
			double t = behind == 0 ? 1 : Math.clamp((s - before[behind - 1]) / (before[behind] - before[behind - 1]), 0, 1);
			X[i] = behind == 0 ? ice.x[0] : ice.x[behind - 1] + (ice.x[behind] - ice.x[behind - 1]) * t;
			Z[i] = behind == 0 ? ice.z[0] : ice.z[behind - 1] + (ice.z[behind] - ice.z[behind - 1]) * t;
		}
		for (int i = 0; i < N; i++) {
			int a = Math.max(0, i - 2), b = Math.min(N - 1, i + 2);
			TURN[i] = Math.atan2(Z[b] - Z[a], X[b] - X[a]);
		}
		for (int i = 0; i < N; i++) {
			// No corner in the slope: each height is the mean of what lies eight blocks round it.
			double high = 0;
			for (int j = -8; j <= 8; j++) {
				high += steep(i + OUT + j);
			}
			Y[i] = high / 17;
		}
		int[] count = new int[WIDE * DEEP];
		for (int turn = 0; turn < 2; turn++) {
			for (int i = 0; i < N; i++) {
				for (int cx = cell(X[i] - 30, WEST); cx <= cell(X[i] + 30, WEST); cx++) {
					for (int cz = cell(Z[i] - 30, NORTH); cz <= cell(Z[i] + 30, NORTH); cz++) {
						if (cx < 0 || cz < 0 || cx >= WIDE || cz >= DEEP) {
							continue;
						}
						int c = cx * DEEP + cz;
						if (turn == 1) {
							NEAR[c][count[c]] = i;
						}
						count[c]++;
					}
				}
			}
			if (turn == 0) {
				for (int c = 0; c < NEAR.length; c++) {
					NEAR[c] = new int[count[c]];
				}
				Arrays.fill(count, 0);
			}
		}
	}

	private static int cell(double at, int from) {
		return Math.floorDiv((int) Math.floor(at) - from, CELL);
	}

	/** How high the road is before its corners are taken off. */
	private static double steep(double s) {
		if (s <= 0) {
			return FOOT;
		}
		for (int k = 0; k < 5; k++) {
			double from = k == 0 ? FOOT : BENDS[k - 1];
			if (s < RAMP1[k]) {
				return from + (BENDS[k] - from) * (s - RAMP0[k]) / (RAMP1[k] - RAMP0[k]);
			}
			if (s < BEND1[k]) {
				return BENDS[k];
			}
		}
		return s < LONG ? BENDS[4] + (SADDLE - BENDS[4]) * (s - RAMP0[5]) / (LONG - RAMP0[5]) : SADDLE - (SADDLE - INN) * Math.min(1, (s - LONG) / (OVER - LONG - 8));
	}

	// asking it

	private static double read(double[] from, double s) {
		double at = Math.clamp(s - OUT, 0, N - 1.001);
		int i = (int) at;
		return from[i] + (from[i + 1] - from[i]) * (at - i);
	}

	/** The middle of the road at so many blocks along it, at the height of the feet. */
	public static Vec3 at(double s) {
		return new Vec3(read(X, s), read(Y, s), read(Z, s));
	}

	/** The same, {@code v} blocks to the right for somebody going up. */
	public static Vec3 at(double s, double v) {
		double way = heading(s);
		return new Vec3(read(X, s) - Math.sin(way) * v, read(Y, s), read(Z, s) + Math.cos(way) * v);
	}

	public static double high(double s) {
		return read(Y, s);
	}

	/** Which way the road goes: nought is east and a quarter turn more is south. */
	public static double heading(double s) {
		double at = Math.clamp(s - OUT, 0, N - 1.001);
		int i = (int) at;
		double a = TURN[i], turn = TURN[i + 1] - a;
		turn -= Math.PI * 2 * Math.round(turn / (Math.PI * 2));
		return a + turn * (at - i);
	}

	/** Where a place falls on the road, or null when it is more than {@code within} blocks from the middle of it. */
	public static @Nullable Spot near(double px, double pz, double within) {
		int cx = cell(px, WEST), cz = cell(pz, NORTH);
		if (cx < 0 || cz < 0 || cx >= WIDE || cz >= DEEP) {
			return null;
		}
		double best = Double.MAX_VALUE;
		int at = -1;
		for (int i : NEAR[cx * DEEP + cz]) {
			double dx = px - X[i], dz = pz - Z[i], d = dx * dx + dz * dz;
			if (d < best) {
				best = d;
				at = i;
			}
		}
		if (at < 0 || best > (within + 1) * (within + 1)) {
			return null;
		}
		double way = TURN[at], dx = px - X[at], dz = pz - Z[at], v = dz * Math.cos(way) - dx * Math.sin(way);
		if (Math.abs(v) > within) {
			return null;
		}
		double s = at + OUT + Math.clamp(dx * Math.cos(way) + dz * Math.sin(way), -0.5, 0.5);
		return new Spot(s, v, high(s), heading(s));
	}

	/** Which ramp a place along the road is on, from 0, or -1 on the ice, in a turning place or on the way over. */
	public static int ramp(double s) {
		for (int k = 0; k < 6; k++) {
			if (s >= RAMP0[k] && s < RAMP1[k]) {
				return k;
			}
		}
		return -1;
	}

	/** Which turning place somebody is in, from 0, or -1. */
	public static int bend(double s) {
		for (int k = 0; k < 5; k++) {
			if (s >= BEND0[k] && s < BEND1[k]) {
				return k;
			}
		}
		return -1;
	}

	public static double rampFrom(int k) {
		return RAMP0[k];
	}

	public static double rampTo(int k) {
		return RAMP1[k];
	}

	/** The middle of what the road goes round in a turning place. */
	public static Vec3 round(int bend) {
		return new Vec3(ENDS[bend], BENDS[bend], -BACK * bend - ROUND);
	}

	/** How far along a ramp the road is at a place across the wall. */
	public static double across(int k, double px) {
		double low = RAMP0[k], high = RAMP1[k];
		boolean east = k % 2 == 0;
		for (int i = 0; i < 40; i++) {
			double mid = (low + high) / 2;
			if (read(X, mid) < px == east) {
				low = mid;
			} else {
				high = mid;
			}
		}
		return (low + high) / 2;
	}
}
