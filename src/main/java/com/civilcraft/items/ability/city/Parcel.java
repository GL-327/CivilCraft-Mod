package com.civilcraft.items.ability.city;

import org.jspecify.annotations.Nullable;

/**
 * Something on its way from one to another. It is in exactly one place at any time: in here or with the one who took it. While somebody
 * makes up their mind it is with them, so whatever they set off cannot hand it over a second time. Nothing here knows the game.
 */
final class Parcel<T> {
	/** Somewhere it may end up. It says yes only when it has taken all of it and leaves it as it was when it says no. */
	@FunctionalInterface
	interface Place<T> {
		boolean takes(T what);
	}

	private @Nullable T what;

	Parcel(T what) {
		this.what = what;
	}

	/** Whether it has reached somebody. */
	boolean isHandedOver() {
		return what == null;
	}

	/** Offers it to one place after the other. Returns the number of the one that took it, or -1 if none did or it was handed over before. */
	@SafeVarargs
	final int handOver(Place<T>... places) {
		T it = what;
		if (it == null) {
			return -1;
		}
		what = null;
		for (int i = 0; i < places.length; i++) {
			if (places[i].takes(it)) {
				return i;
			}
		}
		what = it;
		return -1;
	}
}
