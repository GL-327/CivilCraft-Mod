package com.civilcraft.world.copies.kinds;

import com.civilcraft.world.copies.land.Noise;

/**
 * What the one gust of F12 does to a body, in plain sums. It is looked at every other tick, and each look gives back how heavy the body is
 * from now on and a push for the two ticks to come. Nothing here knows of a server, so all of it can be tried out against the way the game
 * moves somebody.
 *
 * <p>A jump goes up as it always did and comes down like a feather. Somebody who keeps hold of it goes up as high as a house and is carried
 * for as long as they hold on. The air climbs wherever something stands in its way, behind a dune there is none of it, and crouching lets
 * it go by.
 */
public final class Gust {
	/** How fast it blows over the ground and high up, in blocks a tick. */
	public static final double LOW = 0.42, HIGH = 0.62;
	/** How heavy things are here: on the ground, going up from a plain jump, coming down from one, just before touching down and while holding on. */
	static final double STANDING = 0.035, LEAPING = 0.035, SINKING = 0.0055, SETTLING = 0.0008, HELD = 0.0013, PLAIN = 0.08;
	/** The same for somebody the machine has thrown, and what share of the usual drag the air has on them. */
	static final double THROWN = 0.021, SLIP = 0.05;
	/** How fast somebody leaves the bar, in blocks a tick. */
	static final double THROW = 3.45;
	/** The share of its speed a body loses to the air every tick. */
	private static final double DRAG = 0.09;
	/** How fast the air climbs a wall. */
	static final double CLIMB = 0.66;
	/** The longest word is thought to take. A line that is slow for a moment is not worth more, or somebody floats for longer than they should. */
	private static final double LATEST = 7;
	/** How near the ground somebody who holds on is kept off it. */
	private static final double CUSHION = 1.9;

	/** What somebody is doing. */
	public enum Way { STANDS, LEAPS, SINKS, SETTLES, GLIDES, CROUCHES, THROWN }

	/** What the land is like round a spot. */
	public interface Land {
		/** How high the ground is under the spot, or how high it is so many blocks down the wind of it. */
		double ground(double ahead);

		/** How much of the wind gets here, from 0 behind something to 1 in the open. */
		double open();

		/** How far down the wind something stands in the way at this height, or more than 30 when nothing does. */
		double wall();

		/** Whether there is something right overhead. */
		boolean roof();
	}

	/** What is kept of one body from one look to the next. */
	public static final class Body {
		public Way way = Way.STANDS;
		/** Ticks since it left the ground. */
		public int air;
		private boolean held, helped, sank, ducked;
		/** What it was told last and has perhaps not heard yet: how heavy it is and the last few pushes up. */
		private double weight = STANDING;
		private final double[] ups = new double[8];
		private int told;

		private Turn tell(Turn turn) {
			weight = turn.weight;
			ups[told++ & 7] = turn.up;
			return turn;
		}

		/** The pushes up that are still on their way when word takes so many ticks there and back. */
		private double underWay(double late) {
			double sum = 0;
			for (int i = 1; i <= Math.min(8, (int) Math.round(late / 2)); i++) {
				sum += ups[told - i & 7];
			}
			return sum;
		}

		/** The machine has let go of it. Whoever crouched to hold on still does for a moment, and that is no wish to come down. */
		public void thrown() {
			way = Way.THROWN;
			air = 0;
			held = true;
			helped = true;
			ducked = true;
		}
	}

	/** What a look comes to: how heavy the body is, how much of the usual drag it has and the push down the wind and up for two ticks. */
	public record Turn(double weight, double drag, double along, double up) {
	}

	private Gust() {
	}

	/** How fast it blows so many blocks over the ground. */
	public static double speed(double high) {
		return LOW + (HIGH - LOW) * Noise.step(1, 34, high);
	}

	/**
	 * Somebody on the other game. That one knows speeds and has no idea of weights, so how they would fly here is worked out for them and they
	 * are told how fast to go, every other tick. What they are told also makes up for what their own game takes away before the next word.
	 */
	public static final class Flown {
		/** How heavy that game makes everybody, and somebody who falls slowly. */
		static final double HEAVY = PLAIN, SLOW = 0.01;
		private double x, y, z, sx, sz;
		/** How much height their own game took off a leap before word of it was here and back. They get it back a little at a time. */
		private double owed;
		private boolean flies;
		private Turn last = new Turn(LEAPING, 1, 0, 0);

		/** How fast to go along both ways of the ground and up, and whether they have to fall slowly as well. */
		public record Told(double x, double y, double z, boolean slowly) {
		}

		/** Somebody or something throws them this fast. */
		public void thrown(double x, double y, double z, double weight, double drag) {
			this.x = x;
			this.y = y;
			this.z = z;
			sx = 0;
			sz = 0;
			owed = 0;
			last = new Turn(weight, drag, 0, 0);
			flies = true;
		}

		/** The wind has nothing to do with them for now. */
		public void rests() {
			flies = false;
		}

		private void tick() {
			x = (x + sx) * (1 - DRAG * last.drag);
			y = (y - last.weight) * (1 - 0.02 * last.drag);
			z = (z + sz) * (1 - DRAG * last.drag);
		}

		/**
		 * One look at them. The keys they hold steer them by {@code keyX} and {@code keyZ} a tick, and {@code isX} to {@code isZ} is how far they
		 * went in the last tick they were heard of.
		 */
		public Turn look(Body body, boolean ground, boolean jump, boolean crouch, double at, double isX, double isY, double isZ, double keyX, double keyZ, double late, Land land, double swell) {
			late = Math.min(late, LATEST);
			if (ground && body.way != Way.THROWN) {
				flies = false;
			} else if (!flies) {
				thrown(isX, isY, isZ, LEAPING, 1);
				for (int i = 0; i < Math.round(late); i++) {
					tick();
				}
				owed = isY > 0.2 ? (HEAVY - LEAPING) * late * late / 2 : 0;
			} else {
				tick();
				tick();
				// Whatever stopped them stops them here too.
				if (body.air > late + 6) {
					x = Math.abs(isX) < 0.003 ? 0 : x;
					y = Math.abs(isY) < 0.003 && Math.abs(y) > 0.12 ? 0 : y;
					z = Math.abs(isZ) < 0.003 ? 0 : z;
				}
			}
			sx = keyX;
			sz = keyZ;
			double there = ground ? at : Math.max(at + y * late, Math.min(at, land.ground(0)));
			Turn turn = Gust.look(body, ground, jump, crouch, there, ground ? 0 : y, isY, late, land, swell);
			flies &= body.way != Way.STANDS;
			return turn;
		}

		/** Pushes them and says what to tell them for the next two ticks. */
		public Told go(Turn turn, double pushX, double pushY, double pushZ) {
			x += pushX;
			y += pushY;
			z += pushZ;
			last = turn;
			boolean slowly = turn.weight < 0.03 && y < 0.05;
			double far = (2 - DRAG * turn.drag) / (2 - DRAG), keeps = 1 - 0.02 * turn.drag, up = (y * (1 + keeps) - turn.weight * keeps + (slowly ? SLOW : HEAVY) * 0.98) / 1.98;
			double pays = turn.weight < HEAVY ? Math.min(owed, 0.24) : owed;
			owed -= pays;
			up += slowly && up > 0 ? (HEAVY - SLOW) * 0.98 / 1.98 : 0;
			return new Told(x * far, turn.weight < HEAVY ? up + pays / 2 : up, z * far, slowly);
		}
	}

	/**
	 * One look at a body.
	 *
	 * @param was how fast it was going up when it was last heard of
	 * @param late how many ticks word takes there and back. What is said now is heard by somebody who has moved on by as much
	 * @param swell from 0 to 1 while the gust swells
	 */
	public static Turn look(Body body, boolean ground, boolean jump, boolean crouch, double at, double was, double late, Land land, double swell) {
		late = Math.min(late, LATEST);
		double coming = body.underWay(late), vy = ground ? was : was * (1 - 0.02 * late) + coming - body.weight * late, y = ground ? at : Math.max(at + (was + vy) / 2 * late, Math.min(at, land.ground(0)));
		return look(body, ground, jump, crouch, y, vy, was, late, land, swell);
	}

	/** The same for a body of which it is known how high it is and how fast it goes up when it hears of this. */
	private static Turn look(Body body, boolean ground, boolean jump, boolean crouch, double y, double vy, double was, double late, Land land, double swell) {
		boolean anew = jump && !body.held;
		body.held = jump;
		body.ducked &= crouch;
		crouch &= !body.ducked;
		// Whoever has only just been thrown is still heard of from where they stood.
		if (ground && !(body.way == Way.THROWN && body.air <= late + 4)) {
			body.way = Way.STANDS;
			body.air = 0;
			body.helped = false;
			body.sank = false;
			return body.tell(new Turn(crouch ? PLAIN : STANDING, 1, 0, 0));
		}
		body.air += 2;
		double high = y - land.ground(0);
		if (body.way == Way.THROWN && !(anew && body.air > 16) && !crouch && (vy > -0.3 || high > 5 - vy * 9)) {
			return body.tell(new Turn(THROWN, SLIP, 0, 0));
		}
		if (crouch) {
			body.way = Way.CROUCHES;
			return body.tell(new Turn(PLAIN, 1, 0, 0));
		}
		// What comes next counts as well, so that nobody is blown into the next dune.
		double near = Math.min(high, y - Math.max(land.ground(4) - 0.6, land.ground(9) - 1.8));
		double wind = speed(high) * land.open() * (1 + 0.35 * swell), wall = land.wall(), climb = wall > 30 ? 0 : CLIMB * (1 + 0.3 * swell) * (1 - Math.max(0, wall - 3) / 30);
		double along = 2 * DRAG * wind, up = 0;
		if (climb > 0 && land.roof()) {
			// Under a ledge the way on is back out of the wall.
			along = -0.05;
		}
		if (jump) {
			body.way = Way.GLIDES;
			body.sank = false;
			if (!body.helped && body.air <= 8 && was > 0) {
				// What the leap lost while word of it was on its way.
				up += 0.09;
			}
			body.helped = true;
			if (anew && near < 3.4 && body.air > 6) {
				up += Math.max(0, 0.42 - vy);
			}
			if (vy < climb) {
				up += Math.min(0.17, (climb - vy) * 0.5);
			}
			if (near < CUSHION && vy < 0.16) {
				up += 0.034 * (CUSHION - near) + (vy < -0.05 ? -vy * 0.3 : 0);
			}
			return body.tell(new Turn(HELD, 1, along, up));
		}
		if (climb > 0.1 && vy < climb * 0.6) {
			up += Math.min(0.1, (climb * 0.6 - vy) * 0.4);
		}
		if (vy > 0.02 && !body.sank) {
			body.way = Way.LEAPS;
			return body.tell(new Turn(LEAPING, 1, along, up));
		}
		body.sank = true;
		if (near + vy * 9 > 0.5) {
			body.way = Way.SINKS;
			return body.tell(new Turn(SINKING, 1, along, up + (vy < -0.32 ? -(vy + 0.27) * 0.3 : 0)));
		}
		// A hand's breadth over the ground it hangs for a moment before it touches down.
		body.way = Way.SETTLES;
		double slow = -Math.max(0.028, near * 0.05);
		return body.tell(new Turn(SETTLING, 1, along, up + (vy < slow - 0.01 ? (slow - vy) * 0.7 : 0)));
	}
}
