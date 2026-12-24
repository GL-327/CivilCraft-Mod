package com.civilcraft.fishing;

/** The numbers behind shoals: how long they last, how many there are, how big and what a line in one gets. Plain maths. */
public final class ShoalRules {
	/** Horizontal reach of a shoal, in blocks, and how far above or below its centre a bobber still counts. */
	public static final double RADIUS = 6;
	public static final double HEIGHT = 4;
	public static final int MIN_LIFE_TICKS = 20 * 60 * 5;
	public static final int MAX_LIFE_TICKS = 20 * 60 * 9;
	/** The last stretch of its life a shoal thins out: bonuses shrink and it shows smaller. */
	public static final int FADE_TICKS = 20 * 45;
	public static final int MAX_NEAR_PLAYER = 2;
	public static final double NEAR = 128;
	public static final double SPAWN_MIN = 24;
	public static final double SPAWN_MAX = 80;
	/** Chance in each half minute that a player with room for one has one appear. */
	public static final double SPAWN_CHANCE = 0.35;
	/** Drift in blocks a second. */
	public static final double DRIFT = 0.25;
	public static final double SPEED_BONUS = 40;
	public static final double SIZE_BONUS = 0.1;
	public static final int MIN_WATER = 3;

	private ShoalRules() {
	}

	/** A life between the shortest and the longest for a roll of 0 to 1. */
	public static int lifetime(double roll) {
		return MIN_LIFE_TICKS + (int) Math.round((MAX_LIFE_TICKS - MIN_LIFE_TICKS) * Math.clamp(roll, 0, 1));
	}

	/** Whether another may appear near a player who has {@code nearby} already. */
	public static boolean mayAppear(int nearby, double roll) {
		return nearby < MAX_NEAR_PLAYER && roll < SPAWN_CHANCE;
	}

	public static boolean inside(double dx, double dy, double dz) {
		return dx * dx + dz * dz <= RADIUS * RADIUS && Math.abs(dy) <= HEIGHT;
	}

	/** How much of its bonus a shoal still has, 1 until the fade starts and 0 at the end. */
	public static double strength(long ticksLeft) {
		return ticksLeft <= 0 ? 0 : Math.min(1, (double) ticksLeft / FADE_TICKS);
	}

	public static double speedBonus(long ticksLeft) {
		return SPEED_BONUS * strength(ticksLeft);
	}

	public static double sizeBonus(long ticksLeft) {
		return SIZE_BONUS * strength(ticksLeft);
	}
}
