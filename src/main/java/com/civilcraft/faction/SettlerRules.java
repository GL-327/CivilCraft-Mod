package com.civilcraft.faction;

/**
 * What a settler pays and charges against the store, and how much a settler will pay out in a day. A settler pays more than
 * the store for what you sell and charges less for what you buy, and the gap widens with every tier of the settlement.
 */
public final class SettlerRules {
	/** Percent over the store's price that a settler pays, for each tier. */
	public static final int PAY_PER_TIER = 5;
	/** Percent under the store's price that a settler charges, for each tier. */
	public static final int DISCOUNT_PER_TIER = 3;
	/** Coins a settler of a Camp will pay a player in one day. Each tier adds as much again. */
	public static final long DAILY_PER_TIER = 20_000;

	private SettlerRules() {
	}

	/** What a settler pays for one item the store would pay {@code store} for. */
	public static long pays(long store, int tier) {
		return store <= 0 ? 0 : Math.max(store, Math.floorDiv(store * (100 + (long) PAY_PER_TIER * tier), 100));
	}

	/**
	 * What a settler asks for one item the store charges {@code store} for. Never under what the same settler pays for it
	 * ({@code paidForSame}, 0 when it does not buy it), so buying from one and selling back to it never gains, and never over the store.
	 */
	public static long charges(long store, int tier, long paidForSame) {
		if (store <= 0) {
			return 0;
		}
		long cut = Math.floorDiv(store * (100 - (long) DISCOUNT_PER_TIER * tier) + 99, 100);
		return Math.min(store, Math.max(1, Math.max(cut, paidForSame + 1)));
	}

	public static long dailyLimit(int tier) {
		return DAILY_PER_TIER * Math.max(1, tier);
	}

	/** How much of {@code wanted} a settler may still pay a player who has had {@code paidToday} from settlers today. */
	public static long payable(long wanted, int tier, long paidToday) {
		return Math.max(0, Math.min(wanted, dailyLimit(tier) - paidToday));
	}

	/** How many of an item of this unit price fit in what is payable today. */
	public static int affordable(long unit, int count, long payable) {
		return unit <= 0 ? 0 : (int) Math.min(count, payable / unit);
	}
}
