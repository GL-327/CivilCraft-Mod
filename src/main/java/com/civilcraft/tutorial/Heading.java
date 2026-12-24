package com.civilcraft.tutorial;

/**
 * Where a place is for somebody walking to it: how far and on which side of the way they face. It is plain words and not an arrow
 * glyph, so a client that draws none of our fonts can show it. Nothing here needs a running game.
 */
final class Heading {
	/** Closer than this and the place is here. */
	private static final double HERE = 2.5;
	/** This far above or below it is on another floor. */
	private static final double FLOOR = 5;
	private static final String[] SIDES = {"ahead", "ahead to the right", "to the right", "behind you to the right", "behind you",
		"behind you to the left", "to the left", "ahead to the left"};

	private Heading() {
	}

	/** {@code yaw} is the way the player faces as the game counts it: 0 is south, 90 is west and it grows clockwise. */
	static String side(double dx, double dz, float yaw) {
		double way = Math.toDegrees(Math.atan2(-dx, dz));
		double off = ((way - yaw) % 360 + 360) % 360;
		return SIDES[(int) Math.round(off / 45) % SIDES.length];
	}

	/** Such as {@code 23 blocks ahead to the right}. {@code rise} is how much higher the place is, or NaN when it has no height. */
	static String say(double dx, double dz, double rise, float yaw) {
		double distance = Math.hypot(dx, dz);
		String floor = rise > FLOOR ? " and higher up" : rise < -FLOOR ? " and further down" : "";
		if (distance < HERE) {
			return "right here" + floor;
		}
		long blocks = Math.round(distance);
		return blocks + " blocks " + side(dx, dz, yaw) + floor;
	}
}
