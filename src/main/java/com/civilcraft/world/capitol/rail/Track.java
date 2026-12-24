package com.civilcraft.world.capitol.rail;

import java.util.List;

/**
 * Where the Capitol's monorail runs and when. The way is a figure of eight whose two halves cross in the great hall at two heights, and the
 * timetable is the same every round, so where a train is follows from the clock alone. The builder draws the beam from the same numbers in
 * {@code tools/capitol_plan.py}. Places are in the city's own frame: x east, z south, the crossing in the middle at 0, 0.
 */
final class Track {
	private static final double HUB = 70;
	private static final double RADIUS = 49.5;
	static final double STRAIGHT = Math.hypot(35, 35);
	static final double ARC = RADIUS * Math.toRadians(270);
	static final double HALF = 2 * STRAIGHT + ARC;
	static final double LENGTH = 2 * HALF;
	private static final double LOW = 12;
	private static final double MID = 16;
	private static final double HIGH = 21;
	private static final double[][] LIFT = {{0, LOW}, {55, LOW}, {100, MID}, {133, MID}, {178, HIGH}, {ARC, HIGH}};

	/** How long a train stands at a stop, in ticks. */
	static final int WAIT = 130;
	private static final double SPEED = 0.52;
	private static final double PULL = 0.0095;

	/** A place on the way: y is the top block of the beam, heading is in radians from the east turning south. */
	record Point(double x, double y, double z, double heading) {
	}

	/** Where a train stops. doors is 1 when they open on its right, -1 on its left and 0 on both. */
	record Stop(String name, double at, int doors) {
	}

	static final List<Stop> STOPS = List.of(new Stop("Concourse", 0, 0), new Stop("Training Grounds", eighth(1), 1), new Stop("The Works", eighth(3), 1),
		new Stop("Doorways", eighth(5), 1), new Stop("Concourse", HALF, 0), new Stop("Library", HALF + eighth(1), -1), new Stop("The Exchange", HALF + eighth(3), -1),
		new Stop("The Quay", HALF + eighth(5), -1));

	/** When a train comes to each stop, counted from when it came to the first one. */
	static final int[] ARRIVES = new int[STOPS.size()];
	/** How long one round takes. */
	static final int ROUND;

	static {
		int t = 0;
		for (int i = 0; i < STOPS.size(); i++) {
			ARRIVES[i] = t;
			t += WAIT + time(leg(i));
		}
		ROUND = t;
	}

	/** What a train does at a tick: how far along it is, the stop it stands at or goes to next and how many ticks are left of that. */
	record State(double s, int stop, boolean standing, int left) {
	}

	private Track() {
	}

	private static double eighth(int n) {
		return STRAIGHT + RADIUS * Math.toRadians(45 * n);
	}

	static double leg(int from) {
		double next = from + 1 == STOPS.size() ? LENGTH : STOPS.get(from + 1).at();
		return next - STOPS.get(from).at();
	}

	/** Ticks a train takes over a stretch from standing to standing. */
	private static int time(double length) {
		return (int) Math.ceil(length / SPEED + SPEED / PULL);
	}

	/** How far a train has come after some ticks of a stretch. It pulls away gently and slows down the same way. */
	private static double run(double length, double t) {
		double ramp = SPEED / PULL;
		double all = length / SPEED + ramp;
		if (t <= 0 || t >= all) {
			return t <= 0 ? 0 : length;
		}
		if (t < ramp) {
			return PULL * t * t / 2;
		}
		if (t > all - ramp) {
			return length - PULL * (all - t) * (all - t) / 2;
		}
		return SPEED * (t - ramp / 2);
	}

	static State state(long tick) {
		int t = (int) Math.floorMod(tick, (long) ROUND);
		int i = STOPS.size() - 1;
		while (ARRIVES[i] > t) {
			i--;
		}
		int in = t - ARRIVES[i];
		if (in < WAIT) {
			return new State(STOPS.get(i).at(), i, true, WAIT - in);
		}
		int next = (i + 1) % STOPS.size();
		int due = (next == 0 ? ROUND : ARRIVES[next]) - t;
		return new State(STOPS.get(i).at() + run(leg(i), in - WAIT), next, false, due);
	}

	/** Ticks until the next of some trains that run at even distances comes to a stop, 0 while one stands there. */
	static int next(int stop, long tick, int trains) {
		int best = ROUND;
		for (int k = 0; k < trains; k++) {
			int t = (int) Math.floorMod(tick + (long) k * ROUND / trains, (long) ROUND);
			int since = Math.floorMod(t - ARRIVES[stop], ROUND);
			best = Math.min(best, since < WAIT ? 0 : ROUND - since);
		}
		return best;
	}

	static Point at(double way) {
		double s = way - Math.floor(way / LENGTH) * LENGTH;
		boolean west = s >= HALF;
		if (west) {
			s -= HALF;
		}
		double d = Math.sqrt(0.5);
		if (s < STRAIGHT) {
			return west ? new Point(-s * d, HIGH, -s * d, -3 * Math.PI / 4) : new Point(s * d, LOW, -s * d, -Math.PI / 4);
		}
		if (s < STRAIGHT + ARC) {
			double in = s - STRAIGHT;
			double a = Math.toRadians(225) + in / RADIUS;
			double x = HUB + RADIUS * Math.cos(a);
			double z = RADIUS * Math.sin(a);
			double heading = a + Math.PI / 2;
			return west ? new Point(-x, lift(ARC - in), z, Math.PI - heading) : new Point(x, lift(in), z, heading);
		}
		double left = HALF - s;
		return west ? new Point(-left * d, LOW, left * d, -Math.PI / 4) : new Point(left * d, HIGH, left * d, -3 * Math.PI / 4);
	}

	private static double lift(double arc) {
		for (int i = 1; i < LIFT.length; i++) {
			if (arc <= LIFT[i][0]) {
				double t = (arc - LIFT[i - 1][0]) / (LIFT[i][0] - LIFT[i - 1][0]);
				return LIFT[i - 1][1] + (LIFT[i][1] - LIFT[i - 1][1]) * (3 * t * t - 2 * t * t * t);
			}
		}
		return HIGH;
	}
}
