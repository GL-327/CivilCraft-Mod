package com.civilcraft.items.ability.city;

/**
 * Where a light is drawn for somebody. One that is far off stands closer than it is, in the same direction, because their game has no ground
 * loaded out there and would show nothing at all. Its words grow with the distance, so they can be read from anywhere. Nothing here knows the
 * game.
 */
final class FarLight {
	/** Nothing is drawn further away than this. */
	static final double DRAWN = 48;
	private static final double READS = 9;

	/** {@code words} is the size of the text and {@code blocks} the true distance. {@code moved} says that it stands closer than it is. */
	record Spot(double x, double y, double z, double words, int blocks, boolean moved) {
	}

	private FarLight() {
	}

	/** A light at x, y, z for somebody whose eyes are at ex, ey, ez. */
	static Spot seenFrom(double ex, double ey, double ez, double x, double y, double z) {
		double dx = x - ex, dy = y - ey, dz = z - ez, far = Math.sqrt(dx * dx + dy * dy + dz * dz);
		double k = far > DRAWN ? DRAWN / far : 1;
		return new Spot(ex + dx * k, ey + dy * k, ez + dz * k, Math.clamp(far * k / READS, 1, DRAWN / READS), (int) Math.round(far), k < 1);
	}
}
