package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The high faces of F12: old dunes that the wind has cut off in front, down the beach from the big one and to both sides of the rail. Each
 * turns a wall in three terraces to the wind and slopes away behind it, and on the terraces are the nests the copy keeps its ore in. The
 * only easy way to them is through the air.
 */
final class FlightFaces {
	/** One of them: where the foot of its wall is, half its width, how high it is and which ores lie in its nests. */
	record Face(int c, int s, int half, int high, int from, int to) {
		double deep() {
			return high * 2.5;
		}
	}

	static final List<Face> ALL = List.of(new Face(486, -178, 64, 92, 0, 1), new Face(676, 226, 88, 126, 0, 2), new Face(846, -158, 62, 106, 1, 2), new Face(1022, 176, 84, 118, 1, 3), new Face(1236, -132, 66, 98, 2, 3),
		new Face(1430, 92, 60, 86, 2, 3));
	/** How high the terraces are, as a share of the whole, and how deep each is. */
	private static final double[] STEPS = {0.3, 0.55, 0.79};
	private static final int LEDGE = 8;
	/** Where the nests are: how far to the side of the middle, as a share of half the width, and on which terrace. */
	private static final double[][] NESTS = {{-0.5, 0}, {0.08, 1}, {0.46, 0}, {-0.2, 2}, {0.62, 1}};
	/** Half the width of a nest with its loose ends. */
	static final int NEST = 7;

	/** A nest: the middle of its floor in the machine's measure, and which ores it has. */
	record Nest(int c, int h, int s, int from, int to, long roll) {
	}

	private final long seed;
	private final FlightLand.Palette p;
	private final List<Nest> nests = new ArrayList<>();
	private final BlockState[] sticks;

	FlightFaces(long seed, FlightLand.Palette palette) {
		this.seed = seed;
		this.p = palette;
		this.sticks = new BlockState[] {b("stripped_spruce_log[axis=x]"), b("stripped_spruce_log[axis=z]"), b("stripped_oak_log[axis=x]"), b("stripped_oak_log[axis=z]"), b("spruce_slab"), b("oak_slab"), b("spruce_fence"), b("oak_fence")};
		for (Face face : ALL) {
			for (int i = 0; i < NESTS.length; i++) {
				int level = (int) NESTS[i][1], s = face.s + (int) Math.round(NESTS[i][0] * face.half), h = step(face, level);
				if (high(face, s + 0.5) > h + 8) {
					nests.add(new Nest((int) Math.round(line(face, s + 0.5)) + LEDGE * (level + 1) - 3, h, s, face.from, face.to, Noise.hash(seed + 90, face.c, i)));
				}
			}
		}
	}

	private static BlockState b(String id) {
		return com.civilcraft.world.copies.Blk.of(id);
	}

	List<Nest> nests() {
		return nests;
	}

	private static int step(Face face, int level) {
		return (int) Math.round(face.high * STEPS[level]);
	}

	/** Where the wall stands at a width. It is hollow towards the wind and catches it. */
	private double line(Face face, double s) {
		double v = (s - face.s) / face.half;
		return face.c - 34 * v * v + 6 * Noise.at(seed + 80, s, face.c, 30);
	}

	/** How high the wall is at a width. */
	private double high(Face face, double s) {
		double v = Math.abs(s - face.s) / face.half;
		return v >= 1 ? 0 : face.high * Math.pow(1 - Math.pow(v, 2.6), 0.8) * (1 + 0.07 * Noise.at(seed + 81, s, face.c, 40));
	}

	/** How far a spot is from the nearest of them. */
	double near(double c, double s) {
		double best = Double.MAX_VALUE;
		for (Face face : ALL) {
			double dc = Math.max(face.c - 30 - c, c - face.c - face.deep()), ds = Math.abs(s - face.s) - face.half;
			best = Math.min(best, Math.max(dc, ds));
		}
		return best;
	}

	/** The top of the one that stands here, in blocks over the flat sand, or nought. */
	int top(int c, int s) {
		int best = 0;
		for (Face face : ALL) {
			if (c > face.c - 48 && c < face.c + face.deep() * 1.2 + 8 && Math.abs(s - face.s) <= face.half) {
				best = Math.max(best, top(face, c + 0.5, s + 0.5));
			}
		}
		return best;
	}

	private int top(Face face, double c, double s) {
		double in = c - line(face, s), high = high(face, s), deep = face.deep() * Math.sqrt(high / face.high) * (1 + 0.12 * Noise.at(seed + 88, s, face.c, 34));
		if (high < 1 || in > deep) {
			return 0;
		}
		if (in < 0) {
			// What has come off the wall lies at its foot.
			return (int) Math.max(0, Math.min(high * 0.3, 9 + 3 * Noise.at(seed + 82, c, s, 14)) * (1 + in / 17));
		}
		double back = high * Math.pow(1 - in / deep, 1.12) * (1 + 0.05 * Noise.at(seed + 89, c, s, 24)) + 1.3 * ridge(c, s) * Noise.step(30, 60, in);
		for (int level = 0; level < STEPS.length; level++) {
			if (in < LEDGE * (level + 1) + ragged(face, s, level) && high > step(face, level) + 3) {
				return step(face, level);
			}
		}
		return (int) Math.round(back);
	}

	/** The comb on its back runs the way it does everywhere. */
	private static double ridge(double c, double s) {
		double f = FlightDune.part(c, Math.abs(s), FlightDune.BARB * 2);
		return f < 0.7 ? f / 0.7 : (1 - f) / 0.3;
	}

	/** How much the edge of a terrace wanders. */
	private double ragged(Face face, double s, int level) {
		return 1.6 * Noise.at(seed + 83 + level, s, face.c, 9) + 1.2 * Math.abs(Math.sin(s / 2.7 + level));
	}

	/** Whether the wall has a block here: the wind has cut under each terrace and left ribs that stand up like barbs. */
	private boolean cut(Face face, double s, double in, int h) {
		if (in < 0 || in > 6) {
			return false;
		}
		int foot = 0, next = step(face, 0);
		double rib = 1.4 * Math.abs(Math.sin(s / 2.7)) + Math.max(0, 1.6 * Noise.at(seed + 84, s, h, 11));
		double t = (h - foot) / (double) next, under = t > 0.12 && t < 0.72 ? 2.6 * Math.sin(Math.PI * (t - 0.12) / 0.6) : 0;
		return h < next && in < rib + under;
	}

	void lay(Column c, int lc, int ls, int base) {
		for (Face face : ALL) {
			if (lc < face.c - 48 || lc > face.c + face.deep() * 1.2 + 8 || Math.abs(ls - face.s) > face.half) {
				continue;
			}
			double mc = lc + 0.5, ms = ls + 0.5, in = mc - line(face, ms);
			int top = top(face, mc, ms);
			for (int h = 1; h <= top; h++) {
				if (!cut(face, ms, in, h)) {
					c.set(base + h, in >= 0 && in < 34 && top - h > 1 ? wall(face, lc, ls, h) : in > 34 && top - h > 4 ? p.pan() : skin(lc, ls, h));
				}
			}
		}
		for (Nest nest : nests) {
			if (Math.abs(lc - nest.c) <= NEST && Math.abs(ls - nest.s) <= NEST) {
				nest(c, nest, lc - nest.c, ls - nest.s, base);
			}
		}
	}

	/** The beds of the wall, bent a little and leaning, with thin pale and dark ones between the thick. */
	private BlockState wall(Face face, int lc, int ls, int h) {
		int bent = 2 * h + (int) (5 * Noise.at(seed + 85, ls, face.c, 46)) + (int) ((ls - face.s) * 0.35), row = Math.floorMod(bent, 19);
		return row < 2 ? p.shaft() : row == 9 || row == 10 && Noise.at(seed + 86, ls, h, 7) > 0 ? p.black() : p.pan();
	}

	private BlockState skin(int lc, int ls, int h) {
		double f = FlightDune.part(lc, Math.abs(ls), FlightDune.BARB);
		return f < 0.1 && Noise.at(seed + 87, lc, ls, 15) > -0.2 ? p.black() : f > 0.5 && f < 0.6 ? p.shaft() : p.sand();
	}

	/** Sticks laid round and round, cloth inside and the ore in it like eggs. */
	private void nest(Column c, Nest nest, int dc, int ds, int base) {
		double far = Math.hypot(dc, ds);
		int y = base + nest.h;
		double turn = Math.atan2(ds, dc);
		boolean along = Math.abs(Math.sin(turn)) > 0.7;
		for (int h = 0; h <= 4; h++) {
			double inner = 1.6 + 0.85 * h, outer = 4.1 + 0.62 * h;
			double roll = Noise.unit(Noise.hash(nest.roll + h * 31, dc, ds));
			if (far > outer + 0.4 && far < outer + 2.6 && roll < 0.1 && h > 0) {
				c.set(y + h, sticks[(along ? 1 : 0) + (roll < 0.05 ? 2 : 0)]);
			} else if (far <= outer + 0.4 && far > inner) {
				c.set(y + h, h == 4 ? roll < 0.45 ? sticks[4 + (int) (roll * 8)] : c.get(y + h) : sticks[(along ? 1 : 0) + (roll < 0.4 ? 2 : 0)]);
			} else if (far <= inner && h < 2) {
				c.set(y + h, h == 0 || far > 2.4 && roll < 0.7 ? roll < 0.5 ? p.machine().vane() : p.machine().covert() : c.get(y + h));
			}
		}
		// The eggs: four or five of them, each a lump of ore.
		for (int i = 0; i < 5; i++) {
			double a = i * 1.257 + Noise.unit(Noise.mix(nest.roll + i)) * 0.7, r = i == 4 ? 0 : 1.6;
			if ((int) Math.round(r * Math.cos(a)) == dc && (int) Math.round(r * Math.sin(a)) == ds) {
				int kind = nest.from + (int) (Noise.unit(Noise.mix(nest.roll + 7 + i)) * (nest.to - nest.from + 1));
				c.set(y + 1, p.ore().apply(kind));
				if (i == 4) {
					c.set(y + 2, p.ore().apply(nest.to));
				}
			}
		}
	}

	/** Where the nests are in the world, for whoever wants to be told. */
	List<BlockPos> nests(FlightLand land) {
		return nests.stream().map(nest -> land.at(nest.c, nest.h + 1, nest.s)).toList();
	}
}
