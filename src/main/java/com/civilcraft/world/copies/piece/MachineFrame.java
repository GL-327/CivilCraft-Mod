package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Rigging;
import net.minecraft.world.level.block.state.BlockState;

/**
 * What holds the wings of the machine in F12 together and what holds the machine down: the uprights with wire crossed between them, the
 * runners it stands on that curl up in front to carry the elevator, the booms to the rudder, the truck it is leaving behind on the rail and
 * the ropes and pegs of the people who were sent.
 */
final class MachineFrame {
	/** Where the two runners are, to each side of the rail, and how high their undersides are in the middle. */
	static final int RUNNER = 17, RIDE = 6;
	/** The elevator: how far ahead its middle is, half of its span, how deep it is and how high its two planes stand. */
	static final int NOSE = -86, ELEVATOR = 44, DEEP = 18, NOSE_LOW = 26, NOSE_HIGH = 44;
	/** The rudders: how far to each side they stand, where their posts are, and the heights of their two ends. */
	static final int RUDDER = 5, POST = 51, RUDDER_LOW = 17, RUDDER_HIGH = 61;
	private static final double RIVET = 3;

	private final MachineBoard b;
	private final Machine.Palette p;
	private final MachineBoard.Wood spar = MachineBoard.Wood.of("stripped_spruce_log"), ash = MachineBoard.Wood.of("stripped_oak_log"), quill = MachineBoard.Wood.of("stripped_birch_log");
	private final BlockState iron = Blk.of("polished_deepslate"), plank = Blk.of("oak_planks"), bag = Blk.of("packed_mud");

	MachineFrame(MachineBoard board, Machine.Palette palette) {
		this.b = board;
		this.p = palette;
	}

	// sums

	/** The first free block over a wing, and the last one under it. */
	static int over(int foot, int c, int s) {
		return Math.floorDiv((int) Math.round(MachineWings.skin(foot, c + 0.5, s, true) * 2) + 1, 2);
	}

	static int under(int foot, int c, int s) {
		return Math.floorDiv((int) Math.round(MachineWings.skin(foot, c + 0.5, s, false) * 2), 2) - 1;
	}

	/** How high the underside of a runner is. */
	static double ride(double c) {
		return RIDE + MachineWings.nose(c);
	}

	// laying it

	void draw() {
		spars();
		uprights();
		runners();
		elevator(NOSE_LOW);
		elevator(NOSE_HIGH);
		elevatorUprights();
		booms();
		rudder(RUDDER);
		rudder(-RUDDER);
		truck();
	}

	/** The rear spars, under the barbs that rest on them. */
	private void spars() {
		for (int foot : new int[] {MachineWings.LOW, MachineWings.LOW + MachineWings.GAP}) {
			for (int s = -139; s <= 139; s++) {
				int h = under(foot, MachineWings.REAR, s);
				for (int c = MachineWings.REAR; c <= MachineWings.REAR + 1; c++) {
					b.set(c, h, s, spar.across());
				}
			}
		}
	}

	/** Uprights in pairs, three deep in front and two behind, thinner at both ends and shod with iron. */
	private void uprights() {
		int low = MachineWings.LOW, high = low + MachineWings.GAP, front = MachineWings.FRONT, rear = MachineWings.REAR;
		for (int at : MachineWings.STATIONS) {
			for (int side = -1; side <= 1; side += 2) {
				int s = at * side, foot = under(low, front, s) + 2, head = over(high, front, s) - 2;
				b.box(front - 1, foot, s, front + 1, head, s, spar.up());
				int a = over(low, front, s), z = under(high, front, s);
				for (int c : new int[] {front - 1, front + 1}) {
					b.set(c, a, s, iron);
					b.set(c, z, s, iron);
				}
				a = over(low, rear, s);
				z = under(high, rear, s);
				b.box(rear, a, s, rear + 1, z, s, spar.up());
				b.set(rear + 1, a, s, iron);
				b.set(rear + 1, z - 1, s, iron);
			}
		}
	}

	/** Wire from the foot of each upright to the head of the next and back again, and fore and aft between the two of a pair. */
	void wires() {
		int low = MachineWings.LOW, high = low + MachineWings.GAP, front = MachineWings.FRONT, rear = MachineWings.REAR;
		int[] all = new int[MachineWings.STATIONS.length * 2];
		for (int i = 0; i < MachineWings.STATIONS.length; i++) {
			all[MachineWings.STATIONS.length + i] = MachineWings.STATIONS[i];
			all[MachineWings.STATIONS.length - 1 - i] = -MachineWings.STATIONS[i];
		}
		for (int i = 0; i + 1 < all.length; i++) {
			for (int c : new int[] {front, rear}) {
				b.taut(c, over(low, c, all[i] + 1) + 1, all[i] + 1, 0, 1, 1, 60, p.wire());
				b.taut(c, over(low, c, all[i + 1] - 1) + 1, all[i + 1] - 1, 0, 1, -1, 60, p.wire());
			}
		}
		for (int s : all) {
			b.taut(front + 2, over(low, front + 2, s) + 1, s, 1, 1, 0, 60, p.wire());
			b.taut(rear - 1, over(low, rear - 1, s) + 1, s, -1, 1, 0, 60, p.wire());
			b.taut(front + 2, under(high, front + 2, s) - 1, s, 1, -1, 0, 60, p.wire());
			b.taut(rear - 1, under(high, rear - 1, s) - 1, s, -1, -1, 0, 60, p.wire());
		}
		// The elevator and the tail have theirs as well.
		for (int side = -1; side <= 1; side += 2) {
			for (int[] bay : new int[][] {{6, 24}, {24, 42}}) {
				b.taut(NOSE - 4, NOSE_LOW + 6, side * (bay[0] + 1), 0, 1, side, 30, p.wire());
				b.taut(NOSE - 4, NOSE_LOW + 6, side * (bay[1] - 1), 0, 1, -side, 30, p.wire());
			}
			b.taut(20, 18, side * RUDDER, 1, 1, 0, 60, p.wire());
			b.taut(20, 57, side * RUDDER, 1, -1, 0, 60, p.wire());
		}
	}

	/** A runner lies level under the wing, goes forward and curls up as a sledge's does until it carries the elevator. */
	private void runners() {
		for (int side = -1; side <= 1; side += 2) {
			double s = side * RUNNER + 0.5, cc = 31, hh = ride(31) + 1;
			for (double c = 31; c >= -60; c -= 1) {
				b.beam(cc, hh, s, c, ride(c) + 1, s, 2, 2, ash);
				cc = c;
				hh = ride(c) + 1;
			}
			double fc = cc, fh = hh;
			for (int i = 1; i <= 40; i++) {
				double t = i / 40.0 * Math.PI / 2, c = fc - 31 * Math.sin(t), h = fh + 34 * (1 - Math.cos(t));
				b.beam(cc, hh, s, c, h, s, 2, 2, ash);
				cc = c;
				hh = h;
			}
			// Short legs from the lower wing down to it, and a long brace up to the curl.
			for (int c : new int[] {MachineWings.FRONT, MachineWings.REAR}) {
				int top = under(MachineWings.LOW, c, side * RUNNER), foot = (int) Math.floor(ride(c)) + 2;
				b.box(c, foot, side * RUNNER, c + 1, top, side * RUNNER, spar.up());
				b.set(c, foot, side * RUNNER, iron);
			}
			b.beam(-23, MachineWings.LOW + 1.5, s, -46, ride(-46) + 2, s, 1, 2, spar);
			b.beam(-20, MachineWings.LOW + MachineWings.GAP, s, -80, NOSE_HIGH + 1, s, 2, 2, spar);
			b.beam(-23, MachineWings.LOW + 2, s, -80, NOSE_LOW, s, 2, 2, spar);
		}
	}

	/** A plane of the elevator: a feather to each side, no thicker than its own cloth. */
	private void elevator(int foot) {
		for (int s = -ELEVATOR; s <= ELEVATOR; s++) {
			double a = Math.abs(s), out = a > 32 ? Math.pow((a - 32) / (ELEVATOR - 32.0), 2.2) : 0;
			double from = NOSE - DEEP / 2.0 + 5 * out, to = NOSE + DEEP / 2.0 - 8 * out, shaft = NOSE - 4 + 2 * out;
			for (int c = (int) Math.floor(from); c <= to; c++) {
				double k = (c + 0.5 - from) / (to - from);
				if (k < 0 || k > 1) {
					continue;
				}
				double d = c + 0.5 - shaft, sweep = d < 0 ? -d * 0.6 : d * (0.6 + 0.02 * d), at = a - sweep + 300;
				int barb = (int) Math.floor(at / RIVET);
				boolean gap = at - barb * RIVET >= RIVET - 1 && d > 2.5 && a > 3, end = d > 0 && k > 0.93 && Math.floorMod(barb, 2) == 0;
				if (gap || end) {
					continue;
				}
				int twice = (int) Math.round((foot + MachineWings.nose(c - NOSE) * 1.6 + 2.2 * Math.sin(Math.PI * Math.pow(k, 0.7))) * 2), tone = a > 38 ? 2 : Math.floorMod(barb, 2);
				if ((twice & 1) == 0) {
					b.set(c, Math.floorDiv(twice, 2) - 1, s, tone == 0 ? p.vane() : tone == 1 ? p.covert() : p.tip());
				} else {
					b.set(c, Math.floorDiv(twice, 2), s, p.half(tone, false));
				}
			}
			if (a < 43) {
				b.set((int) Math.floor(shaft), foot, s, spar.across());
				b.set((int) Math.floor(shaft), foot + 2, s, quill.across());
			}
		}
	}

	private void elevatorUprights() {
		for (int at : new int[] {6, 24, 42}) {
			for (int side = -1; side <= 1; side += 2) {
				b.box(NOSE - 4, NOSE_LOW + 3, at * side, NOSE - 4, NOSE_HIGH - 1, at * side, spar.up());
				b.box(NOSE + 5, NOSE_LOW + 2, at * side, NOSE + 5, NOSE_HIGH - 1, at * side, spar.up());
			}
		}
		// What it turns on: a bar from runner to runner.
		for (int h : new int[] {NOSE_LOW - 1, NOSE_HIGH - 1}) {
			b.box(NOSE - 3, h, -RUNNER - 2, NOSE - 3, h, RUNNER + 2, ash.across());
			for (int side = -1; side <= 1; side += 2) {
				b.box(NOSE - 4, h - 1, side * RUNNER, NOSE - 2, h, side * RUNNER, iron);
			}
		}
	}

	/** Four booms that come together at the rudder posts. The lower two can be walked along. */
	private void booms() {
		for (int side = -1; side <= 1; side += 2) {
			double s = side * RUDDER + 0.5;
			b.beam(11, over(MachineWings.LOW, 13, 0) + 0.5, s, POST + 5, RUDDER_LOW + 2.5, s, 2, 1, spar);
			b.beam(12, under(MachineWings.LOW + MachineWings.GAP, 13, 0) + 0.5, s, POST + 5, RUDDER_HIGH - 3.5, s, 2, 1, spar);
		}
		for (int h : new int[] {RUDDER_LOW + 2, (RUDDER_LOW + RUDDER_HIGH) / 2, RUDDER_HIGH - 4}) {
			b.box(POST, h, -RUDDER, POST, h, RUDDER, spar.across());
			b.box(POST + 5, h, -RUDDER, POST + 5, h, RUDDER, spar.across());
		}
	}

	/** One of the two rudders: a feather that stands on its end. */
	private void rudder(int s) {
		double middle = (RUDDER_LOW + RUDDER_HIGH) / 2.0, half = (RUDDER_HIGH - RUDDER_LOW) / 2.0 + 0.5;
		for (int h = RUDDER_LOW; h <= RUDDER_HIGH; h++) {
			double e = (h + 0.5 - middle) / half, round = Math.pow(Math.max(0, 1 - e * e), 0.42);
			for (int c = POST - 5; c <= POST + 13; c++) {
				double d = c + 0.5 - POST - 0.5;
				if (d > 12.5 * round || d < -4.5 * round) {
					continue;
				}
				double at = h - (d > 0 ? d * (0.7 + 0.02 * d) : -d * 0.7) + 300;
				int barb = (int) Math.floor(at / RIVET);
				if (at - barb * RIVET >= RIVET - 1 && d > 3 || d > 12 * round - Math.floorMod(barb * 7, 3)) {
					continue;
				}
				b.set(c, h, s, h > RUDDER_HIGH - 7 ? p.tip() : Math.floorMod(barb, 2) == 0 ? p.vane() : p.covert());
			}
			b.set(POST, h, s, quill.up());
		}
		b.box(POST, RUDDER_LOW - 1, s, POST, RUDDER_LOW, s, iron);
		b.set(POST, RUDDER_HIGH + 1, s, quill.up());
	}

	/** The truck it was started from: a plank across the rail on two little wheels, with nothing on it any more. */
	private void truck() {
		b.box(-7, 4, -1, 1, 4, 1, plank);
		b.box(-5, 4, -21, -2, 4, 21, ash.across());
		b.box(-5, 4, -21, -2, 4, -21, iron);
		b.box(-5, 4, 21, -2, 4, 21, iron);
		for (int c : new int[] {-6, 0}) {
			b.set(c, 3, -1, iron);
			b.set(c, 3, 0, iron);
			b.set(c, 3, 1, iron);
		}
		for (int side = -1; side <= 1; side += 2) {
			b.set(-6, 3, side * 2, iron);
			b.set(0, 3, side * 2, iron);
			b.set(-3, 3, side * 12, ash.up());
			b.box(-3, 1, side * 20, -3, 3, side * 20, ash.up());
		}
	}

	// what holds it down

	/** Where the pegs are, for whoever wants to know what is tied to what. */
	static final int[][] ROPES = {
		// c, s, which way it goes out, and which wing it is tied to: 1 the upper and 0 the lower.
		{MachineWings.FRONT, 134, 0, 1, 1}, {MachineWings.FRONT, -134, 0, -1, 1}, {MachineWings.REAR, 134, 0, 1, 1}, {MachineWings.REAR, -134, 0, -1, 1},
		{-26, 92, -1, 0, 1}, {-26, -92, -1, 0, 1}, {-26, 51, -1, 0, 1}, {-26, -51, -1, 0, 1}, {-26, 126, -1, 0, 1}, {-26, -126, -1, 0, 1},
		{25, 92, 1, 0, 1}, {25, -92, 1, 0, 1}, {25, -51, 1, 0, 1}, {25, 126, 1, 0, 1}, {25, -126, 1, 0, 1},
		{-26, 72, -1, 1, 0}, {-26, -72, -1, -1, 0}, {25, 72, 1, 1, 0}, {25, -72, 1, -1, 0}, {-26, 108, -1, 1, 0}, {-26, -108, -1, -1, 0}, {25, 108, 1, 1, 0}, {25, -108, 1, -1, 0}};

	void ropes() {
		for (int[] r : ROPES) {
			int foot = r[4] == 1 ? MachineWings.LOW + MachineWings.GAP : MachineWings.LOW, c = r[0], s = r[1];
			// A rope that goes out sideways is tied where the upright meets the wing, one that goes fore or aft at the edge of it.
			int in = r[2] == 0 ? c : (int) Math.floor(r[2] < 0 ? MachineWings.lead(s) + 1 : MachineWings.trail(s) - 2);
			int h = under(foot, in, s);
			if (r[2] != 0) {
				c = r[2] < 0 ? in - 1 : in + 1;
				b.soft(in, h, s, iron);
			}
			rope(c, h, s, r[2], r[3]);
		}
		for (int side = -1; side <= 1; side += 2) {
			rope(NOSE - 4, NOSE_LOW - 1, side * (ELEVATOR - 1), 0, side);
			rope(POST + 5, RUDDER_HIGH - 9, side * (RUDDER + 1), 0, side);
		}
	}

	/** A rope down to a peg, as straight as a ruler. */
	private void rope(int c, int h, int s, int dc, int ds) {
		BlockState line = p.rope().apply(Rigging.Way.of(dc, -1, ds));
		while (h > 2) {
			b.soft(c, h, s, line);
			c += dc;
			h--;
			s += ds;
		}
		peg(c, s, dc, ds);
	}

	/** A post driven in at a lean, with what they had to hand laid round it. */
	private void peg(int c, int s, int dc, int ds) {
		b.box(c, 0, s, c, 2, s, ash.up());
		b.set(c, 3, s, iron);
		int a = c + dc, z = s + ds;
		b.set(a, 1, z, bag);
		b.set(a + ds, 1, z + dc, bag);
		b.set(a - ds, 1, z - dc, bag);
		b.set(a, 2, z, bag);
		b.set(a + dc, 1, z + ds, bag);
	}
}
