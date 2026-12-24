package com.civilcraft.tutorial;

/** How many parts the practice ring takes. Nothing here needs a running game. */
final class PracticeParts {
	/** The ring has eight pieces and its opening four leaves. */
	static final int SEGMENTS = 8;
	static final int LEAVES = 4;

	private PracticeParts() {
	}

	/** How many real parts to take back from somebody an earlier version lent some to: what is written down and never more than they hold. */
	static int toTakeBack(int lent, int held) {
		return Math.max(0, Math.min(lent, held));
	}
}
