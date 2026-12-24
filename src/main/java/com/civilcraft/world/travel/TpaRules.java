package com.civilcraft.world.travel;

import org.jspecify.annotations.Nullable;

/** The numbers and checks behind {@code /tpa}, kept apart from the server so they can be tested on their own. */
final class TpaRules {
	/** How far the asker may drift during the warm-up before it is called off, in blocks. */
	static final double STILL_TOLERANCE = 0.4;

	private TpaRules() {
	}

	static boolean expired(long sentAt, long now, int timeoutSeconds) {
		return now - sentAt >= timeoutSeconds * 20L;
	}

	/** Whole seconds until {@code readyAt}, rounded up, or 0 when the wait is over. */
	static int secondsLeft(long readyAt, long now) {
		return readyAt <= now ? 0 : (int) ((readyAt - now + 19) / 20);
	}

	static boolean moved(double dx, double dy, double dz) {
		return dx * dx + dy * dy + dz * dz > STILL_TOLERANCE * STILL_TOLERANCE;
	}

	static boolean hurt(float before, float now) {
		return now < before;
	}

	/** The state that stops someone travelling, as words that follow "is", or null when nothing does. Combat comes first. */
	static @Nullable String blocker(boolean inCombat, boolean inCopy, boolean jailed) {
		if (inCombat) {
			return "in a fight";
		}
		if (inCopy) {
			return "inside a copy";
		}
		return jailed ? "held in the Capitol cells" : null;
	}
}
