package com.civilcraft.mobs;

import com.civilcraft.world.warp.Warp;
import net.minecraft.util.RandomSource;

/**
 * How likely a wild mob is to be tiered, and how high. Away from warp it is a low flat chance of a low tier. Warp raises both the
 * chance and the highest tier allowed, to the top tier at full warp. The three tiers above {@link MobTiers#BASE_MAX} only come at
 * warp {@link Warp#BEYOND} and over.
 */
public final class TierOdds {
	/** The chance of any tier away from warp. */
	public static final double FLAT_CHANCE = 0.04;
	/** The chance of any tier at full warp. */
	public static final double FULL_CHANCE = 0.6;
	/** The highest tier away from warp. */
	public static final int FLAT_MAX = 2;
	/** Chance that a tiered mob climbs one more tier, checked at each step: lower away from warp, higher at full warp. */
	static final double CLIMB_FLAT = 0.3;
	static final double CLIMB_FULL = 0.65;

	private TierOdds() {
	}

	/** The chance a wild mob has any tier at all at this warp, before seasons and events add to it. */
	public static double chance(double warp) {
		return FLAT_CHANCE + (FULL_CHANCE - FLAT_CHANCE) * Math.pow(share(warp), 1.3);
	}

	/** The highest tier at this warp: {@link #FLAT_MAX} away from warp, {@link MobTiers#BASE_MAX} just under warp 75, then one more tier for each third of what is left. */
	public static int ceiling(double warp) {
		if (warp >= Warp.BEYOND) {
			double beyond = (Math.min(warp, Warp.MAX) - Warp.BEYOND) / (Warp.MAX - Warp.BEYOND);
			return Math.min(MobTiers.MAX, MobTiers.BASE_MAX + 1 + (int) (beyond * (MobTiers.MAX - MobTiers.BASE_MAX - 1 + 0.999)));
		}
		return FLAT_MAX + (int) Math.round((MobTiers.BASE_MAX - FLAT_MAX) * Math.max(0, warp) / Warp.BEYOND);
	}

	static double climb(double warp) {
		return CLIMB_FLAT + (CLIMB_FULL - CLIMB_FLAT) * share(warp);
	}

	/**
	 * 0 for an ordinary mob. {@code cap} lowers the ceiling, e.g. 1 for spawner and raid mobs; {@code bonus} is what seasons and
	 * events add to the chance. {@code capitol} is true inside the Capitol Lands, which never roll a tier.
	 */
	public static int roll(double warp, int cap, boolean capitol, double bonus, RandomSource random) {
		int ceiling = Math.min(ceiling(warp), cap);
		if (capitol || ceiling <= 0 || random.nextDouble() >= chance(warp) + bonus) {
			return 0;
		}
		int tier = 1;
		while (tier < ceiling && random.nextDouble() < climb(warp)) {
			tier++;
		}
		return tier;
	}

	private static double share(double warp) {
		return Math.clamp(warp / Warp.MAX, 0, 1);
	}
}
