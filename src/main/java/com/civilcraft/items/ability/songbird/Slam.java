package com.civilcraft.items.ability.songbird;

/**
 * The numbers of The Songbird's Requiem, with nothing of the world in them. Distances are blocks, speeds are blocks a tick
 * (down is negative) and the rest is a share or a percent.
 */
public final class Slam {
	/** What the game pulls a falling body down by each tick, and the share of its speed it keeps. */
	private static final double GRAVITY = 0.08;
	private static final double DRAG = 0.98;
	/** Extra downward speed a crouched holder gains each tick, until the cap in the config. */
	static final double PULL = 0.16;
	/** The curve of the miss: below 1 it would be gentle at the start, above it hardly shows at first and then climbs. */
	private static final double MISS_CURVE = 1.4;
	/** A little over a whole bar, so a miss at the lethal height cannot leave anybody standing on a sliver. */
	private static final double MISS_OVERSHOOT = 1.05;
	/** Vanilla's own free fall before it starts to hurt. */
	private static final double SAFE_FALL = 3;

	private Slam() {
	}

	/** Whether the holder is in a fall the Requiem pulls down: in the air, crouched, going down and not held up by anything. */
	public static boolean diving(boolean airborne, boolean sneaking, double vertical, boolean hindered) {
		return airborne && sneaking && !hindered && vertical < -0.05;
	}

	/** The vertical speed a tick later for someone diving. A fall already faster than the cap is left alone. */
	public static double dive(double vertical, double cap) {
		if (vertical >= 0 || vertical <= -cap) {
			return vertical;
		}
		return Math.max(-cap, vertical - PULL);
	}

	/** Percent added to a hit after a crouched fall this far: the mace's own bonus for each block times {@code multiplier}, up to {@code most} blocks. */
	public static double crouchedPercent(double fallen, double least, double perBlock, double multiplier, double most) {
		return fallen < least ? 0 : Math.min(fallen, most) * perBlock * Math.max(1, multiplier);
	}

	/** The share of the holder's health a miss takes. 0 inside the grace and 1 and a little more at the lethal height. */
	public static double missShare(double fallen, double grace, double lethal) {
		if (fallen <= grace) {
			return 0;
		}
		double reach = Math.max(1e-6, lethal - grace);
		return Math.min(MISS_OVERSHOOT * 3, MISS_OVERSHOOT * Math.pow((fallen - grace) / reach, MISS_CURVE));
	}

	/**
	 * How much of the fall the landing really took, from what the game itself meant to deal. Hay and a bed give less than the
	 * whole of the usual {@code fallen - 3} and a soft landing gives nothing, and the miss is cut by the same share.
	 */
	public static double landingShare(double vanilla, double fallen) {
		double usual = fallen - SAFE_FALL;
		return usual <= 0 ? 0 : Math.clamp(vanilla / usual, 0, 1);
	}

	/** Blocks the highest point is above the start of a jump that begins with this vertical speed. */
	public static double apex(double launch) {
		double height = 0;
		double speed = launch;
		while (speed > 0) {
			height += speed;
			speed = (speed - GRAVITY) * DRAG;
		}
		return height;
	}

	/** The vertical speed that takes someone about {@code height} blocks up. */
	public static double launchSpeed(double height) {
		double low = 0;
		double high = 4;
		for (int i = 0; i < 40; i++) {
			double middle = (low + high) / 2;
			if (apex(middle) < height) {
				low = middle;
			} else {
				high = middle;
			}
		}
		return high;
	}
}
