package com.civilcraft.fishing;

/**
 * What the site kitchens pay for fish, and the limits that keep it from printing coins. A fish is worth its list price for
 * its size. Each further fish of one species sold the same day is worth less. Each player can be paid only so much a day.
 */
public final class FishMarket {
	/**
	 * Coins an hour that a miner of the same level earns, as a curve: it rises fast at first and flattens, because better picks and
	 * fortune help less and less. The code holds no measure of mining income, so this is the reference the kitchens are tuned to.
	 */
	public static final double MINING_FLOOR = 2_500;
	public static final double MINING_RISE = 34_000;
	public static final double MINING_BEND = 22;
	/** Multiplies every list price. The one number to move when the economy needs nudging. */
	public static final double PRICE_SCALE = 8.8;
	/** After this many of one species in a day the price is halved. */
	public static final double SATURATION = 20;
	/** The most a player is paid in a day, in hours of the mining income at their level. */
	public static final double DAILY_HOURS = 6;
	/** Sales stop at this share of the daily limit so the last part is kept for orders. */
	public static final double SALES_SHARE = 0.8;

	private FishMarket() {
	}

	/** What an hour of mining earns at this level. */
	public static long miningPerHour(int level) {
		return Math.round(MINING_FLOOR + MINING_RISE * (1 - Math.exp(-Math.max(0, level) / MINING_BEND)));
	}

	public static long dailyLimit(int level) {
		return Math.round(miningPerHour(level) * DAILY_HOURS);
	}

	public static long salesLimit(int level) {
		return Math.round(dailyLimit(level) * SALES_SHARE);
	}

	/** The price of the next fish of a species when {@code soldToday} of it have gone already. */
	public static long price(Fish fish, Sizing.Size size, int soldToday) {
		double unit = fish.value * Sizing.valueFactor(size) * PRICE_SCALE;
		return Math.max(1, Math.round(unit / (1 + soldToday / SATURATION)));
	}

	/** The coins for {@code count} fish all worth {@code unit} when none of the species has been sold yet that day. */
	public static double revenue(double unit, double count) {
		return unit * SATURATION * Math.log(1 + count / SATURATION);
	}
}
