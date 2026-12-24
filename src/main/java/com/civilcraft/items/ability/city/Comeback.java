package com.civilcraft.items.ability.city;

/** The rules of the small flag: how long it stands, how it flies meanwhile and what somebody gets who comes back to it. Nothing here knows the game. */
final class Comeback {
	/** Twenty seconds, and the cloth begins to hang in the last five. */
	static final int STANDS = 400;
	private static final int WARNS = 100;
	/** Strips of cloth from the pole outwards. */
	static final int STRIPS = 3;

	/** How a strip of cloth hangs: turned {@code swing} degrees round the pole and {@code drop} blocks lower than it flies. */
	record Strip(double swing, double drop) {
	}

	private Comeback() {
	}

	/** The health somebody has at the flag: what they had there if that was more, and never more than they can have now. */
	static float health(float now, float then, float most) {
		return Math.max(now, Math.min(then, most));
	}

	static int seconds(int age) {
		return Math.max(0, (STANDS - age + 19) / 20);
	}

	/** 1 while there is wind, falling to 0 as the time runs out. */
	static double wind(int age) {
		return Math.clamp((STANDS - age) / (double) WARNS, 0, 1);
	}

	/** A strip at a moment. The wave runs from the pole outwards and grows on the way. Without wind the cloth folds up against the pole. */
	static Strip strip(int index, int age) {
		double calm = 1 - wind(age);
		double wave = Math.sin(age * 0.5 - index * 1.25) * (9 + index * 9);
		return new Strip(wave * (1 - 0.8 * calm) + calm * (index % 2 == 0 ? 64 : -58), calm * (0.03 + index * 0.05));
	}
}
