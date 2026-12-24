package com.civilcraft.mobs;

import java.util.List;
import net.minecraft.util.RandomSource;

/**
 * Picks a spawning mob's level from the place it spawns in and the file levels of the players near it. The place
 * gives a level and a band (a danger ring, or a copy's depth); the players pull the level toward theirs inside it.
 */
public final class SpawnLevel {
	/** A player near the spawn: their file level and how far away they stand. */
	public record Near(int level, double distance) {
	}

	/** Players further than this from a spawn do not count. Vanilla never spawns a mob further out than this. */
	public static final double RADIUS = 128;
	/** Players within this count in full; past it they count less, down to {@link #EDGE_WEIGHT} at the radius. */
	public static final double FULL_WEIGHT = 32;
	public static final double EDGE_WEIGHT = 0.25;
	/** Share of the strongest player in the target; the rest is the weighted average of everyone near. */
	public static final double TOP_SHARE = 0.6;
	/** How far the players move the level from the place's own: 0 ignores them, 1 uses them alone. */
	public static final double PULL = 0.75;
	/** Random spread either side of the picked level. */
	public static final int SPREAD = 2;
	public static final int MAX_LEVEL = 250;

	private SpawnLevel() {
	}

	/** The level the players near a spawn ask for, or NaN when nobody is near. */
	public static double target(List<Near> near) {
		double top = 0, weighted = 0, weights = 0;
		boolean any = false;
		for (Near player : near) {
			if (player.distance() > RADIUS) {
				continue;
			}
			any = true;
			double weight = weight(player.distance());
			top = Math.max(top, player.level());
			weighted += player.level() * weight;
			weights += weight;
		}
		if (!any) {
			return Double.NaN;
		}
		return TOP_SHARE * top + (1 - TOP_SHARE) * weighted / weights;
	}

	static double weight(double distance) {
		if (distance <= FULL_WEIGHT) {
			return 1;
		}
		double t = Math.min(1, (distance - FULL_WEIGHT) / (RADIUS - FULL_WEIGHT));
		return 1 - t * (1 - EDGE_WEIGHT);
	}

	/**
	 * The level a mob spawns at. {@code place} is the level the place alone would give, {@code min} and {@code max}
	 * the band the place allows and {@code target} what the players ask for (NaN for nobody). The result never
	 * leaves the band.
	 */
	public static int pick(double place, int min, int max, double target, RandomSource random) {
		double level = Double.isNaN(target) ? place : place + PULL * (target - place);
		int rolled = (int) Math.round(level) + random.nextInt(SPREAD * 2 + 1) - SPREAD;
		return Math.clamp(rolled, min, Math.max(min, max));
	}

	/** A mob in the open is at most this many levels above the players near it, before warp lifts it. */
	public static final int ABOVE = 5;
	/** Above 1 weights the extra levels low: most mobs are at the players' level or a level or two over it. */
	static final double LOW_WEIGHT = 2.0;
	/** The most levels full warp can add on top, at random. */
	public static final int LIFT_MAX = 10;

	/** How many levels over the players a mob is before warp, from 0 to {@link #ABOVE}, low numbers most likely. */
	public static int offset(RandomSource random) {
		return Math.min(ABOVE, (int) ((ABOVE + 1) * Math.pow(random.nextDouble(), LOW_WEIGHT)));
	}

	/** How many more levels warp adds: nothing at 0, up to {@link #LIFT_MAX} at 100, spread evenly below that. */
	public static int lift(double warp, RandomSource random) {
		return (int) Math.round(Math.clamp(warp, 0, 100) / 100 * LIFT_MAX * random.nextDouble());
	}

	/**
	 * The level of a mob spawning in the open: the players' level and 0 to {@link #ABOVE} more, weighted low, and whatever warp
	 * lifts it by. It never spawns under the players it spawns for. With nobody near ({@code target} NaN) the place decides.
	 */
	public static int open(double place, double target, double warp, RandomSource random) {
		if (Double.isNaN(target)) {
			return Math.clamp((int) Math.round(place) + random.nextInt(SPREAD * 2 + 1) - SPREAD + lift(warp, random), 1, MAX_LEVEL);
		}
		return Math.clamp((int) Math.round(Math.max(1, target)) + offset(random) + lift(warp, random), 1, MAX_LEVEL);
	}
}
