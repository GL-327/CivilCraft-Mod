package com.civilcraft.world.labs;

import com.civilcraft.world.copies.land.Noise;
import java.util.Arrays;
import java.util.List;

/**
 * The shape of a lab city's ground, worked out from its plan and the land it stands on: one level for each terrace, an even slope between
 * two of them and past the last lot a bend back into the land as it was. Every place is given as {@code across} the avenue and {@code along}
 * it, counted from the city's middle before the whole of it is turned.
 */
final class CityLand {
	/** How far past the city the land is bent to meet it. */
	static final int BLEND = 26;
	/** The most two neighbouring terraces differ by. The avenue climbs that in half steps over the slope between them. */
	static final int CLIMB = 4;
	/** What it costs to put a terrace a block under the water next to it, against moving a block of ground by one. */
	private static final double DROWNED = 25;
	/** How far the bank round the city wanders, and what makes it. */
	private static final double WANDER = 11;
	private static final long BANK = 0x7BA2L;

	private CityLand() {
	}

	/**
	 * The level of each terrace: the ones that move the least ground, with no two neighbours further apart than {@link #CLIMB}.
	 * {@code heights} has the ground under each terrace and {@code least} the lowest dry level of each.
	 */
	static int[] levels(List<int[]> heights, int[] least) {
		int low = Integer.MAX_VALUE;
		int high = Integer.MIN_VALUE;
		for (int i = 0; i < heights.size(); i++) {
			int[] sorted = heights.get(i).clone();
			Arrays.sort(sorted);
			if (sorted.length > 0) {
				low = Math.min(low, sorted[sorted.length / 10]);
				high = Math.max(high, Math.max(sorted[sorted.length * 9 / 10], least[i]));
			}
		}
		if (low > high) {
			return new int[heights.size()];
		}
		int span = high - low + 1;
		double[][] cost = new double[heights.size()][span];
		int[][] from = new int[heights.size()][span];
		for (int i = 0; i < heights.size(); i++) {
			for (int l = 0; l < span; l++) {
				double sum = 0;
				for (int height : heights.get(i)) {
					sum += Math.abs(height - low - l);
				}
				cost[i][l] = sum / Math.max(1, heights.get(i).length) + DROWNED * Math.max(0, least[i] - low - l);
				if (i > 0) {
					int best = Math.max(0, l - CLIMB);
					for (int k = best; k <= Math.min(span - 1, l + CLIMB); k++) {
						best = cost[i - 1][k] < cost[i - 1][best] ? k : best;
					}
					from[i][l] = best;
					cost[i][l] += cost[i - 1][best];
				}
			}
		}
		int[] levels = new int[heights.size()];
		int at = 0;
		for (int l = 1; l < span; l++) {
			at = cost[heights.size() - 1][l] < cost[heights.size() - 1][at] ? l : at;
		}
		for (int i = heights.size() - 1; i >= 0; i--) {
			levels[i] = low + at;
			at = from[i][at];
		}
		return levels;
	}

	/** Which terrace a row belongs to. A slope goes with the one before it. */
	static int terrace(CityPlan.City plan, int along) {
		int at = 0;
		while (at < plan.terraces().size() - 1 && along >= plan.terraces().get(at + 1).from()) {
			at++;
		}
		return at;
	}

	static boolean slope(CityPlan.City plan, int along) {
		return along > plan.terraces().get(terrace(plan, along)).to() && along < plan.terraces().getLast().from();
	}

	/** How high the city's ground is in a row. Between two terraces it climbs evenly. */
	static double level(CityPlan.City plan, int[] levels, int along) {
		int at = terrace(plan, along);
		if (!slope(plan, along)) {
			return levels[at];
		}
		int start = plan.terraces().get(at).to();
		return levels[at] + (levels[at + 1] - levels[at]) * (double) (along - start) / (plan.terraces().get(at + 1).from() - start);
	}

	/** How far outside the city a place is. Nought inside. */
	static double out(CityPlan.City plan, int across, int along) {
		return Math.hypot(Math.max(0, Math.abs(across) - CityPlan.HALF), Math.max(0, Math.max(plan.from() - along, along - plan.to())));
	}

	/** The top block of the ground once the city stands, where the land was {@code was} before. */
	static int target(CityPlan.City plan, int[] levels, int across, int along, int was) {
		double edge = level(plan, levels, along);
		double out = Math.min(BLEND, out(plan, across, along));
		// The bank wanders in and out between its two ends, so it looks like land and not like steps round a box.
		double part = Math.clamp((out + WANDER * Math.min(out, BLEND - out) / (BLEND / 2.0) * Noise.layers(BANK, across, along, 21, 2)) / BLEND, 0, 1);
		return (int) Math.round(edge + (was - edge) * part * part * (3 - 2 * part));
	}
}
