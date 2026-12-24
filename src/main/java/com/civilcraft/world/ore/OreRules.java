package com.civilcraft.world.ore;

/** The plain arithmetic of where the ores are and what they give. No world, so tests can run it. */
public final class OreRules {
	private OreRules() {
	}

	/** Distance in blocks from spawn and closeness percent at each knot; closeness is linear between them and stays at the last value beyond. */
	private static final double[][] CLOSENESS = {{0, 100}, {400, 96}, {1_500, 88}, {3_000, 74}, {6_000, 52}, {12_000, 43}, {25_000, 30},
		{40_000, 18}, {60_000, 8}};

	/** A world border further out than this is the vanilla one nobody set, and closeness keeps to its fixed distances. */
	static final double UNSET_BORDER = 1_000_000;
	/** Where the first ring ends: inside it closeness never depends on the border. */
	private static final double INNER = 400;

	/** How near spawn a spot is, in percent: 100 at spawn, falling with distance. Only the ores read it. */
	public static int closeness(double distance) {
		double[] last = CLOSENESS[CLOSENESS.length - 1];
		if (distance >= last[0]) {
			return (int) last[1];
		}
		for (int i = 1; i < CLOSENESS.length; i++) {
			if (distance < CLOSENESS[i][0]) {
				double t = (Math.max(distance, 0) - CLOSENESS[i - 1][0]) / (CLOSENESS[i][0] - CLOSENESS[i - 1][0]);
				return (int) Math.round(CLOSENESS[i - 1][1] + t * (CLOSENESS[i][1] - CLOSENESS[i - 1][1]));
			}
		}
		return (int) last[1];
	}

	/** Closeness when the world has a border: it falls the same way, stretched or squeezed to reach its lowest at the border. */
	public static int closeness(double distance, double borderRadius) {
		double reach = CLOSENESS[CLOSENESS.length - 1][0];
		if (borderRadius >= UNSET_BORDER || borderRadius <= INNER || distance <= INNER) {
			return closeness(distance);
		}
		double part = Math.min(1, (distance - INNER) / (borderRadius - INNER));
		return closeness(INNER + part * (reach - INNER));
	}

	/**
	 * How much of its full vein count an ore gets at a closeness, from 1 down to its near share. It never rises as closeness rises:
	 * the faithful land near the Capitol is the poorest and the worn copies are the richest.
	 */
	public static double share(VoidOre ore, double closeness) {
		if (closeness <= ore.fullBelow) {
			return 1;
		}
		if (closeness >= ore.goneAbove) {
			return ore.nearShare;
		}
		double t = (closeness - ore.fullBelow) / (ore.goneAbove - ore.fullBelow);
		return 1 + (ore.nearShare - 1) * t;
	}

	/** Veins to try in one chunk. {@code roll} is a random number from 0 to 1 that decides the fraction. */
	public static int veins(VoidOre ore, double closeness, double roll) {
		double expected = ore.veins * share(ore, closeness);
		int whole = (int) expected;
		return roll < expected - whole ? whole + 1 : whole;
	}

	/** The lowest and highest block an ore may sit at in a world that goes from {@code worldMin} to {@code worldMax}. */
	public static int[] band(VoidOre ore, int worldMin, int worldMax) {
		return new int[] {Math.max(ore.minY, worldMin + 1), Math.min(ore.maxY, worldMax - 2)};
	}

	/** How many pieces one block gives. {@code roll} is from 0 to 1. */
	public static int drop(VoidOre ore, double roll) {
		return ore.dropMin + (int) Math.floor(roll * (ore.dropMax - ore.dropMin + 1));
	}

	/** Whether a tool of this tier can cut an ore that needs {@code needed}. */
	public static boolean canCut(int toolTier, int needed) {
		return toolTier >= needed;
	}
}
