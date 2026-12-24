package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Rigging;
import com.civilcraft.world.copies.land.Column;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A drawing board for one big thing made of thin parts: struts, ribs, skins and wire. Every part is worked out from sums and drawn on it
 * once, in the thing's own measure, and after that a column of the world is read off it. {@code c} runs from its nose to its tail,
 * {@code h} up from the ground and {@code s} from its right hand to its left.
 */
final class MachineBoard {
	/** Timber that lies along each of the three ways. */
	record Wood(BlockState along, BlockState up, BlockState across) {
		static Wood of(String log) {
			return new Wood(Blk.of(log + "[axis=x]"), Blk.of(log + "[axis=y]"), Blk.of(log + "[axis=z]"));
		}

		BlockState way(Direction.Axis axis) {
			return axis == Direction.Axis.X ? along : axis == Direction.Axis.Y ? up : across;
		}
	}

	final int c0, h0, s0, sizeC, sizeH, sizeS;
	private final short[] cells;
	private final List<BlockState> states = new ArrayList<>();
	private final Map<BlockState, Short> ids = new IdentityHashMap<>();
	private static final BlockState AIR = Blk.of("air");

	MachineBoard(int c0, int c1, int h0, int h1, int s0, int s1) {
		this.c0 = c0;
		this.h0 = h0;
		this.s0 = s0;
		this.sizeC = c1 - c0 + 1;
		this.sizeH = h1 - h0 + 1;
		this.sizeS = s1 - s0 + 1;
		this.cells = new short[sizeC * sizeH * sizeS];
		states.add(null);
	}

	private int at(int c, int h, int s) {
		int i = c - c0, j = h - h0, k = s - s0;
		return i < 0 || j < 0 || k < 0 || i >= sizeC || j >= sizeH || k >= sizeS ? -1 : (i * sizeS + k) * sizeH + j;
	}

	void set(int c, int h, int s, BlockState state) {
		int at = at(c, h, s);
		if (at < 0) {
			return;
		}
		Short id = ids.get(state);
		if (id == null) {
			id = (short) states.size();
			states.add(state);
			ids.put(state, id);
		}
		cells[at] = id;
	}

	/** Takes away what was drawn. */
	void clear(int c, int h, int s) {
		int at = at(c, h, s);
		if (at >= 0) {
			cells[at] = 0;
		}
	}

	/** What is drawn there, or air. */
	BlockState get(int c, int h, int s) {
		int at = at(c, h, s);
		return at < 0 || cells[at] == 0 ? AIR : states.get(cells[at]);
	}

	boolean free(int c, int h, int s) {
		int at = at(c, h, s);
		return at < 0 || cells[at] == 0;
	}

	/** Only where nothing is yet. */
	void soft(int c, int h, int s, BlockState state) {
		if (free(c, h, s)) {
			set(c, h, s, state);
		}
	}

	void box(int ca, int ha, int sa, int cb, int hb, int sb, BlockState state) {
		for (int c = Math.min(ca, cb); c <= Math.max(ca, cb); c++) {
			for (int h = Math.min(ha, hb); h <= Math.max(ha, hb); h++) {
				for (int s = Math.min(sa, sb); s <= Math.max(sa, sb); s++) {
					set(c, h, s, state);
				}
			}
		}
	}

	void hole(int ca, int ha, int sa, int cb, int hb, int sb) {
		for (int c = Math.min(ca, cb); c <= Math.max(ca, cb); c++) {
			for (int h = Math.min(ha, hb); h <= Math.max(ha, hb); h++) {
				for (int s = Math.min(sa, sb); s <= Math.max(sa, sb); s++) {
					clear(c, h, s);
				}
			}
		}
	}

	/** A round bar, or a pipe when {@code inner} is more than nought, along one axis. The two middles are across it. */
	void round(Direction.Axis axis, double a, double b, double from, double to, double outer, double inner, BlockState state) {
		int r = (int) Math.ceil(outer);
		for (int i = (int) Math.floor(from); i <= (int) Math.floor(to); i++) {
			for (int p = (int) Math.floor(a) - r; p <= (int) Math.floor(a) + r; p++) {
				for (int q = (int) Math.floor(b) - r; q <= (int) Math.floor(b) + r; q++) {
					double far = Math.hypot(p + 0.5 - a, q + 0.5 - b);
					if (far > outer || far < inner) {
						continue;
					}
					switch (axis) {
						case X -> set(i, p, q, state);
						case Y -> set(p, i, q, state);
						default -> set(p, q, i, state);
					}
				}
			}
		}
	}

	/**
	 * A timber from one point to another, {@code wide} level and {@code thick} upright, each block of it lying the way it mostly runs. An
	 * upright one is {@code wide} from nose to tail and {@code thick} across.
	 */
	void beam(double ca, double ha, double sa, double cb, double hb, double sb, int wide, int thick, Wood wood) {
		double dc = cb - ca, dh = hb - ha, ds = sb - sa, most = Math.max(Math.abs(dc), Math.max(Math.abs(dh), Math.abs(ds)));
		int n = (int) Math.ceil(most * 1.5);
		Direction.Axis axis = Math.abs(dh) >= Math.abs(dc) && Math.abs(dh) >= Math.abs(ds) ? Direction.Axis.Y : Math.abs(dc) >= Math.abs(ds) ? Direction.Axis.X : Direction.Axis.Z;
		BlockState state = wood.way(axis);
		for (int i = 0; i <= n; i++) {
			double t = i / (double) Math.max(1, n), c = ca + dc * t, h = ha + dh * t, s = sa + ds * t;
			for (int p = 0; p < wide; p++) {
				for (int q = 0; q < thick; q++) {
					double a = p - (wide - 1) / 2.0, b = q - (thick - 1) / 2.0;
					switch (axis) {
						case X -> set((int) Math.floor(c), (int) Math.floor(h + b), (int) Math.floor(s + a), state);
						case Y -> set((int) Math.floor(c + a), (int) Math.floor(h), (int) Math.floor(s + b), state);
						default -> set((int) Math.floor(c + a), (int) Math.floor(h + b), (int) Math.floor(s), state);
					}
				}
			}
		}
	}

	/**
	 * A tight line that leaves a place at half a right angle and goes on until it meets something, one block after another and each of them
	 * corner to corner. {@code dc}, {@code dh} and {@code ds} are the step, each -1, 0 or 1. Returns how many blocks it is long, or nought
	 * and nothing drawn when it meets nothing within {@code most}.
	 */
	int taut(int c, int h, int s, int dc, int dh, int ds, int most, Function<Rigging.Way, BlockState> line) {
		int n = 0;
		while (n < most && free(c + dc * n, h + dh * n, s + ds * n) && h + dh * n > h0) {
			n++;
		}
		if (n == 0 || n == most) {
			return 0;
		}
		BlockState state = line.apply(Rigging.Way.of(dc, dh, ds));
		for (int i = 0; i < n; i++) {
			set(c + dc * i, h + dh * i, s + ds * i, state);
		}
		return n;
	}

	/** Once it is drawn: what every block of it becomes in the world, where its nose may point another way than on the board. */
	void turn(java.util.function.UnaryOperator<BlockState> turned) {
		for (int i = 1; i < states.size(); i++) {
			states.set(i, turned.apply(states.get(i)));
		}
		ids.clear();
	}

	/** How often its shadow falls on each spot of flat ground: {@code reach} blocks to its left for every block of height. */
	java.util.BitSet shadow(double reach, java.util.function.Predicate<BlockState> not) {
		int wide = sizeS + (int) Math.ceil((h0 + sizeH) * reach) + 1;
		java.util.BitSet dark = new java.util.BitSet(sizeC * wide);
		for (int i = 0; i < sizeC; i++) {
			for (int k = 0; k < sizeS; k++) {
				for (int j = 0; j < sizeH; j++) {
					short id = cells[(i * sizeS + k) * sizeH + j];
					if (id != 0 && !not.test(states.get(id))) {
						int h = h0 + j - 1;
						dark.set(i * wide + Math.clamp(k + (int) (h * reach), 0, wide - 1), i * wide + Math.clamp(k + (int) Math.ceil((h + 1) * reach) + 1, 1, wide));
					}
				}
			}
		}
		return dark;
	}

	/** Reads one column off the board into the world. */
	void lay(Column into, int c, int s, int base) {
		int from = at(c, h0, s);
		if (from < 0) {
			return;
		}
		for (int j = 0; j < sizeH; j++) {
			short id = cells[from + j];
			if (id != 0) {
				into.set(base + h0 + j, states.get(id));
			}
		}
	}

	/** How many blocks are drawn. */
	int count() {
		int n = 0;
		for (short id : cells) {
			n += id != 0 ? 1 : 0;
		}
		return n;
	}
}
