package com.civilcraft.tutorial;

/**
 * Tells a tap of the sneak button from what the game reports. On a keyboard sneaking lasts as long as the key is down, so going down
 * is the tap. On a phone, on a controller and with the toggle setting one press starts sneaking and the next one ends it, so the
 * press that ends a long sneak is a tap as well. Nothing here needs a running game.
 */
final class SneakTap {
	/** Sneaking for longer than this was switched on and not held for a tap. */
	static final int LONG = 40;

	private boolean down;
	private long since;

	/** Called every look with whether the player sneaks now. True when that is a tap. */
	boolean update(boolean sneaking, long now) {
		if (sneaking == down) {
			return false;
		}
		boolean tap = sneaking || now - since >= LONG;
		down = sneaking;
		since = now;
		return tap;
	}
}
