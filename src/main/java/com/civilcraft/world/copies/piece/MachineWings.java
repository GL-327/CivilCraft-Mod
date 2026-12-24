package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Noise;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The wings of the machine in F12: two planes one over the other, 300 from tip to tip and 48 deep. Each half is one feather. Its shaft runs
 * out along the front spar, short barbs go forward from it to the leading edge and long ones back to where a sail would have its hem, all of
 * them swept towards the tip. The cut through a wing is a true curve, full in front and thin behind, and where it is full it is hollow and
 * somebody can walk from one tip to the other through the ribs.
 */
final class MachineWings {
	/** Half of the span, how deep a wing is in the middle and how high the lower one stands. */
	static final int HALF = 150, CHORD = 48, LOW = 13;
	/** From one wing up to the other. */
	static final int GAP = 46;
	/** How far the nose of everything is up for each block from its middle, and how far the tips hang. */
	static final double NOSE_UP = 0.055, DROOP = 7;
	/** Where the uprights stand between the wings, from the middle out, and how far fore and aft of the middle of a wing. */
	static final int[] STATIONS = {10, 51, 92, 133};
	static final int FRONT = -15, REAR = 13;
	/** How wide a barb is with the gap beside it. */
	private static final double BARB = 4;

	private final MachineBoard b;
	private final Machine.Palette p;
	private final BlockState rib = Blk.of("oak_planks"), light = Blk.of("white_stained_glass"), board = Blk.of("spruce_planks"), hung = Blk.of("lantern[hanging=true]");
	private final MachineBoard.Wood quill = MachineBoard.Wood.of("stripped_birch_log"), spar = MachineBoard.Wood.of("stripped_spruce_log");

	MachineWings(MachineBoard board, Machine.Palette palette) {
		this.b = board;
		this.p = palette;
	}

	// sums

	/** How much higher something stands for being {@code c} ahead of the middle or behind it. */
	static double nose(double c) {
		return -c * NOSE_UP;
	}

	static double droop(double s) {
		return -DROOP * (s / HALF) * (s / HALF);
	}

	/** Where the leading edge is, the shaft of the feather and the ends of the longest barbs, from the middle of the wing back. */
	static double lead(double s) {
		double a = Math.abs(s);
		return -CHORD / 2.0 + (a > 124 ? 15 * Math.pow((a - 124) / 26, 2.4) : 0);
	}

	static double shaft(double s) {
		double a = Math.abs(s);
		return FRONT + (a > 96 ? 10 * Math.pow((a - 96) / 54, 2) : 0);
	}

	static double trail(double s) {
		double a = Math.abs(s);
		return CHORD / 2.0 - (a > 98 ? 26 * Math.pow((a - 98) / 52, 2.3) : 0);
	}

	/** The middle line of the cut at a share of the way back, and half of how thick it is there, for a wing one block deep. */
	static double camber(double k) {
		return 0.0875 * (k < 0.3 ? k / 0.3 * (2 - k / 0.3) : (0.4 + 0.6 * k - k * k) / 0.49);
	}

	static double thick(double k) {
		return 0.61 * (0.2969 * Math.sqrt(k) - 0.126 * k - 0.3516 * k * k + 0.2843 * k * k * k - 0.1036 * k * k * k * k);
	}

	/** How high the upper skin of a wing is, or the lower one, over the ground. {@code foot} is the height of the wing. */
	static double skin(double foot, double c, double s, boolean upper) {
		double from = lead(s), deep = trail(s) - from, k = Math.clamp((c - from) / deep, 0, 1);
		return foot + droop(s) + nose(c) + deep * (camber(k) + (upper ? thick(k) : -thick(k)));
	}

	/** Which barb a place on a wing belongs to and how far across it, from 0 to {@link #BARB}. The last block of each is the gap. */
	record Barb(int number, double across) {
		boolean gap() {
			return across >= BARB - 1;
		}

		long roll(int salt) {
			return Noise.hash(9041, number, salt);
		}
	}

	static Barb barb(double c, double s, double shaft) {
		double a = Math.abs(s), d = c - shaft;
		// Straight at the root and leaning more towards the end the further out they grow.
		double sweep = d < 0 ? -d * 0.62 : d * (0.55 + 0.0052 * d) + d * 0.62 * Noise.step(80, 150, a);
		double at = a - sweep + 400;
		int number = (int) Math.floor(at / BARB);
		return new Barb(number - (int) (400 / BARB), at - number * BARB);
	}

	// laying them

	void draw() {
		wing(LOW);
		wing(LOW + GAP);
	}

	private void wing(int foot) {
		for (int s = -HALF; s <= HALF; s++) {
			double from = lead(s), to = trail(s), shaft = shaft(s);
			for (int c = (int) Math.floor(from); c <= Math.ceil(to); c++) {
				if (c + 0.5 >= from && c + 0.5 <= to) {
					column(foot, c, s, shaft, to);
				}
			}
			quill(foot, s, shaft);
		}
		ribs(foot);
	}

	private static int round(double h) {
		return (int) Math.round(h * 2);
	}

	/** One column of a wing: both skins where it is full and one row of barbs where it is thin. */
	private void column(int foot, int c, int s, double shaft, double to) {
		double x = c + 0.5, z = s;
		int top = round(skin(foot, x, z, true)), low = round(skin(foot, x, z, false));
		Barb barb = barb(x, z, shaft);
		boolean middle = Math.abs(s) <= 9;
		int tone = tone(barb, s, c - shaft);
		if (top - low >= 6) {
			// Hollow: a roof, a floor and air between. Light comes in along every third seam.
			boolean seam = barb.gap() && !middle;
			set(c, s, top, seam && tone == 0 ? 1 : tone, seam && Math.floorMod(barb.number, 3) == 0 ? light : null);
			int floor = Math.floorDiv(low, 2);
			double d = x - shaft;
			b.set(c, floor, s, d > 4 && d <= 6 && Math.abs(s) < 128 ? board : (low & 1) == 0 ? full(under(s)) : half(under(s), true));
			return;
		}
		if (top - low >= 3) {
			// Where the two skins come together there is wood between them.
			for (int h = Math.floorDiv(low + 1, 2); h < Math.floorDiv(top, 2); h++) {
				b.set(c, h, s, full(tone));
			}
			set(c, s, top, tone, null);
			return;
		}
		if (c < shaft) {
			set(c, s, Math.max(top, low + 1), 0, null);
			return;
		}
		// Loose barbs from here on. Their ends are round, some are short and here and there the vane has split.
		double left = to - x, half = (barb.across - 1.5) / 1.5, end = 1.7 * half * half + barb.roll(1) % 3 * 0.8;
		if (Math.floorMod(barb.roll(2), 13) == 0) {
			end += 7;
		}
		boolean open = barb.gap() && !(middle && left > 6);
		if (open || left < end) {
			return;
		}
		set(c, s, top - (Math.floorMod(barb.roll(3), 9) == 0 && left < 11 ? 1 : 0), tone, null);
	}

	/** Which cloth a barb is of: 0 pale, 1 a shade darker, 2 the dark of the tips. */
	private static int tone(Barb barb, int s, double back) {
		double out = barb.number * BARB + 14 * Noise.unit(barb.roll(4)) * 0.35;
		if (out > 121 && !(out > 133 && out < 141 && back > 2)) {
			return 2;
		}
		return Math.floorMod(barb.number, 2) == 0 ? 0 : 1;
	}

	private static int under(int s) {
		return Math.abs(s) > 134 ? 2 : 0;
	}

	private BlockState full(int tone) {
		return tone == 0 ? p.vane() : tone == 1 ? p.covert() : p.tip();
	}

	private BlockState half(int tone, boolean top) {
		return p.half(tone, top);
	}

	/** A skin whose upper face is {@code twice} half blocks up. {@code instead} is put in for a whole block. */
	private void set(int c, int s, int twice, int tone, BlockState instead) {
		int h = Math.floorDiv(twice, 2);
		if ((twice & 1) == 0) {
			b.set(c, h - 1, s, instead != null ? instead : full(tone));
		} else {
			b.set(c, h, s, half(tone, false));
		}
	}

	/** The shaft of the feather: a round ridge along the top that thins out to the tip, and the spar it is, seen from below. */
	private void quill(int foot, int s, double shaft) {
		int a = Math.abs(s), wide = a < 60 ? 3 : a < 118 ? 2 : 1;
		if (a < 10) {
			return;
		}
		for (int i = 0; i < wide; i++) {
			int c = (int) Math.floor(shaft - wide / 2.0 + 0.5) + i;
			int top = Math.floorDiv(round(skin(foot, c + 0.5, s, true)) + 1, 2), low = Math.floorDiv(round(skin(foot, c + 0.5, s, false)), 2);
			b.set(c, top - 1, s, quill.across());
			if (wide < 3 || i == 1) {
				b.set(c, top, s, quill.across());
			}
			b.set(c, low, s, spar.across());
			if (wide == 3 && i == 1 && a < 118) {
				b.set(c, low - 1, s, spar.across());
			}
		}
	}

	/** How far out the ribs of one half are. */
	static int[] ribs() {
		int[] out = new int[21];
		int n = 0;
		for (int i = 0; i < STATIONS.length; i++) {
			for (int k = 0; k < 6 && n < out.length; k++) {
				int at = STATIONS[i] + k * 7;
				if (at <= 146) {
					out[n++] = at;
				}
			}
		}
		return java.util.Arrays.copyOf(out, n);
	}

	/** Arches of board across the hollow part, two side by side, so that somebody inside looks from one end of a wing to the other. */
	private void ribs(int foot) {
		int[] all = ribs();
		for (int i = 0; i < all.length; i++) {
			for (int side = -1; side <= 1; side += 2) {
				int s = all[i] * side;
				double from = lead(s), to = trail(s);
				for (int c = (int) Math.floor(from); c <= to; c++) {
					int top = round(skin(foot, c + 0.5, s, true)), low = round(skin(foot, c + 0.5, s, false));
					if (top - low < 6) {
						continue;
					}
					int floor = Math.floorDiv(low, 2), roof = Math.floorDiv(top - 1, 2);
					for (int h = floor + 1; h < roof; h++) {
						if (!arch(c + 0.5 - shaft(s), h - floor, roof - floor - 1)) {
							b.set(c, h, s, rib);
						}
					}
				}
				if (i % 3 == 1 && all[i] < 120) {
					// Somebody hung a lamp under every third of them.
					int c = (int) Math.floor(shaft(s)) + 6, h = Math.floorDiv(round(skin(foot, c + 0.5, s + side, true)) - 1, 2) - 1;
					b.set(c, h, s + side, hung);
				}
			}
		}
	}

	/** Whether a rib is open there: {@code d} behind the shaft, {@code over} the floor, in a hollow {@code high} blocks from floor to roof. */
	static boolean arch(double d, int over, int high) {
		double side = d < 10.5 ? Math.min(d - 1, 9.5 - d) : Math.min(d - 11.5, 18.5 - d);
		return side > 0 && (over < high || high < 4 && side > 1) && !(over >= Math.min(high, 3) && side < 1.2);
	}
}
