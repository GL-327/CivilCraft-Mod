package com.civilcraft.fishing;

/** How much harder a hooked creature fights, and pays, the further its angler is above the level it first turns up at. */
public final class FightScale {
	public static final double HP_PER_LEVEL = 0.04;
	public static final double HP_CAP = 3;
	public static final double DAMAGE_PER_LEVEL = 0.02;
	public static final double DAMAGE_CAP = 2;
	public static final double REWARD_PER_LEVEL = 0.03;
	public static final double REWARD_CAP = 2.5;

	private FightScale() {
	}

	private static int above(int fishingLevel, int creatureLevel) {
		return Math.max(0, fishingLevel - creatureLevel);
	}

	public static double hp(int fishingLevel, int creatureLevel) {
		return Math.min(HP_CAP, 1 + HP_PER_LEVEL * above(fishingLevel, creatureLevel));
	}

	public static double damage(int fishingLevel, int creatureLevel) {
		return Math.min(DAMAGE_CAP, 1 + DAMAGE_PER_LEVEL * above(fishingLevel, creatureLevel));
	}

	/** The multiplier on its Fishing XP and on the chance of each drop. */
	public static double reward(int fishingLevel, int creatureLevel) {
		return Math.min(REWARD_CAP, 1 + REWARD_PER_LEVEL * above(fishingLevel, creatureLevel));
	}
}
