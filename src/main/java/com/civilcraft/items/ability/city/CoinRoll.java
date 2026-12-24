package com.civilcraft.items.ability.city;

/**
 * A coin that rolls straight ahead and grows on the way: up small steps, down ledges and until a wall, a drop or the end of its run. Then
 * it falls over and spins to rest, faster and faster the flatter it lies. Nothing here knows the game.
 */
final class CoinRoll {
	static final double FAR = 20;
	/** Half its height when it starts and when it is grown, which is taller than a player. */
	static final double SMALL = 0.22;
	static final double GROWN = 1.15;
	private static final double GROWS = 7;
	private static final double UP = 1.1;
	private static final double DOWN = 6;
	private static final double HEAVY = 0.09;
	/** Half as thick as it is, for one that is a block high. */
	private static final double THICK = 0.11;
	/** Ticks from upright to flat. */
	static final int FALLS = 28;

	/** The ground at a place, looked for near a height. NaN where there is none. */
	@FunctionalInterface
	interface Ground {
		double at(double x, double z, double near);
	}

	private final double x0;
	private final double z0;
	private final double dx;
	private final double dz;
	private double run;
	private double floor;
	private double y;
	private double sinks;
	private double turn;
	private boolean walled;

	/** It starts on its edge at a place and rolls along dx, dz, which is one block long. */
	CoinRoll(double x, double y, double z, double dx, double dz) {
		x0 = x;
		z0 = z;
		this.dx = dx;
		this.dz = dz;
		this.y = y;
		floor = y;
	}

	/** One tick. False when it has come to a wall, to a drop or to the end. */
	boolean roll(Ground ground) {
		double next = Math.min(FAR, run + speed(run));
		if (next - run < 1e-6) {
			return false;
		}
		double there = ground.at(x0 + dx * next, z0 + dz * next, floor);
		// Its edge comes to a wall before its middle does.
		double front = ground.at(x0 + dx * (next + radius() * 0.8), z0 + dz * (next + radius() * 0.8), floor);
		if (Double.isNaN(there) || floor - there > DOWN) {
			return false;
		}
		if (there - floor > UP || front - floor > UP) {
			walled = true;
			return false;
		}
		turn += Math.toDegrees((next - run) / radius());
		run = next;
		floor = there;
		if (y > floor) {
			sinks += HEAVY;
			y = Math.max(floor, y - sinks);
		} else {
			sinks = 0;
			y += Math.min(0.6, floor - y);
		}
		return true;
	}

	/** Blocks in a tick: slow from the thumb, quick once it is rolling and slow again before it falls over. */
	static double speed(double run) {
		return Math.min(0.5 + Math.min(run, 5) * 0.1, 0.35 + (FAR - run) * 0.2);
	}

	double radius() {
		double k = Math.clamp(run / GROWS, 0, 1);
		return SMALL + (GROWN - SMALL) * k * k * (3 - 2 * k);
	}

	double x() {
		return x0 + dx * run;
	}

	double z() {
		return z0 + dz * run;
	}

	/** The ground under it. */
	double y() {
		return y;
	}

	double run() {
		return run;
	}

	/** How far it has turned, in degrees. */
	double turn() {
		return turn;
	}

	boolean walled() {
		return walled;
	}

	/** How far to the right of its way somebody is. */
	double side(double x, double z) {
		return (z - z0) * dx - (x - x0) * dz;
	}

	/** Whether it rolls into a body: its place, its height and half its width. */
	boolean meets(double x, double y, double z, double tall, double half) {
		double along = (x - x0) * dx + (z - z0) * dz - run;
		double r = radius();
		return Math.abs(along) <= r + half && Math.abs(side(x, z)) <= THICK * 2 * r + half && y <= this.y + 2 * r && y + tall >= this.y - 0.4;
	}

	/** How far it leans over after so many ticks of falling: 0 on its edge and 90 flat. */
	static double lean(int tick) {
		double k = Math.clamp(tick / (double) FALLS, 0, 1);
		return 90 * Math.pow(k, 0.62);
	}

	/** Which way it leans, in degrees round its middle. It goes round faster the flatter it is. */
	static double whirl(int tick) {
		double k = Math.clamp(tick / (double) FALLS, 0, 1);
		return 1080 * k * k;
	}

	/** Whether its edge touches the ground with a ring in this tick. */
	static boolean rings(int tick) {
		return tick > 0 && tick <= FALLS && (int) (whirl(tick) / 90) > (int) (whirl(tick - 1) / 90);
	}
}
