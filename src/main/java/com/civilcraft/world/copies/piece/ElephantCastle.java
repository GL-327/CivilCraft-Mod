package com.civilcraft.world.copies.piece;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.phys.Vec3;

/**
 * The inside of the castle on an elephant's back, for whoever walks about in it while it goes up a mountain. No block of it is in the world, so
 * nothing of it can go from under somebody's feet: the floors, walls and ladders are here, a body moves among them by the rules it is used to,
 * and where that puts it in the world is worked out after. All places are counted on him, as {@link Elephant} does it.
 */
public final class ElephantCastle {
	/** Half as wide as somebody is, and how tall. */
	private static final double BODY = 0.3, TALL = 1.8;
	/** The floors, by height: where the stores are, the wall between the towers, the top of the rear tower, the room in the front one and its top. */
	public static final double DECK = 42.0, WALK = 50.4, REAR = 58.6, ROOM = 57.4, FRONT = 65.6;
	/** How far the galleries reach at each end and how far to each side somebody is still in the castle. */
	public static final double TAIL_END = -13.3, HEAD_END = 11.1, SIDE = 2.52;
	/** The rope ladder on each side of him: its middle, half its width, where it hangs and how far down it comes. */
	public static final double ROPE = -1.8, ROPE_WIDE = 0.75, ROPE_OUT = 3.45, ROPE_LOW = 0.2;
	private static final double IN = 2.12, TINY = 1.0E-6;
	private static final double GRAVITY = 0.08, SPEED = 0.2158, SPRINT = 0.2806, JUMP = 0.42, LEAP = 0.12, SPRINT_LEAP = 0.2, CLIMB = 0.17, ROPE_CLIMB = 0.26;

	private record Box(double a0, double h0, double b0, double a1, double h1, double b1) {
		boolean meets(double a, double h, double b) {
			return a + BODY > a0 + TINY && a - BODY < a1 - TINY && h + TALL > h0 + TINY && h < h1 - TINY && b + BODY > b0 + TINY && b - BODY < b1 - TINY;
		}
	}

	/** Something to climb: from the floor at {@code h0} to the one at {@code h1}. */
	private record Rungs(double a0, double a1, double b0, double b1, double h0, double h1) {
		boolean at(double a, double h, double b) {
			return a > a0 - 0.15 && a < a1 + 0.15 && b > b0 && b < b1 && h >= h0 - 0.1 && h < h1 + 0.05;
		}
	}

	private static final List<Box> SOLID = new ArrayList<>();
	private static final List<Rungs> LADDERS = List.of(new Rungs(-4.5, -3.3, -IN - 0.2, -1.2, DECK, WALK), new Rungs(-6.6, -5.4, 1.2, IN + 0.2, WALK, REAR),
		new Rungs(2.6, 3.8, -IN - 0.2, -1.2, WALK, ROOM), new Rungs(7.2, 8.4, -IN - 0.2, -1.2, ROOM, FRONT), new Rungs(ROPE - ROPE_WIDE, ROPE + ROPE_WIDE, 2.5, 4.2, ROPE_LOW, DECK),
		new Rungs(ROPE - ROPE_WIDE, ROPE + ROPE_WIDE, -4.2, -2.5, ROPE_LOW, DECK));

	static {
		floor(DECK, -12.4, 9.8, IN, 0, 0, 0);
		floor(WALK, TAIL_END, HEAD_END, IN, -4.5, -3.3, -1);
		floor(REAR, -11.9, -3.9, IN, -6.6, -5.4, 1);
		floor(ROOM, 2.2, 9.0, IN, 2.6, 3.8, -1);
		floor(FRONT, 1.5, 9.7, IN, 7.2, 8.4, -1);
		for (int side = -1; side <= 1; side += 2) {
			// The step outside the door, at the head of the rope ladder, and the wider floor of the galleries.
			box(-2.9, DECK - 0.4, side * IN, -0.7, DECK, side * 3.1);
			box(TAIL_END, WALK - 0.36, side * IN, -11.2, WALK, side * SIDE);
			box(9.0, WALK - 0.36, side * IN, HEAD_END, WALK, side * SIDE);
			// The painted side: up to the parapets, with the door left open.
			double z0 = side * IN, z1 = side * 2.5;
			box(-11.4, DECK, z0, -3.1, WALK, z1);
			box(-0.5, DECK, z0, 9.2, WALK, z1);
			box(-3.1, 47.2, z0, -0.5, WALK, z1);
			box(-11.4, WALK, z0, -4.6, 59.55, z1);
			box(-4.6, WALK, z0, 2.2, 51.35, z1);
			box(2.2, WALK, z0, 9.2, 66.55, z1);
			box(-11.9, REAR, z0, -3.9, 59.55, z1);
			box(1.5, FRONT, z0, 9.7, 66.55, z1);
		}
		for (double[] end : new double[][] {{-11.2, 59.5}, {9.0, 66.5}}) {
			box(end[0] - 0.18, DECK, -IN, end[0] + 0.18, WALK, IN);
			box(end[0] - 0.18, WALK, -IN, end[0] + 0.18, WALK + 4, -1.15);
			box(end[0] - 0.18, WALK, 1.15, end[0] + 0.18, WALK + 4, IN);
			box(end[0] - 0.18, WALK + 4, -IN, end[0] + 0.18, end[1], IN);
		}
		box(TAIL_END - 0.16, WALK, -IN, TAIL_END + 0.12, WALK + 1.1, IN);
		box(HEAD_END - 0.12, WALK, -IN, HEAD_END + 0.16, WALK + 1.1, IN);
		// What stands about on the lowest floor and is too big to walk through.
		box(-10.8, DECK, 0.55, -9.3, DECK + 1.1, 1.85);
		box(-10.7, DECK, -1.8, -8.5, DECK + 1.1, -0.7);
		box(3.7, DECK, -1.95, 5.5, DECK + 1.1, -0.8);
		box(0.55, DECK, 0.65, 1.45, DECK + 0.9, 1.55);
	}

	private ElephantCastle() {
	}

	private static void box(double a0, double h0, double b0, double a1, double h1, double b1) {
		SOLID.add(new Box(a0, h0, Math.min(b0, b1), a1, h1, Math.max(b0, b1)));
	}

	/** A floor with a hole in it on one side for a ladder, or none when {@code side} is nought. */
	private static void floor(double h, double a0, double a1, double half, double from, double to, int side) {
		double low = h - 0.35;
		if (side == 0) {
			box(a0, low, -half, a1, h, half);
			return;
		}
		box(a0, low, -half, from, h, half);
		box(to, low, -half, a1, h, half);
		box(from, low, side < 0 ? -0.9 : -half, to, h, side < 0 ? half : 0.9);
	}

	/** Somebody in a castle: where their feet are on him, how fast they go and whether they stand or climb. */
	public static final class Body {
		public double a, h, b, va, vh, vb;
		public boolean stands, climbs;

		public Body(double a, double h, double b) {
			this.a = a;
			this.h = h;
			this.b = b;
		}
	}

	/** Whether a body at a place would be in a wall. */
	public static boolean blocked(double a, double h, double b) {
		for (Box each : SOLID) {
			if (each.meets(a, h, b)) {
				return true;
			}
		}
		return false;
	}

	/** Whether a place is in the castle, over its lowest floor and between its painted sides, or on one of its galleries. */
	public static boolean inside(double a, double h, double b) {
		return h > DECK - 0.3 && h < FRONT + 6 && a > TAIL_END - 0.25 && a < HEAD_END + 0.25 && Math.abs(b) < SIDE + 0.25;
	}

	/** Whether a place is on one of the rope ladders. */
	public static boolean onRope(double a, double h, double b) {
		return Math.abs(b) > 2.5 && LADDERS.get(4).at(a, h, Math.abs(b));
	}

	/** Whether somebody hangs on the last rung of a rope ladder and can step off it. */
	public static boolean foot(Body m) {
		return m.climbs && Math.abs(m.b) > 2.5 && m.h < ROPE_LOW + 0.05;
	}

	/**
	 * One tick of somebody who wants to go {@code along} and {@code across} him, each from -1 to 1. {@code up} is a hand on the rung or a jump and
	 * {@code down} is a look at their feet. They walk, jump, climb and fall as they do anywhere, only that falling out of the castle is for
	 * whoever asks to deal with.
	 */
	public static void step(Body m, double along, double across, boolean up, boolean down, boolean sprint) {
		double much = Math.hypot(along, across);
		if (much > 1) {
			along /= much;
			across /= much;
		}
		Rungs rungs = null;
		for (Rungs each : LADDERS) {
			if (each.at(m.a, m.h, m.b)) {
				rungs = each;
			}
		}
		boolean rope = rungs != null && Math.abs(m.b) > 2.5, head = rungs != null && !rope && m.h > rungs.h1 - 0.02;
		double side = Math.signum(m.b), at = across * side;
		m.climbs = rungs != null && (rope || head || !m.stands || up || at > 0.3);
		if (m.climbs && rope) {
			// Towards him is up. Whoever goes away from him or looks at their feet means to go down.
			boolean top = m.h > DECK - 0.3, off = down || at > 0.3;
			m.vh = up ? ROPE_CLIMB : much > 0.1 ? off ? -ROPE_CLIMB : ROPE_CLIMB : 0;
			m.va = Math.clamp(ROPE - m.a, -0.08, 0.08);
			if (m.vh > 0 && m.h + m.vh > DECK - 0.1) {
				m.h = Math.max(m.h, DECK + 0.001);
				m.vh = 0;
				m.vb = -side * 0.14;
			} else {
				m.vb = Math.clamp(side * ROPE_OUT - m.b, -0.1, 0.1);
				if (top && Math.abs(m.b) < ROPE_OUT - 0.05) {
					// Out over the edge of the step first.
					m.vh = Math.max(m.vh, 0);
				}
				m.vh = Math.max(m.vh, Math.min(0, ROPE_LOW - m.h));
			}
		} else if (m.climbs) {
			// Walking at the wall goes up it, or down for somebody who looks down or steps back. Nobody slips off one, and the hole at its head carries whoever walks over it.
			boolean low = m.h < rungs.h0 + 0.4, middle = Math.abs(m.a - (rungs.a0 + rungs.a1) / 2) < 0.5;
			m.vh = head && down && much > 0.1 && middle ? -CLIMB : up ? CLIMB : at > 0.3 ? down ? -CLIMB : CLIMB : at < -0.3 && !head ? -CLIMB : 0;
			m.vh = Math.min(m.vh, Math.max(0, rungs.h1 - m.h));
			m.va = head || low ? along * SPEED * (head ? 1 : 0.6) : Math.clamp((rungs.a0 + rungs.a1) / 2 - m.a, -0.08, 0.08);
			m.vb = head || low || at > 0 ? across * SPEED * (head ? 1 : 0.6) : 0;
		} else {
			double speed = sprint ? SPRINT : SPEED, grip = m.stands ? 0.55 : 0.09;
			m.va += (along * speed - m.va) * grip;
			m.vb += (across * speed - m.vb) * grip;
			if (m.stands && up) {
				m.vh = JUMP;
				m.va += along * (sprint ? SPRINT_LEAP : LEAP);
				m.vb += across * (sprint ? SPRINT_LEAP : LEAP);
			} else if (m.stands && !carries(m.a + m.va, m.h, m.b + m.vb)) {
				// It sways up here and what somebody sees is a little late, so only a jump takes them over an edge.
				m.va = carries(m.a + m.va, m.h, m.b) ? m.va : 0;
				m.vb = carries(m.a + m.va, m.h, m.b + m.vb) ? m.vb : 0;
			}
			m.vh = (m.vh - GRAVITY) * 0.98;
		}
		m.stands = head && m.vh == 0;
		double h = slide(m, 1, m.vh);
		if (h != m.vh) {
			m.stands = m.vh < 0;
			m.vh = 0;
		}
		m.h += h;
		m.va = move(m, 0, m.va);
		m.vb = move(m, 2, m.vb);
	}

	/** Whether a floor or the head of a ladder is right under a place. */
	private static boolean carries(double a, double h, double b) {
		if (blocked(a, h - 0.7, b)) {
			return true;
		}
		for (Rungs each : LADDERS) {
			if (Math.abs(each.h1 - h) < 0.1 && each.at(a, h, b)) {
				return true;
			}
		}
		return false;
	}

	/** Goes along or across as far as there is room, up a small step if there is one. */
	private static double move(Body m, int axis, double by) {
		double far = slide(m, axis, by);
		if (Math.abs(far - by) > 1.0E-6 && m.stands && !blocked(m.a + (axis == 0 ? by : 0), m.h + 0.6, m.b + (axis == 2 ? by : 0))) {
			m.h += 0.6;
			far = by;
		}
		if (axis == 0) {
			m.a += far;
		} else {
			m.b += far;
		}
		return Math.abs(far - by) > 1.0E-6 ? 0 : by;
	}

	/** How much of a way along one axis is free. */
	private static double slide(Body m, int axis, double by) {
		if (by == 0) {
			return 0;
		}
		for (Box each : SOLID) {
			double low = axis == 0 ? each.a0 : axis == 1 ? each.h0 : each.b0, high = axis == 0 ? each.a1 : axis == 1 ? each.h1 : each.b1;
			double from = (axis == 0 ? m.a - BODY : axis == 1 ? m.h : m.b - BODY), to = (axis == 0 ? m.a + BODY : axis == 1 ? m.h + TALL : m.b + BODY);
			boolean beside = (axis == 0 || m.a + BODY > each.a0 + 1.0E-7 && m.a - BODY < each.a1 - 1.0E-7) && (axis == 1 || m.h + TALL > each.h0 + 1.0E-7 && m.h < each.h1 - 1.0E-7)
				&& (axis == 2 || m.b + BODY > each.b0 + 1.0E-7 && m.b - BODY < each.b1 - 1.0E-7);
			if (!beside) {
				continue;
			}
			if (by > 0 && to <= low + 1.0E-7) {
				by = Math.max(0, Math.min(by, low - to));
			} else if (by < 0 && from >= high - 1.0E-7) {
				by = Math.min(0, Math.max(by, high - from));
			}
		}
		return by;
	}

	/** A place to stand near one where a body has no room, for somebody who came in through a wall. */
	public static Vec3 room(double a, double h, double b) {
		double best = Double.MAX_VALUE;
		Vec3 found = new Vec3(0, WALK, 0);
		for (double floor : new double[] {DECK, WALK, REAR, ROOM, FRONT}) {
			for (double x = -12.6; x <= 10.6; x += 0.4) {
				for (double z = -1.6; z <= 1.6; z += 0.4) {
					double d = (x - a) * (x - a) + (floor - h) * (floor - h) * 2 + (z - b) * (z - b);
					if (d < best && !blocked(x, floor + 0.001, z) && blocked(x, floor - 0.2, z)) {
						best = d;
						found = new Vec3(x, floor, z);
					}
				}
			}
		}
		return found;
	}
}
