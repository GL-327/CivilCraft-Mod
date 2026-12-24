package com.civilcraft.items.ability.city;

/**
 * The way of the paper bird as whoever it leaves or comes to sees it: out of their hand and up in a bow, or down out of the sky in front of
 * them. It is drawn from nothing and folds itself up again at the far end. Nothing here knows the game.
 */
final class BirdPath {
	/** Blocks ahead, to the right and up from the feet, and how big it is. */
	record Spot(double ahead, double right, double up, double size) {
	}

	private static final double[][] LEAVES = {{0.35, -0.35, 1.05}, {2.6, -1.9, 1.3}, {7, 1.2, 6.2}};
	private static final double[][] COMES = {{7, -2.4, 6.2}, {3.4, 1.4, 1.4}, {1.1, 0, 1.2}};

	private BirdPath() {
	}

	/** {@code k} goes from 0 in the hand to 1 out of sight. */
	static Spot leaves(double k) {
		double size = Math.min(0.35 + k * 2.6, 1) * Math.min(1, (1 - k) / 0.14);
		return on(LEAVES, k, size);
	}

	/** {@code k} goes from 0 in the sky to 1 in front of their chest. */
	static Spot comes(double k) {
		return on(COMES, 1 - (1 - k) * (1 - k) * 0.6 - (1 - k) * 0.4, Math.min(1, k / 0.14));
	}

	private static Spot on(double[][] bow, double k, double size) {
		double a = (1 - k) * (1 - k), b = 2 * k * (1 - k), c = k * k;
		double[] at = new double[3];
		for (int i = 0; i < 3; i++) {
			at[i] = a * bow[0][i] + b * bow[1][i] + c * bow[2][i];
		}
		return new Spot(at[0], at[1], at[2], Math.max(0, size));
	}

	/** How far the wings are up after so many ticks, in degrees. */
	static double wings(int age) {
		return 12 + 34 * Math.cos(age * Math.PI / 3);
	}
}
