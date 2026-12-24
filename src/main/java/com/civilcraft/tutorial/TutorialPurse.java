package com.civilcraft.tutorial;

/**
 * The practice coins. They live in the tutorial's own data and nowhere else: nothing here reads or writes the real purse or the
 * bank, and nothing turns them into real coins. They are given while the tutorial runs, spent in its auction house and cleared when
 * it ends, however it ends.
 */
final class TutorialPurse {
	/** What the prize costs. It is less than the start so the player ends up with coins left over to see them stay behind. */
	static final int PRIZE_PRICE = 400;

	private TutorialPurse() {
	}

	static int balance(TutorialData data) {
		return TutorialData.ACTIVE.equals(data.state) ? data.coins : 0;
	}

	/** Puts the practice coins in the pocket. Only while the tutorial is running. */
	static boolean give(TutorialData data, int amount) {
		if (amount <= 0 || !TutorialData.ACTIVE.equals(data.state)) {
			return false;
		}
		data.coins += amount;
		return true;
	}

	/** True and the coins gone, or false and nothing changed. */
	static boolean spend(TutorialData data, int amount) {
		if (amount <= 0 || balance(data) < amount) {
			return false;
		}
		data.coins -= amount;
		return true;
	}

	static void clear(TutorialData data) {
		data.coins = 0;
	}
}
