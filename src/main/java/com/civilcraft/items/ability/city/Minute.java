package com.civilcraft.items.ability.city;

/** How a minute fits into three seconds: slowly at first, very fast in the middle and slowly to a stop. Nothing here knows the game. */
final class Minute {
	/** Ticks a minute has. */
	static final int LONG = 1200;
	/** Ticks it takes here. The block's own ticks go on as well, so it gets that many fewer from the cog. */
	static final int SHORT = 60;
	/** Turns the cog makes meanwhile. */
	private static final double TURNS = 7;

	private Minute() {
	}

	/** How much of the minute has passed after so many ticks, from 0 to 1. */
	static double passed(int ticks) {
		double k = Math.clamp(ticks / (double) SHORT, 0, 1);
		return k * k * (3 - 2 * k);
	}

	/** The ticks the block gets on top of its own in one tick. */
	static int extra(int age) {
		return upTo(age + 1) - upTo(age);
	}

	private static int upTo(int ticks) {
		return (int) Math.round(passed(ticks) * (LONG - SHORT));
	}

	/** The turn of the cog in degrees. */
	static double turn(int ticks) {
		return passed(ticks) * TURNS * 360;
	}

	/** Whether a plant gets its next chance to grow now. There are {@code chances} of them, spread over the minute. */
	static boolean grows(int age, int chances) {
		return (int) (passed(age + 1) * chances) > (int) (passed(age) * chances);
	}
}
