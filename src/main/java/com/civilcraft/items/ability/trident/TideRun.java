package com.civilcraft.items.ability.trident;

/**
 * The numbers of the trident's flight, with nothing of the world in them. Speeds are blocks a tick, times are ticks and mana
 * is mana. The longer a run lasts the faster it goes, and what it costs doubles again and again.
 */
public final class TideRun {
	/** Blocks a tick at the start of a run: about as fast as a sprinting horse. */
	static final double START_SPEED = 0.9;
	/** Ticks of holding until the run is as fast as it gets. */
	static final int RAMP_TICKS = 120;
	private static final double RAMP_CURVE = 1.5;
	/** Water and rain wind it up half as fast again and give the holder that much longer before the cost doubles. */
	static final double WET = 1.5;
	/** The most a hit in passing and the landing can come to, as a multiple of a blow with the trident. */
	private static final double RAM_BASE = 0.6;
	private static final double RAM_PER_SPEED = 0.5;
	private static final double LANDING_PER_SPEED = 0.9;
	/** Below this a run that meets something just stops. */
	static final double SOFT_SPEED = 1.1;

	private TideRun() {
	}

	/** Speed after {@code ticks} of winding up. {@code top} is the most it reaches. */
	public static double speed(double ticks, double top) {
		double share = Math.clamp(ticks / RAMP_TICKS, 0, 1);
		return START_SPEED + (Math.max(START_SPEED, top) - START_SPEED) * Math.pow(share, RAMP_CURVE);
	}

	/** Mana one tick costs once the holder is {@code strain} ticks tired: {@code perSecond} at rest, twice that every {@code doubling} seconds. */
	public static double drain(double strain, double perSecond, double doubling) {
		return perSecond / 20 * Math.pow(2, strain / 20 / doubling);
	}

	/** What is passed through on the way takes this many blows. */
	public static double ram(double speed) {
		return RAM_BASE + RAM_PER_SPEED * speed;
	}

	/** What stands where the run ends takes this many blows. */
	public static double landing(double speed) {
		return 1 + LANDING_PER_SPEED * speed;
	}

	public static double landingRadius(double speed) {
		return Math.min(9, 3 + 1.2 * speed);
	}
}
