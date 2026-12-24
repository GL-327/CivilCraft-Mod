package com.civilcraft.world.copies;

/** Turns the doorway people come into a copy by to somewhere else, as the desk beside it does. */
public final class DoorDials {
	private DoorDials() {
	}

	public static void turn(Copy at, Copy to) {
		Gates.dial(new Gates.Gate(Gates.Kind.ARRIVAL, at, null), to);
	}
}
