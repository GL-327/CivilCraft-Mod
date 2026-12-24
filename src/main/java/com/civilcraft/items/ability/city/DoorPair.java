package com.civilcraft.items.ability.city;

/**
 * The rules of two chalk doors: how long the first one waits, where the second may be, how long both stay open and who is walking into one.
 * Times are ticks since the first door was drawn. Nothing here knows the game.
 */
final class DoorPair {
	static final int WAIT = 1200;
	static final int OPEN = 1200;
	static final double FAR = 96;
	static final double NEAR = 2;
	/** Half as wide as the way through and how close to the wall somebody has to come. A body in front of a wall is 0.3 away from it. */
	private static final double HALF = 0.45;
	private static final double TOUCH = 0.42;
	/** Somebody goes through when they look at the wall within 60 degrees, not when they walk along it. */
	private static final double FACING = 0.5;

	enum Answer {
		YES, TOO_FAR, TOO_NEAR, LATE
	}

	private int openedAt = -1;

	/** Whether a second door may be drawn {@code distance} blocks away from the first. */
	Answer second(int age, double distance) {
		if (isOpen() || age >= WAIT) {
			return Answer.LATE;
		}
		return distance > FAR ? Answer.TOO_FAR : distance < NEAR ? Answer.TOO_NEAR : Answer.YES;
	}

	void open(int age) {
		openedAt = age;
	}

	boolean isOpen() {
		return openedAt >= 0;
	}

	/** Ticks until the first door fades for want of a second, or until both shut. */
	int left(int age) {
		return Math.max(0, isOpen() ? openedAt + OPEN - age : WAIT - age);
	}

	/**
	 * Whether somebody is walking into a door: {@code out} blocks in front of the wall, {@code across} from the middle of the door and
	 * {@code up} over its floor, {@code facing} the cosine between where they look and straight into the wall.
	 */
	static boolean enters(double out, double across, double up, double facing) {
		return out > -0.1 && out <= TOUCH && Math.abs(across) <= HALF && up > -0.4 && up < 0.7 && facing >= FACING;
	}

	/** The way somebody looks when they come out: turned with the doors, so that straight in is straight out. Yaws in degrees. */
	static float turned(float yaw, float inFront, float outFront) {
		float turned = (yaw + outFront - inFront + 180) % 360;
		return turned >= 180 ? turned - 360 : turned < -180 ? turned + 360 : turned;
	}
}
