package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.BlockState;

/**
 * What is on the machine in F12 besides the machine: the engine on the right hand side of the lower wing and the chains from it to both
 * propellers, the place on the left where somebody lay on his front to steer it, the bar to hold on to and every ladder and plank that the
 * people who were sent put up to get about on it.
 */
final class MachineWorks {
	/** The hub of each propeller: how far to each side, how high and how far back. The blades turn {@link #DISC} back. */
	static final int HUB_S = 38, HUB_H = 37, HUB_C = 26, DISC = 32;
	/** From a hub to the end of a blade. */
	static final double BLADE = 29;
	/** The engine, on the right. */
	static final int ENGINE_S = -19, ENGINE_H = 21;
	/** The middle line of where he lay, on the left. */
	static final int LAY_S = 19;
	/** The ladders between the wings: which uprights they are on. */
	static final int[] LADDERS = {10, -10, 92, -92};
	/** The lower front corner of the camera. */
	static final int[] CAMERA = {-52, 3, -31};
	/** The steps from the sand to the leading edge. */
	static final int STEPS_S = 33;

	/**
	 * Somebody lying on his front, from the top of his head to his feet, a row for each block. 1 is where the cloth is pressed a little and
	 * 2 where it is pressed most.
	 */
	private static final String[] LAY = {
		".......11111.......",
		"......1111111......",
		"......1111111......",
		"..1...1111111...1..",
		".111...11111...111.",
		".111....111....111.",
		".111.111111111.111.",
		".1111111222111111..",
		"..11111222221111...",
		"...111122222111....",
		"....1122222211.....",
		"....1122222211.....",
		"....1122222211.....",
		"....1112222111.....",
		".....11222211......",
		".....11222211......",
		".....11222211......",
		"....1122222211.....",
		"....1222222221.....",
		"....1222222221.....",
		"....1122222211.....",
		"....111122111......",
		"....1111.1111......",
		"....1111.1111......",
		"....1111.1111......",
		"....1111.1111......",
		".....111.111.......",
		".....121.121.......",
		".....121.121.......",
		".....111.111.......",
		".....111.111.......",
		".....111.111.......",
		".....111.111.......",
		".....111.111.......",
		"......11.11........",
		"......11.11........",
		".....111.111.......",
		"....111...111......"};

	/** A box somebody left something in: where it is and which lot of things it is filled with. */
	record Store(int c, int h, int s, String lot) {
	}

	private final MachineBoard b;
	private final Machine.Palette p;
	final List<Store> stores = new ArrayList<>();
	/** The first free block over the wing where his right hand was. */
	int[] hand = new int[3];
	private final MachineBoard.Wood spar = MachineBoard.Wood.of("stripped_spruce_log"), ash = MachineBoard.Wood.of("stripped_oak_log"), dark = MachineBoard.Wood.of("stripped_dark_oak_log");
	private final BlockState iron = Blk.of("polished_deepslate"), steel = Blk.of("iron_block"), black = Blk.of("gray_concrete"), grate = Blk.of("waxed_exposed_copper_grate"), copper = Blk.of("waxed_exposed_cut_copper"), brass = Blk.of("waxed_copper_block"),
		plank = Blk.of("oak_planks"), slab = Blk.of("oak_slab[type=bottom]"), post = Blk.of("oak_fence"), lamp = Blk.of("lantern"), hung = Blk.of("lantern[hanging=true]"), pad = Blk.of("brown_wool"), pressed = Blk.of("light_gray_wool"),
		barrel = Blk.of("barrel[facing=up]"), rug = Blk.of("brown_carpet"), link = Blk.of("iron_chain[axis=z]");

	MachineWorks(MachineBoard board, Machine.Palette palette) {
		this.b = board;
		this.p = palette;
	}

	private static int over(int foot, int c, int s) {
		return MachineFrame.over(foot, c, s);
	}

	// the engine and what it turns

	void engine() {
		int s = ENGINE_S, h = ENGINE_H, low = MachineWings.LOW;
		// Two bearers let into the wing, so that it stands level on a curve.
		for (int at : new int[] {s - 5, s + 5}) {
			for (int c = -15; c <= 14; c++) {
				b.box(c, Math.min(h - 1, over(low, c, at) - 1), at, c, h - 1, at, ash.along());
			}
		}
		// The crank case, with a room in it and the four cylinders lying side by side to the right.
		b.box(-13, h, s - 7, 12, h + 9, s + 7, black);
		b.box(-13, h, s - 7, 12, h, s + 7, iron);
		b.box(-13, h + 9, s - 7, 12, h + 9, s + 7, iron);
		b.hole(-12, h + 1, s + 1, 11, h + 8, s + 6);
		for (int i = 0; i < 4; i++) {
			double c = -9.5 + i * 6;
			b.round(Direction.Axis.Z, c, h + 5, s - 11, s, 2.6, 0, steel);
			b.round(Direction.Axis.Z, c, h + 5, s - 12, s - 12, 1.7, 0, iron);
			b.round(Direction.Axis.Z, c, h + 5, s - 10, s + 1, 1.6, 0, Blk.of("air"));
			// Each piston stands somewhere else in its cylinder, and its rod goes down to the crank.
			int out = new int[] {-9, -3, -7, -1}[i];
			b.round(Direction.Axis.Z, c, h + 5, s + out, s + out + 2, 1.6, 0, brass);
			b.box((int) Math.floor(c), h + 5, s + out + 3, (int) Math.floor(c), h + 5, s + 3, iron);
			b.box((int) Math.floor(c), h + 11, s - 6, (int) Math.floor(c), h + 11, s - 6, copper);
			b.box((int) Math.floor(c), h + 10, s - 6, (int) Math.floor(c), h + 10, s - 6, copper);
		}
		b.box(-10, h + 12, s - 6, 9, h + 12, s - 6, copper);
		// On the outside it has ribs, and between them round covers that can be taken off.
		for (int c = -13; c <= 12; c += 5) {
			b.box(c, h + 1, s + 7, c, h + 8, s + 7, iron);
			b.box(c, h + 1, s - 7, c, h + 1, s - 7, iron);
		}
		for (int c = -11; c <= 9; c += 5) {
			b.round(Direction.Axis.Z, c + 1, h + 5, s + 7, s + 7, 2.3, 0, steel);
			b.box(c, h + 4, s + 7, c + 1, h + 5, s + 7, copper);
		}
		b.round(Direction.Axis.X, h + 4.5, s + 4.5, -12, 11, 1.1, 0, steel);
		// The door into it is at the front, over the bearers.
		b.hole(-13, h + 1, s + 1, -13, h + 3, s + 2);
		b.hole(-14, h, s + 1, -14, h + 3, s + 2);
		b.box(-14, over(low, -14, s + 1) - 1, s + 1, -14, h - 1, s + 2, plank);
		for (int c = -11; c <= 10; c++) {
			b.set(c, h + 1, s + 6, c % 4 == 0 ? barrel : slab);
		}
		stores.add(new Store(-8, h + 1, s + 6, "engine"));
		stores.add(new Store(8, h + 1, s + 6, "engine"));
		// Inside it is lined with sheet and there is still a little fire in the last of the four.
		b.box(8, h + 4, s - 9, 8, h + 5, s - 9, Blk.of("shroomlight"));
		for (int c = -9; c <= 9; c += 6) {
			b.set(c, h + 8, s + 2, hung);
		}
		// The flywheel behind it, and the shaft with the two sprockets.
		b.round(Direction.Axis.X, h + 5, s + 0.5, 14, 15, 6.3, 0, steel);
		b.round(Direction.Axis.X, h + 5, s + 0.5, 14, 15, 5.1, 3.4, iron);
		b.round(Direction.Axis.X, h + 5, s + 0.5, 13, 29, 1.2, 0, iron);
		// What cools it is a flat upright box on the front upright.
		b.box(-19, h + 1, s + 5, -18, h + 33, s + 8, grate);
		b.box(-19, h, s + 5, -18, h, s + 8, copper);
		b.box(-19, h + 34, s + 5, -18, h + 34, s + 8, copper);
		b.box(-17, h + 33, s + 7, -17, h + 33, s + 8, copper);
		b.box(-17, h + 2, s + 7, -17, h + 2, s + 8, copper);
		// The tank is a small round one under the upper wing. There was never enough in it for a long way.
		int up = MachineFrame.under(low + MachineWings.GAP, -4, s + 8);
		b.round(Direction.Axis.X, up - 3.5, s + 4.5, -13, 5, 2.9, 0, brass);
		b.round(Direction.Axis.X, up - 3.5, s + 4.5, -14, -14, 1.9, 0, copper);
		b.round(Direction.Axis.X, up - 3.5, s + 4.5, 6, 6, 1.9, 0, copper);
		b.box(-10, up - 1, s + 4, -10, up, s + 4, iron);
		b.box(2, up - 1, s + 4, 2, up, s + 4, iron);
		b.box(-11, h + 10, s + 4, -11, up - 6, s + 4, Blk.of("waxed_lightning_rod[facing=up]"));
	}

	/** A chain from the engine to each hub, a plank walk along the top of it and the bearing at the end. */
	void drive() {
		int c = HUB_C + 1;
		for (int side = -1; side <= 1; side += 2) {
			double sa = ENGINE_S + 0.5, ha = ENGINE_H + 5, sb = side * HUB_S + 0.5, hb = HUB_H;
			int from = (int) Math.min(sa, sb), to = (int) Math.max(sa, sb);
			// The planks climb a little faster than the chain, so that they are as high as the deck where the deck begins.
			double edge = side * (HUB_S - 4) + 0.5;
			for (int s = from; s <= to; s++) {
				double t = (s + 0.5 - sa) / (sb - sa), h = ha + (hb - ha) * t;
				// The chain goes out along the top and comes back along the bottom, and every few blocks a stay keeps the two apart.
				int up = (int) Math.floor(h + 1.5), down = (int) Math.floor(h - 1.5);
				b.set(c - 1, up, s, link);
				b.set(c - 1, down, s, link);
				if (Math.floorMod(s, 6) == 0) {
					b.box(c - 1, down + 1, s, c - 1, up - 1, s, spar.up());
				}
				walk(c, s, (int) Math.round((ha + 3 + (hb - ha) * Math.min(1, (s + 0.5 - sa) / (edge - sa))) * 2));
			}
			hub(side * HUB_S);
		}
		// The landing by the engine where both of them start, and steps up to it from the wing.
		int top = ENGINE_H + 7;
		b.box(22, top, ENGINE_S - 3, 29, top, ENGINE_S + 3, plank);
		for (int i = 0; i < 14; i++) {
			int s = ENGINE_S + 5 + i, h = top - i, on = Math.max(over(MachineWings.LOW, 17, s), over(MachineWings.LOW, 18, s));
			if (h < on) {
				break;
			}
			b.box(17, h, s, 18, h, s, Blk.of("oak_stairs[facing=north]"));
			if (h > on) {
				b.box(17, h - 1, s, 18, h - 1, s, ash.across());
			}
		}
		b.box(17, top, ENGINE_S + 2, 22, top, ENGINE_S + 4, plank);
		// Rungs up the back of the engine.
		for (int h = over(MachineWings.LOW, 13, ENGINE_S - 6); h <= ENGINE_H + 9; h++) {
			b.set(13, h, ENGINE_S - 6, Blk.of("ladder[facing=east]"));
			b.soft(12, h, ENGINE_S - 6, ash.up());
		}
		for (int s : new int[] {ENGINE_S - 3, ENGINE_S + 3}) {
			b.box(29, over(MachineWings.LOW, 23, s), s, 29, top - 1, s, ash.up());
		}
	}

	/** Two planks side by side with their upper face {@code twice} half blocks up. */
	private void walk(int c, int s, int twice) {
		for (int i = -1; i <= 0; i++) {
			int h = Math.floorDiv(twice, 2);
			if ((twice & 1) == 0) {
				b.set(c + i, h - 1, s, plank);
			} else {
				b.set(c + i, h, s, slab);
			}
			b.clear(c + i, h + 1, s);
			b.clear(c + i, h + 2, s);
		}
	}

	/** The bearing of a propeller on its six stays, with a place to stand behind the blades. */
	private void hub(int s) {
		int low = MachineWings.LOW, high = low + MachineWings.GAP;
		b.round(Direction.Axis.X, HUB_H, s + 0.5, HUB_C - 2, HUB_C + 3, 3.2, 0, iron);
		b.round(Direction.Axis.X, HUB_H, s + 0.5, HUB_C - 12, DISC + 1, 1.3, 0, steel);
		b.round(Direction.Axis.X, HUB_H, s + 0.5, DISC - 1, DISC + 2, 2.7, 0, dark.along());
		b.round(Direction.Axis.X, HUB_H, s + 0.5, DISC + 3, DISC + 3, 1.6, 0, iron);
		for (int side = -1; side <= 1; side += 2) {
			b.beam(MachineWings.REAR + 2, over(low, MachineWings.REAR, s), s + 0.5 + side * 7, HUB_C, HUB_H - 2.5, s + 0.5 + side * 2, 1, 1, spar);
			b.beam(MachineWings.REAR + 2, MachineFrame.under(high, MachineWings.REAR, s), s + 0.5 + side * 7, HUB_C, HUB_H + 2.5, s + 0.5 + side * 2, 1, 1, spar);
		}
		b.beam(MachineWings.REAR + 2, HUB_H, s + 0.5, HUB_C - 2, HUB_H, s + 0.5, 1, 1, spar);
		int deck = HUB_H + 2;
		b.box(HUB_C - 3, deck, s - 3, HUB_C + 3, deck, s + 3, plank);
		b.hole(HUB_C - 3, deck + 1, s - 3, HUB_C + 3, deck + 3, s + 3);
		for (int c : new int[] {HUB_C - 3, HUB_C + 3}) {
			for (int at : new int[] {s - 3, s + 3}) {
				b.box(c, deck + 1, at, c, deck + 2, at, post);
			}
		}
		b.set(HUB_C - 3, deck + 3, s - 3, lamp);
		b.set(HUB_C - 3, deck + 1, s + 1, barrel);
		stores.add(new Store(HUB_C - 3, deck + 1, s + 1, "hub"));
	}

	/**
	 * How far a place on a blade is across it and along the shaft: {@code r} out from the hub and {@code t} from -1 to 1 across. It is wide
	 * past the middle, round at the end and twisted, so that near the hub it lies almost along the shaft.
	 */
	static double[] blade(double r, double t) {
		double k = Math.clamp(r / BLADE, 0, 1), wide = 1.5 + 2.5 * Math.sin(Math.PI * Math.min(1, Math.pow(k, 1.35))) + (k > 0.93 ? -2.2 * (k - 0.93) / 0.07 : 0), pitch = Math.toRadians(62 - 44 * Math.pow(k, 0.7));
		return new double[] {t * wide * Math.cos(pitch), t * wide * Math.sin(pitch)};
	}

	/** The propellers as they stand for somebody who cannot be shown them turning. */
	void blades() {
		for (int side = -1; side <= 1; side += 2) {
			double turn = side < 0 ? 0.9 : 2.3;
			for (double r = 3; r <= BLADE; r += 0.4) {
				for (double t = -1; t <= 1; t += 0.08) {
					double[] at = blade(r, t);
					for (int end = -1; end <= 1; end += 2) {
						double h = HUB_H + end * (r * Math.sin(turn) + at[0] * Math.cos(turn)), s = side * HUB_S + 0.5 + end * (r * Math.cos(turn) - at[0] * Math.sin(turn)), c = DISC + 0.5 + at[1] * side;
						b.soft((int) Math.floor(c), (int) Math.floor(h), (int) Math.floor(s), p.blade());
					}
				}
			}
		}
	}

	// the one who lay there

	void cradle() {
		int low = MachineWings.LOW;
		for (int row = 0; row < LAY.length; row++) {
			int c = -21 + row;
			for (int i = 0; i < 19; i++) {
				int s = LAY_S - 9 + i, mark = LAY[row].charAt(i), top = over(low, c, s) - 1;
				if (mark == '.') {
					continue;
				}
				int down = mark == '2' ? 2 : 1;
				for (int h = top; h > top - down; h--) {
					b.clear(c, h, s);
				}
				b.set(c, top - down, s, mark == '2' ? pressed : p.covert());
			}
		}
		// The yoke his hips lay in, which he moved from side to side to steer it, and the wires it pulled.
		int c = -21 + 18, top = over(low, c, LAY_S);
		for (int side = -1; side <= 1; side += 2) {
			b.box(c - 2, top, LAY_S + side * 7, c + 3, top, LAY_S + side * 7, spar.along());
			b.box(c - 1, top + 1, LAY_S + side * 7, c + 2, top + 1, LAY_S + side * 7, spar.along());
			b.box(c - 1, top, LAY_S + side * 6, c + 2, top, LAY_S + side * 6, pad);
		}
		b.box(c + 4, top - 1, LAY_S - 7, c + 4, top - 1, LAY_S + 7, spar.across());
		// The bar for his feet and the lever that was in his left hand.
		int back = over(low, 17, LAY_S);
		b.box(18, back - 1, LAY_S - 8, 18, back - 1, LAY_S + 8, spar.across());
		int front = over(low, -19, LAY_S + 8);
		b.box(-19, front - 1, LAY_S + 9, -19, front + 4, LAY_S + 9, spar.up());
		b.box(-19, front + 5, LAY_S + 8, -19, front + 5, LAY_S + 10, dark.across());
		hand = new int[] {-17, over(low, -17, LAY_S - 8) - 1, LAY_S - 7};
		// Whoever came to look at it left a stand and a box by his feet.
		int foot = over(low, 21, LAY_S + 12);
		b.set(21, foot, LAY_S + 12, Blk.of("lectern[facing=west]"));
		b.soft(21, foot - 1, LAY_S + 12, plank);
		foot = over(low, 21, LAY_S + 14);
		b.set(21, foot, LAY_S + 14, barrel);
		b.soft(21, foot - 1, LAY_S + 14, plank);
		stores.add(new Store(21, foot, LAY_S + 14, "subject"));
	}

	/** Beside the end of the rail a camera stands on three legs. It looks at the machine and there is a cloth over the back of it. */
	void camera() {
		int c = CAMERA[0], h = CAMERA[1], s = CAMERA[2];
		BlockState leg = Blk.of("spruce_fence"), box = Blk.of("dark_oak_planks"), cloth = Blk.of("black_wool");
		b.box(c - 1, 1, s - 1, c - 1, h - 1, s - 1, leg);
		b.box(c - 1, 1, s + 2, c - 1, h - 1, s + 2, leg);
		b.box(c + 2, 1, s, c + 2, h - 1, s, leg);
		b.box(c - 1, h, s - 1, c + 2, h, s + 2, spar.along());
		b.box(c - 1, h + 1, s, c + 1, h + 2, s + 1, box);
		b.box(c - 2, h + 1, s, c - 2, h + 2, s + 1, cloth);
		b.set(c - 2, h, s, cloth);
		b.set(c - 2, h, s + 1, cloth);
		b.set(c + 2, h + 1, s, Blk.of("black_concrete"));
		b.set(c + 2, h + 2, s, brass);
		b.set(c + 2, h + 1, s + 1, brass);
		b.set(c + 2, h + 2, s + 1, Blk.of("black_concrete"));
	}

	// how somebody gets about

	void ways() {
		steps();
		for (int at : LADDERS) {
			ladder(at);
		}
		grips();
		tips();
	}

	/** Steps on trestles from the sand up to the leading edge, with a mat at the top. */
	private void steps() {
		int s = STEPS_S, c = -25, h = over(MachineWings.LOW, -23, s) - 1;
		b.box(c, h, s - 1, c, h, s + 1, plank);
		for (int i = 1; h - i >= 0; i++) {
			int at = c - i, y = h - i + 1;
			if (y < 1) {
				break;
			}
			b.box(at, y, s - 1, at, y, s + 1, Blk.of("oak_stairs[facing=east]"));
			b.box(at, y - 1, s - 1, at, y - 1, s + 1, ash.along());
			if (i % 5 == 2) {
				for (int side = -1; side <= 1; side += 2) {
					b.box(at, 1, s + side, at, y - 2, s + side, ash.up());
				}
			}
		}
		b.set(c, h + 1, s + 1, rug);
	}

	/** Rungs up the side of an upright, from inside the lower wing to the top of the upper one, through a hatch in each skin. */
	private void ladder(int at) {
		int low = MachineWings.LOW, high = low + MachineWings.GAP, c = MachineWings.FRONT, side = at > 0 ? -1 : 1, s = at + side;
		BlockState rung = Blk.of("ladder[facing=" + (side > 0 ? "south" : "north") + "]");
		int from = MachineFrame.under(low, c, s) + 2, to = over(high, c, s);
		for (int h = from; h < to; h++) {
			b.set(c, h, s, rung);
		}
		// What the rungs are on has to be whole, and the shaft of the feather stops at the hatch.
		b.box(c, from, at, c, to - 1, at, spar.up());
		for (int foot : new int[] {low, high}) {
			for (int i = 1; i <= 2; i++) {
				b.clear(c, over(foot, c, s), s);
				b.clear(c, over(foot, c, s) + 1, s);
			}
		}
		b.clear(c, to, s);
		b.clear(c, to + 1, s);
	}

	/** The bar to hold on to runs along the front of the lower wing at the height of a chest. */
	private void grips() {
		for (int side = -1; side <= 1; side += 2) {
			for (int a = 13; a <= 49; a++) {
				int s = a * side;
				if (Math.abs(s - STEPS_S) <= 2 || s > LAY_S - 10 && s < LAY_S + 11) {
					continue;
				}
				int h = over(MachineWings.LOW, -20, s);
				b.set(-20, h + 1, s, p.grip().apply(Direction.Axis.Z));
				if (a % 6 == 1 || a == 49 || side > 0 && (a == 30 || a == 36)) {
					b.set(-20, h, s, p.grip().apply(Direction.Axis.Y));
				}
			}
		}
	}

	/** In the last hollow of each wing somebody kept their things. */
	private void tips() {
		for (int foot : new int[] {MachineWings.LOW, MachineWings.LOW + MachineWings.GAP}) {
			for (int side = -1; side <= 1; side += 2) {
				for (int a = 146; a > 120; a--) {
					int c = (int) Math.floor(MachineWings.shaft(a)) + 3, h = MachineFrame.under(foot, c, a * side) + 2;
					if (b.free(c, h, a * side) && b.free(c, h + 1, a * side) && b.free(c + 1, h, a * side)) {
						b.set(c, h, a * side, barrel);
						b.set(c + 1, h, a * side, lamp);
						stores.add(new Store(c, h, a * side, "tip"));
						break;
					}
				}
			}
		}
	}
}
