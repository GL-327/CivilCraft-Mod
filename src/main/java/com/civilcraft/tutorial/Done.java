package com.civilcraft.tutorial;

import java.util.Set;

/** What counts as a step being done. */
record Done(Kind kind, double radius, String signal, int ticks) {
	enum Kind {
		/** Standing within a radius of the step's anchor. */
		NEAR,
		/** The player taps shift once the line has had time to be read. */
		ACK,
		/** Something the game saw the player do. The signal is a start of the text the game raised. */
		SIGNAL,
		/** Time on the step. */
		WAIT
	}

	/** Ticks a line stays on screen before a tap of shift counts, so a player already sneaking does not skip it. */
	static final int READ_TICKS = 50;

	static Done near(double radius) {
		return new Done(Kind.NEAR, radius, "", 0);
	}

	static Done ack() {
		return new Done(Kind.ACK, 0, "", 0);
	}

	static Done signal(String signal) {
		return new Done(Kind.SIGNAL, 0, signal, 0);
	}

	static Done after(int ticks) {
		return new Done(Kind.WAIT, 0, "", ticks);
	}

	/**
	 * @param distance flat distance to the anchor, or NaN when the step has no anchor
	 * @param tapped   true on the tick shift went down
	 * @param signals  what the game has seen the player do since the step began
	 * @param onStep   ticks since the step began
	 */
	boolean met(double distance, boolean tapped, Set<String> signals, long onStep) {
		return switch (kind) {
			case NEAR -> Double.isNaN(distance) || distance <= radius;
			case ACK -> tapped && onStep >= READ_TICKS;
			case SIGNAL -> signals.stream().anyMatch(each -> each.startsWith(signal));
			case WAIT -> onStep >= ticks;
		};
	}
}
