package com.civilcraft.items.ability;

import org.jspecify.annotations.Nullable;

/** One press of the use button. Held down it clicks again every four ticks and on a block it clicks twice at once, and all of that is one press. */
final class Press {
	private static final int GAP = 6;

	private @Nullable String thing;
	private long last;

	/** This press has done something with a thing, so what is left of it does nothing more. */
	void spent(String with, long now) {
		thing = with;
		last = now;
	}

	/** Whether a click still belongs to that press. False from the moment somebody let go or took something else in hand. */
	boolean goesOn(String with, long now) {
		if (!with.equals(thing) || now - last > GAP) {
			return false;
		}
		last = now;
		return true;
	}
}
