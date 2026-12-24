package com.civilcraft.items.ability.city;

/** How breakfast goes: the bacon drops into the pan, turns over in the air once and ends up with whoever waits for it. Nothing here knows the game. */
final class Breakfast {
	static final int DONE = 60;
	/** What it heals, as a share of all health. */
	static final double SHARE = 0.2;
	private static final int LANDS = 8;
	static final int TOSSED = 26;
	static final int TURNED = 38;
	private static final int SERVED = 52;

	/** {@code up} is how high it is over the pan, {@code turn} how far it has turned and {@code along} goes from the pan at 0 to the mouth at 1. */
	record Bacon(double up, double turn, double along) {
	}

	private Breakfast() {
	}

	static Bacon at(int tick) {
		if (tick < LANDS) {
			double k = Math.max(0, tick) / (double) LANDS;
			return new Bacon(1.1 * (1 - k * k), 0, 0);
		}
		if (tick < TOSSED) {
			return new Bacon(0, 0, 0);
		}
		if (tick < TURNED) {
			double k = (tick - TOSSED) / (double) (TURNED - TOSSED);
			return new Bacon(3.6 * k * (1 - k), 540 * k, 0);
		}
		if (tick < SERVED) {
			return new Bacon(0, 540, 0);
		}
		double k = Math.min(1, (tick - SERVED) / (double) (DONE - SERVED));
		return new Bacon(Math.sin(k * Math.PI) * 0.5, 540 + 360 * k, k);
	}

	/** Whether it lies in the pan and hisses. */
	static boolean fries(int tick) {
		return tick >= LANDS && tick < TOSSED || tick >= TURNED && tick < SERVED;
	}

	/** Whether the side on top is the done one. */
	static boolean cooked(int tick) {
		return tick >= (TOSSED + TURNED) / 2;
	}

	static int seconds(int tick) {
		return Math.max(0, (DONE - tick + 19) / 20);
	}
}
