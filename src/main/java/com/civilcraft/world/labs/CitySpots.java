package com.civilcraft.world.labs;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.function.IntBinaryOperator;
import java.util.function.Predicate;

/**
 * Finds the ground for a lab city. Everywhere in its square it is asked how much of the land would have to move for the city to stand there,
 * on the land as the world's seed will make it, so nothing has to be made for it and it runs beside the server.
 */
final class CitySpots {
	/** Where a city could stand: its middle, how it is turned and what it costs. */
	record Spot(int x, int z, int turn, double cost) {
	}

	/** Blocks between two samples of the first look, and of the second at the best of them. */
	private static final int MESH = 32;
	private static final int FINE = 12;
	/** How many of the first look are looked at again. */
	private static final int SECOND = 16;
	/** Two spots for the same city are at least this far apart, so that what is in the way at one is not in the way at the next. */
	private static final int APART = 200;
	/** Land that has to move further than this on average is no land for a city. */
	static final double WORST = 9;
	/** The share of it that may lie under water. */
	private static final double WET = 0.12;

	private CitySpots() {
	}

	/**
	 * The best {@code most} spots with their middle between two corners, best first. {@code ground} is the top of the solid ground at a
	 * column, {@code sea} the height of the water and {@code open} says whether a middle may be there at all. The city's gate faces
	 * ({@code homeX}, {@code homeZ}).
	 */
	static List<Spot> find(CityPlan.City plan, IntBinaryOperator ground, int sea, int minX, int minZ, int maxX, int maxZ, int homeX, int homeZ, Predicate<int[]> open, int most) {
		int reach = (plan.to() - plan.from()) / 2 + CityLand.BLEND + MESH;
		int fromX = Math.floorDiv(minX - reach, MESH);
		int fromZ = Math.floorDiv(minZ - reach, MESH);
		int wide = Math.floorDiv(maxX + reach, MESH) - fromX + 2;
		int deep = Math.floorDiv(maxZ + reach, MESH) - fromZ + 2;
		int[] map = new int[wide * deep];
		for (int i = 0; i < map.length; i++) {
			map[i] = ground.applyAsInt((fromX + i / deep) * MESH, (fromZ + i % deep) * MESH);
		}
		IntBinaryOperator coarse = (x, z) -> map[Math.clamp(Math.floorDiv(x + MESH / 2, MESH) - fromX, 0, wide - 1) * deep + Math.clamp(Math.floorDiv(z + MESH / 2, MESH) - fromZ, 0, deep - 1)];
		List<Spot> first = new ArrayList<>();
		for (int x = minX; x <= maxX; x += MESH) {
			for (int z = minZ; z <= maxZ; z += MESH) {
				for (int axis = 0; axis < 2; axis++) {
					int turn = facing(axis, x, z, homeX, homeZ);
					double cost = cost(plan, coarse, sea, x, z, turn, MESH);
					if (cost < WORST * 1.5) {
						first.add(new Spot(x, z, turn, cost));
					}
				}
			}
		}
		first.sort(Comparator.comparingDouble(Spot::cost));
		List<Spot> second = new ArrayList<>();
		for (Spot spot : apart(first, SECOND, open)) {
			double cost = cost(plan, ground, sea, spot.x(), spot.z(), spot.turn(), FINE);
			if (cost < WORST) {
				second.add(new Spot(spot.x(), spot.z(), spot.turn(), cost));
			}
		}
		second.sort(Comparator.comparingDouble(Spot::cost));
		return apart(second, most, open);
	}

	/** The way round, of the two along an axis, that has the gate towards home. The gate is on the north side of a city that is not turned. */
	static int facing(int axis, int x, int z, int homeX, int homeZ) {
		return axis == 0 ? homeZ <= z ? 0 : 2 : homeX >= x ? 1 : 3;
	}

	/** The first {@code most} that are open and not close to one before them. */
	private static List<Spot> apart(List<Spot> spots, int most, Predicate<int[]> open) {
		List<Spot> kept = new ArrayList<>();
		for (Spot spot : spots) {
			if (kept.stream().noneMatch(other -> Math.hypot(other.x() - spot.x(), other.z() - spot.z()) < APART) && open.test(new int[] {spot.x(), spot.z()})) {
				kept.add(spot);
				if (kept.size() == most) {
					break;
				}
			}
		}
		return kept;
	}

	/** How far the ground has to move on average for a city to stand here, counting double what has to move far, or more than anybody would pay when it is sea. */
	static double cost(CityPlan.City plan, IntBinaryOperator ground, int sea, int x, int z, int turn, int mesh) {
		List<int[]> under = new ArrayList<>();
		List<int[]> places = new ArrayList<>();
		int[] least = new int[plan.terraces().size()];
		int wet = 0;
		int all = 0;
		for (int i = 0; i < plan.terraces().size(); i++) {
			CityPlan.Terrace terrace = plan.terraces().get(i);
			List<Integer> heights = new ArrayList<>();
			least[i] = Integer.MIN_VALUE / 2;
			for (int along = terrace.from() + mesh / 4; along <= terrace.to(); along += mesh) {
				for (int across = -CityPlan.HALF + mesh / 4; across <= CityPlan.HALF; across += mesh) {
					int[] at = CityPlan.turned(turn, across, along);
					int height = ground.applyAsInt(x + at[0], z + at[1]);
					all++;
					if (height < sea - 1) {
						wet++;
						least[i] = sea;
					}
					heights.add(height);
					places.add(new int[] {i, height});
				}
			}
			under.add(heights.stream().mapToInt(Integer::intValue).toArray());
		}
		if (wet > all * WET) {
			return Double.MAX_VALUE;
		}
		int[] levels = CityLand.levels(under, least);
		double sum = 0;
		for (int[] place : places) {
			double moved = Math.abs(place[1] - levels[place[0]]);
			sum += moved + moved * moved / 12;
		}
		// The land round it has to meet it within a short way.
		double round = 0;
		int looked = 0;
		int edge = CityLand.BLEND;
		for (int along = plan.from() - edge; along <= plan.to() + edge; along += mesh) {
			for (int side : new int[] {-1, 1}) {
				int[] at = CityPlan.turned(turn, side * (CityPlan.HALF + edge), along);
				double off = Math.abs(ground.applyAsInt(x + at[0], z + at[1]) - CityLand.level(plan, levels, along));
				round += off * off / 24;
				looked++;
			}
		}
		for (int across = -CityPlan.HALF; across <= CityPlan.HALF; across += mesh) {
			for (int along : new int[] {plan.from() - edge, plan.to() + edge}) {
				int[] at = CityPlan.turned(turn, across, along);
				double off = Math.abs(ground.applyAsInt(x + at[0], z + at[1]) - CityLand.level(plan, levels, along));
				round += off * off / 24;
				looked++;
			}
		}
		return sum / all + round / looked * 0.5;
	}
}
