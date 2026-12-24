package com.civilcraft.world.capitol;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The streets of the Capitol as lines that meet wherever they share a corner. Somebody who is shown the way is led along them: the arrow
 * stands on the next corner of the shortest way and not on the place itself, so nobody is sent through a building.
 */
public final class Streets {
	/** Within this many blocks of a street somebody counts as on it. */
	static final double ON_STREET = 10;
	/** A corner this close is already reached. */
	static final double REACHED = 4;
	/** With no more than this left to walk the arrow goes straight to the place. */
	static final double CLOSE = 12;

	/** The nearest point of any street to a position: the leg it is on, how far off it is and where it is. */
	private record Near(int leg, double off, Vec3 at) {
	}

	private final List<Vec3> corners = new ArrayList<>();
	private final List<int[]> legs = new ArrayList<>();

	public Streets(List<List<Vec3>> lines) {
		Map<Long, Integer> known = new HashMap<>();
		for (List<Vec3> line : lines) {
			int last = -1;
			for (Vec3 at : line) {
				int here = known.computeIfAbsent(BlockPos.asLong((int) Math.floor(at.x), 0, (int) Math.floor(at.z)), k -> {
					corners.add(at);
					return corners.size() - 1;
				});
				if (last >= 0 && last != here) {
					legs.add(new int[] {last, here});
				}
				last = here;
			}
		}
	}

	private @Nullable Near nearest(Vec3 to) {
		Near best = null;
		for (int i = 0; i < legs.size(); i++) {
			Vec3 a = corners.get(legs.get(i)[0]);
			Vec3 b = corners.get(legs.get(i)[1]);
			double dx = b.x - a.x;
			double dz = b.z - a.z;
			double t = Math.clamp(((to.x - a.x) * dx + (to.z - a.z) * dz) / (dx * dx + dz * dz), 0, 1);
			Vec3 at = a.add(t * dx, t * (b.y - a.y), t * dz);
			double off = flat(to, at);
			if (best == null || off < best.off) {
				best = new Near(i, off, at);
			}
		}
		return best;
	}

	private static double flat(Vec3 a, Vec3 b) {
		return Math.hypot(a.x - b.x, a.z - b.z);
	}

	/** How far a position is from the nearest street. */
	double off(Vec3 from) {
		Near near = nearest(from);
		return near == null ? Double.MAX_VALUE : near.off;
	}

	/** The corners between two points on the streets and then the second point. Null when no street joins them. */
	private @Nullable List<Vec3> walk(Near from, Near to) {
		if (from.leg == to.leg) {
			return List.of(to.at);
		}
		// The way is worked out backwards, so that every corner knows the next one.
		int n = corners.size();
		double[] left = new double[n];
		int[] next = new int[n];
		boolean[] done = new boolean[n];
		Arrays.fill(left, Double.MAX_VALUE);
		Arrays.fill(next, -1);
		for (int end : legs.get(to.leg)) {
			left[end] = flat(corners.get(end), to.at);
		}
		for (int round = 0; round < n; round++) {
			int here = -1;
			for (int i = 0; i < n; i++) {
				if (!done[i] && left[i] < Double.MAX_VALUE && (here < 0 || left[i] < left[here])) {
					here = i;
				}
			}
			if (here < 0) {
				break;
			}
			done[here] = true;
			for (int[] leg : legs) {
				int other = leg[0] == here ? leg[1] : leg[1] == here ? leg[0] : -1;
				if (other >= 0 && !done[other]) {
					double run = left[here] + flat(corners.get(here), corners.get(other));
					if (run < left[other]) {
						left[other] = run;
						next[other] = here;
					}
				}
			}
		}
		int[] ends = legs.get(from.leg);
		double first = left[ends[0]] == Double.MAX_VALUE ? Double.MAX_VALUE : left[ends[0]] + flat(from.at, corners.get(ends[0]));
		double second = left[ends[1]] == Double.MAX_VALUE ? Double.MAX_VALUE : left[ends[1]] + flat(from.at, corners.get(ends[1]));
		if (Math.min(first, second) == Double.MAX_VALUE) {
			return null;
		}
		List<Vec3> way = new ArrayList<>();
		for (int at = first <= second ? ends[0] : ends[1]; at >= 0; at = next[at]) {
			way.add(corners.get(at));
		}
		way.add(to.at);
		return way;
	}

	/** Where the arrow stands for somebody at {@code from} who wants to go to {@code to}. Without a street it is the place itself. */
	public Vec3 next(Vec3 from, Vec3 to) {
		Near me = nearest(from);
		if (me == null) {
			return to;
		}
		if (me.off > ON_STREET) {
			return flat(from, to) <= me.off ? to : me.at;
		}
		List<Vec3> way = walk(me, nearest(to));
		if (way == null || length(me.at, way) <= CLOSE) {
			return to;
		}
		double run = 0;
		Vec3 last = me.at;
		for (Vec3 corner : way.subList(0, way.size() - 1)) {
			run += flat(last, corner);
			last = corner;
			if (run > REACHED) {
				return corner;
			}
		}
		return to;
	}

	/** How many blocks there are to walk from one place to another, or -1 when no street joins them. */
	public double distance(Vec3 from, Vec3 to) {
		Near me = nearest(from);
		Near goal = nearest(to);
		List<Vec3> way = me == null || goal == null ? null : walk(me, goal);
		return way == null ? -1 : me.off + length(me.at, way) + goal.off;
	}

	private static double length(Vec3 from, List<Vec3> way) {
		double run = 0;
		for (Vec3 each : way) {
			run += flat(from, each);
			from = each;
		}
		return run;
	}
}
