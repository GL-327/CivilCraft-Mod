package com.civilcraft.items.ability.city;

/**
 * The way Old Marrow takes: straight ahead over whatever the ground does until a wall, a drop or the end of her run. She is as wide as a
 * cart and as long as two. Nothing here knows the game.
 */
final class Gallop {
	/** How far she runs from where somebody rang for her, and how far behind them she comes up. */
	static final double AHEAD = 26;
	static final double BEHIND = 6;
	static final double SPEED = 0.9;
	/** Half as wide as the path she tramples. */
	static final double HALF = 1.35;
	private static final double FRONT = 3.4;
	private static final double BACK = -1.6;
	private static final double TALL = 3.6;
	private static final double UP = 1.3;
	private static final double DOWN = 3.2;

	/** The ground at a place, looked for near a height. NaN where there is none. */
	@FunctionalInterface
	interface Ground {
		double at(double x, double z, double near);
	}

	private final double x0;
	private final double z0;
	private final double dx;
	private final double dz;
	private final double length;
	private double run;
	private double floor;
	private double y;

	/** She starts at a place and runs {@code length} blocks along dx, dz, which is one block long. */
	Gallop(double x, double y, double z, double dx, double dz, double length) {
		x0 = x;
		z0 = z;
		this.dx = dx;
		this.dz = dz;
		this.length = length;
		this.y = y;
		floor = y;
	}

	/** One tick of running. False when she cannot go on or has gone far enough. */
	boolean stride(Ground ground) {
		double next = Math.min(length, run + SPEED);
		if (next <= run) {
			return false;
		}
		double there = ground.at(x0 + dx * next, z0 + dz * next, floor);
		if (Double.isNaN(there) || there - floor > UP || floor - there > DOWN) {
			return false;
		}
		run = next;
		floor = there;
		// Her back does not jump with every stair.
		y += Math.clamp(floor - y, -0.55, 0.75);
		return true;
	}

	double x() {
		return x0 + dx * run;
	}

	double y() {
		return y;
	}

	double z() {
		return z0 + dz * run;
	}

	double run() {
		return run;
	}

	/** How far to her right somebody is. */
	double side(double x, double z) {
		return (z - z0) * dx - (x - x0) * dz;
	}

	/** Whether a body is under her or right in front of her: its place, its height and half its width. */
	boolean meets(double x, double y, double z, double tall, double half) {
		double along = (x - x0) * dx + (z - z0) * dz - run;
		return along >= BACK - half && along <= FRONT + half && Math.abs(side(x, z)) <= HALF + half && y <= floor + TALL && y + tall >= floor - 0.6;
	}

	/** The swing of a leg in degrees, forward above 0. A stride takes eight ticks and the hind legs answer the front ones. */
	static double leg(int age, boolean front, boolean left) {
		double turn = age * Math.PI / 4 + (front ? 0 : Math.PI * 0.9) + (left ? 0.55 : 0);
		return Math.sin(turn) * (front ? 40 : 36);
	}

	/** How far her back rises and falls. */
	static double bob(int age) {
		return Math.abs(Math.sin(age * Math.PI / 8)) * 0.28;
	}
}
