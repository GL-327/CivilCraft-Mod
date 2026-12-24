package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.land.Noise;
import java.util.Arrays;

/**
 * The big dune of F12: a wave of sand 180 high that stopped just before it broke. It begins behind the machine's left wing, bends over the
 * rail in a hollow that somebody can walk through for 300 blocks and sinks again further down the beach. It is drawn as slices across the
 * rail, one for every block along it, and what a column of the land needs of a slice is kept: how high the sand under the hollow is, how
 * high the hollow and how high the top. Everything is in half blocks over the flat sand.
 *
 * <p>The measure is the machine's: {@code c} runs down the wind along the rail and {@code s} from the rail to the side the dune is on.
 */
final class FlightDune {
	/** Where it begins and ends along the rail, and from where to where it can reach across it. */
	static final int FROM = 97, TO = 760, NEAR = -44, FAR = 430;
	static final int HIGH = 180;
	/** The top of it, where it is highest and nearest to the machine. */
	static final int SUMMIT_C = 156, SUMMIT_S = 34;
	private static final int WIDE = FAR - NEAR + 1;
	/** How far apart the lines in it are along the rail, and how far down the wind they run for each block away from it, as in a feather. */
	static final double BARB = 15, SWEEP = 1.3;

	private final short[] floor = new short[(TO - FROM + 1) * WIDE], under = new short[floor.length], top = new short[floor.length];
	/** How far along the skin of the slice each of the three is from the rail, for the lines that run up it. */
	private final short[] floorAlong = new short[floor.length], underAlong = new short[floor.length], topAlong = new short[floor.length];
	/** For each slice the nearest and the lowest of the edge that hangs over. {@link Integer#MAX_VALUE} where nothing hangs. */
	private final int[] lipS = new int[TO - FROM + 1], lipH = new int[TO - FROM + 1];
	private final long seed;

	FlightDune(long seed) {
		this.seed = seed;
		Arrays.fill(lipS, Integer.MAX_VALUE);
		for (int c = FROM; c <= TO; c++) {
			slice(c);
		}
	}

	// how it is shaped

	/** How high it is at a slice. */
	static double high(double c) {
		return HIGH * Noise.step(97, 152, c) * sinks(c);
	}

	/** How it gets lower again down the wind. */
	private static double sinks(double c) {
		return (1 - 0.86 * Noise.step(300, 690, c)) * (1 - Noise.step(690, 760, c));
	}

	/** Where its highest line runs. */
	static double crest(double c) {
		return 30 + 104 * Math.pow(1 - Noise.step(97, 166, c), 1.3) + 78 * Noise.step(300, 690, c);
	}

	/** How far it has bent over: 0 for a plain dune, 1 for a wave about to break. */
	static double curl(double c) {
		return Noise.step(116, 164, c) * (1 - Noise.step(322, 505, c));
	}

	/** The points of one slice from its foot by the rail, up the face, round the hollow and the lip and down its back. */
	private void slice(int c) {
		double at = c + 0.5, high = high(at), crest = crest(at), curl = curl(at), q = high / HIGH;
		if (high < 1) {
			return;
		}
		double wide = Math.pow(q, 0.75), foot = Math.max(crest - 0.8 * high, Math.min(crest - 1, 12)), back = 335 * Math.pow(q, 0.6);
		int front = 420, rear = 170, n = front + rear + 1;
		double[] s = new double[n], h = new double[n], along = new double[n];
		for (int i = 0; i <= front; i++) {
			double t = i / (double) front, ps = crest - (crest - foot) * (1 - t), ph = high * t, ws, wh;
			if (t < 0.6) {
				double a = Math.toRadians(-90 + 258 * t / 0.6);
				ws = crest - 10 * wide + 50 * wide * Math.cos(a);
				wh = 74 * q + 76 * q * Math.sin(a);
			} else {
				double a = Math.toRadians(180 - 90 * (t - 0.6) / 0.4);
				ws = crest + 62 * wide * Math.cos(a);
				wh = 88 * q + 92 * q * Math.sin(a);
			}
			s[i] = ps + (ws - ps) * curl;
			h[i] = ph + (wh - ph) * curl;
		}
		for (int i = 1; i <= rear; i++) {
			double t = i / (double) rear;
			s[front + i] = crest + back * t;
			// The wind has taken more of it the further it is from the rail, so that its front is a bow.
			double later = 104 * Math.pow(Math.max(0, s[front + i] - 70) / 330, 1.5);
			h[front + i] = HIGH * sinks(at) * Noise.step(97, 152, at - later) * Math.pow(1 - t, 1.35) * (1 + 0.35 * t);
		}
		along[0] = Math.max(0, s[0]);
		for (int i = 1; i < n; i++) {
			along[i] = along[i - 1] + Math.hypot(s[i] - s[i - 1], h[i] - h[i - 1]);
		}
		// Every barb stands out a little from the skin, all the way round.
		double[] os = new double[n], oh = new double[n];
		for (int i = 0; i < n; i++) {
			int a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1);
			double ds = s[b] - s[a], dh = h[b] - h[a], len = Math.max(1e-6, Math.hypot(ds, dh)), out = rib(at, along[i]) * Math.min(1, q * 3) * Noise.step(3, 22, along[i] - along[0]);
			os[i] = s[i] - dh / len * out;
			oh[i] = h[i] + ds / len * out;
		}
		double[][] cross = new double[WIDE][];
		for (int i = 1; i < n; i++) {
			double from = Math.min(os[i - 1], os[i]), to = Math.max(os[i - 1], os[i]);
			for (int cell = (int) Math.ceil(from - 0.5); cell + 0.5 < to; cell++) {
				if (cell < NEAR || cell > FAR) {
					continue;
				}
				double t = (cell + 0.5 - os[i - 1]) / (os[i] - os[i - 1]);
				double[] old = cross[cell - NEAR], now = old == null ? new double[2] : Arrays.copyOf(old, old.length + 2);
				now[now.length - 2] = oh[i - 1] + (oh[i] - oh[i - 1]) * t;
				now[now.length - 1] = along[i - 1] + (along[i] - along[i - 1]) * t;
				cross[cell - NEAR] = now;
			}
		}
		for (int cell = 0; cell < WIDE; cell++) {
			if (cross[cell] != null) {
				keep(c, cell, cross[cell]);
			}
		}
		fingers(c);
	}

	/** How far a barb stands out of the skin, from the place along the rail and the way round the slice. */
	private double rib(double c, double along) {
		double f = part(c, along, BARB * 2), n = Noise.at(seed + 71, c * 0.4 - along * 0.5, along * 0.25, 40);
		return (1 + 0.5 * n) * (f < 0.72 ? 2.1 * Math.pow(f / 0.72, 1.5) : 2.1 * (1 - (f - 0.72) / 0.28)) - 0.7;
	}

	/** Where between two barbs a place is, 0 to 1. */
	static double part(double c, double along, double apart) {
		double v = (c - along * SWEEP) / apart;
		return v - Math.floor(v);
	}

	/** Sorts where a column meets the skin and keeps the widest gap in it. */
	private void keep(int c, int cell, double[] cross) {
		int n = cross.length / 2, at = (c - FROM) * WIDE + cell;
		for (int i = 1; i < n; i++) {
			for (int k = i; k > 0 && cross[2 * k] < cross[2 * k - 2]; k--) {
				double h = cross[2 * k], a = cross[2 * k + 1];
				cross[2 * k] = cross[2 * k - 2];
				cross[2 * k + 1] = cross[2 * k - 1];
				cross[2 * k - 2] = h;
				cross[2 * k - 1] = a;
			}
		}
		boolean ground = n % 2 == 1;
		int gap = -1;
		double most = 4;
		for (int i = ground ? 0 : -1; i + 1 < n - 1; i += 2) {
			double low = i < 0 ? 0 : Math.max(0, cross[2 * i]), wide = cross[2 * i + 2] - low;
			if (wide > most) {
				most = wide;
				gap = i;
			}
		}
		top[at] = half(Math.max(0, cross[2 * n - 2]));
		topAlong[at] = (short) cross[2 * n - 1];
		if (n > 1 && most > 4) {
			floor[at] = gap < 0 ? 0 : half(Math.max(0, cross[2 * gap]));
			floorAlong[at] = gap < 0 ? 0 : (short) cross[2 * gap + 1];
			under[at] = half(cross[2 * gap + 2]);
			underAlong[at] = (short) cross[2 * gap + 3];
			int s = cell + NEAR;
			if (s < lipS[c - FROM]) {
				lipS[c - FROM] = s;
				lipH[c - FROM] = under[at] / 2;
			}
		}
	}

	private static short half(double h) {
		return (short) Math.round(h * 2);
	}

	/** The edge that hangs over ends in fingers of sand, long and short. */
	private void fingers(int c) {
		int lip = lipS[c - FROM];
		double curl = curl(c + 0.5);
		if (lip == Integer.MAX_VALUE || curl < 0.35) {
			return;
		}
		double drop = 0;
		for (int near = -1; near <= 1; near++) {
			long id = Math.floorDiv(c, 8) + near;
			double middle = (id + 0.2 + 0.6 * roll(id, 1)) * 8, wide = 1.7 + 1.9 * roll(id, 2), length = (7 + 30 * Math.pow(roll(id, 3), 1.8)) * curl, off = Math.abs(c + 0.5 - middle) / wide;
			drop = Math.max(drop, off < 1 ? length * (1 - off * off) : 0);
		}
		for (int s = lip; s < lip + 3; s++) {
			int at = (c - FROM) * WIDE + s - NEAR;
			if (s >= NEAR && under[at] > 0) {
				under[at] = (short) Math.max(under[at] - 2 * (int) (drop * (1 - 0.3 * (s - lip))), 60);
			}
		}
	}

	private double roll(long id, int salt) {
		return Noise.unit(Noise.hash(seed + 73, id, salt));
	}

	// asking it

	private static int at(int c, int s) {
		return c < FROM || c > TO || s < NEAR || s > FAR ? -1 : (c - FROM) * WIDE + s - NEAR;
	}

	/** Half blocks from the flat sand to the top of it, nought where it is not. */
	int top(int c, int s) {
		int at = at(c, s);
		return at < 0 ? 0 : top[at];
	}

	/** Half blocks of sand under the hollow, only where there is a hollow. */
	int floor(int c, int s) {
		int at = at(c, s);
		return at < 0 ? 0 : floor[at];
	}

	/** Half blocks up to the roof of the hollow, or nought where there is none and it is sand all the way. */
	int under(int c, int s) {
		int at = at(c, s);
		return at < 0 ? 0 : under[at];
	}

	/** How far along the skin from the rail a surface is: 0 the floor, 1 the roof of the hollow, 2 the top. */
	int along(int c, int s, int which) {
		int at = at(c, s);
		return at < 0 ? 0 : (which == 0 ? floorAlong : which == 1 ? underAlong : topAlong)[at];
	}

	/** The nearest place across the rail that the edge reaches at a slice, or {@link Integer#MAX_VALUE}. */
	int lip(int c) {
		return c < FROM || c > TO ? Integer.MAX_VALUE : lipS[c - FROM];
	}

	/** How high the end of the edge is at a slice, in blocks, without its fingers. */
	int lipHigh(int c) {
		return c < FROM || c > TO ? 0 : lipH[c - FROM];
	}

	/** Whether a block of it is there: {@code h} blocks over the flat sand, 1 for the first. */
	boolean solid(int c, int s, int h) {
		int at = at(c, s);
		if (at < 0 || top[at] == 0) {
			return h <= 0;
		}
		return under[at] == 0 ? 2 * h <= top[at] + 1 : 2 * h <= floor[at] + 1 || 2 * h > under[at] + 1 && 2 * h <= top[at] + 1;
	}
}
