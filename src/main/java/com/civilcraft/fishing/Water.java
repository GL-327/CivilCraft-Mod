package com.civilcraft.fishing;

/** Where and when a line is in the water. Plain values, so the catch tables can be worked out without a world. */
public final class Water {
	private Water() {
	}

	/** What kind of water the bobber floats on. */
	public enum Habitat {
		RIVER("River"), SEA("Shallow sea"), DEEP_SEA("Deep sea"), WARM_SEA("Warm sea"), FROZEN("Frozen water"), SWAMP("Swamp"), JUNGLE("Jungle"), CAVE("Cave pool");

		public final String label;

		Habitat(String label) {
			this.label = label;
		}
	}

	/** The part of the day. Dawn and dusk are the two hours either side of the sun crossing the horizon. */
	public enum Hour {
		DAWN, DAY, DUSK, NIGHT;

		/** The part of the day at this game time. 0 is sunrise, 6000 noon, 12000 sunset and 18000 midnight. */
		public static Hour of(long clockTime) {
			long t = Math.floorMod(clockTime, 24_000L);
			if (t >= 22_500 || t < 1_000) {
				return DAWN;
			}
			if (t < 11_000) {
				return DAY;
			}
			return t < 13_500 ? DUSK : NIGHT;
		}
	}

	public enum Sky {
		CLEAR, RAIN, STORM;

		public static Sky of(boolean raining, boolean thundering) {
			return thundering ? STORM : raining ? RAIN : CLEAR;
		}

		/** Whether this weather is at least as wet as {@code other}. */
		public boolean atLeast(Sky other) {
			return ordinal() >= other.ordinal();
		}
	}

	/**
	 * Everything the table looks at. {@code depth} is blocks of water under the bobber, {@code warp} is 0 to 100, {@code copy} is
	 * the copy's number or 0 in the server world, and {@code level} is the angler's Fishing level.
	 */
	public record Spot(Habitat habitat, int depth, Hour hour, Sky sky, int warp, int copy, int level, boolean shoal) {
	}
}
