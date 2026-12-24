package com.civilcraft.world.copies.kinds;

import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;
import java.util.function.DoubleUnaryOperator;
import java.util.function.IntPredicate;
import org.junit.jupiter.api.Test;

/** Tries the gust of F12 on somebody who is moved the way the game moves them, with word going to and fro a few ticks late. */
class GustTest {
	/** Somebody in the game: moves by itself, tells where it is late and hears late what it is told. */
	static class Somebody {
		final DoubleUnaryOperator land;
		final int late;
		double c, y, vc, vy, gravity = Gust.STANDING, drag = 1, highest, lowest = Double.MAX_VALUE;
		/** How hard they walk down the wind, or against it. */
		double walks;
		boolean ground = true, jump, crouch;
		int rest, time, landed, left = -1, touched;
		double from, hit;
		final Gust.Body body = new Gust.Body();
		record Seen(double c, double y, double vc, double vy, boolean ground, boolean jump, boolean crouch) {
		}
		record Told(int at, Gust.Turn turn) {
		}
		private final Deque<Seen> seen = new ArrayDeque<>();
		final Deque<Told> told = new ArrayDeque<>();
		double open = 1, swell;

		Somebody(DoubleUnaryOperator land, double c, int late) {
			this.land = land;
			this.c = c;
			this.late = late;
			this.y = land.applyAsDouble(c);
			this.from = c;
		}

		void hear(Gust.Turn turn) {
			gravity = turn.weight();
			drag = turn.drag();
			vc += turn.along();
			vy += turn.up();
		}

		void look(Seen now) {
			told.add(new Told(time + late + 1, Gust.look(body, now.ground, now.jump, now.crouch, now.y, now.vy, 2 * late + 1, at(now.c, now.y), swell)));
		}

		void tick() {
			time++;
			while (!told.isEmpty() && told.peek().at <= time) {
				hear(told.poll().turn);
			}
			if (rest > 0) {
				rest--;
			}
			if (ground && jump && rest == 0) {
				vy = 0.42;
				rest = 10;
				if (left < 0) {
					left = time;
				}
			}
			vc += walks * (ground ? 0.1 : 0.02) * 0.98;
			double was = y, from = c, to = land.applyAsDouble(c + vc + (vc > 0 ? 0.3 : -0.3));
			if (to > y + (ground ? 1.1 : 0.05)) {
				vc = 0;
			} else {
				c += vc;
			}
			y += vy;
			double floor = Math.max(land.applyAsDouble(c - 0.3), land.applyAsDouble(c + 0.3));
			boolean wasGround = ground;
			ground = false;
			if (y <= floor + 1e-6 && vy <= 0 || floor > y) {
				y = floor;
				ground = true;
				if (!wasGround) {
					hit = vy;
					landed = time;
					touched++;
				}
				vy = 0;
			}
			vy = (vy - weighs()) * (1 - 0.02 * drag);
			vc *= ground ? 0.546 : 1 - 0.09 * drag;
			highest = Math.max(highest, y - land.applyAsDouble(c));
			seen.add(new Seen(c, y, c - from, y - was, ground, jump, crouch));
			if (time % 2 == 0 && seen.size() > late) {
				look(seen.peek());
			}
			while (seen.size() > late + 1) {
				seen.poll();
			}
		}

		double weighs() {
			return gravity;
		}

		Gust.Land at(double c, double y) {
			return new Gust.Land() {
				@Override
				public double ground(double ahead) {
					return land.applyAsDouble(c + ahead);
				}

				@Override
				public double open() {
					return open;
				}

				@Override
				public double wall() {
					for (int d = 1; d <= 30; d++) {
						if (land.applyAsDouble(c + d) > y + 0.6) {
							return d;
						}
					}
					return 99;
				}

				@Override
				public boolean roof() {
					return false;
				}
			};
		}

		int until(int most, IntPredicate done) {
			for (int i = 0; i < most; i++) {
				tick();
				if (done.test(i)) {
					return i;
				}
			}
			return most;
		}
	}

	/** Somebody on the other game: always as heavy as ever, but for when they fall slowly, and told a speed every other tick. */
	static final class Other extends Somebody {
		final Gust.Flown flown = new Gust.Flown();
		private final Deque<Gust.Flown.Told> speeds = new ArrayDeque<>();
		private final Deque<Integer> when = new ArrayDeque<>();
		int slowly;

		Other(DoubleUnaryOperator land, double c, int late) {
			super(land, c, late);
		}

		@Override
		void look(Seen now) {
			Gust.Turn turn = flown.look(body, now.ground(), now.jump(), now.crouch(), now.y(), 0, now.vy(), now.vc(), 0, walks * 0.0196, 2 * late + 1, at(now.c(), now.y()), swell);
			if (!now.ground() || body.way == Gust.Way.THROWN) {
				speeds.add(flown.go(turn, 0, turn.up(), turn.along()));
				when.add(time + late + 1);
			}
		}

		@Override
		void tick() {
			while (!when.isEmpty() && when.peek() <= time + 1) {
				when.poll();
				Gust.Flown.Told now = speeds.poll();
				vy = now.y();
				vc = now.z();
				slowly = now.slowly() ? 20 : 0;
			}
			super.tick();
		}

		@Override
		double weighs() {
			return slowly-- > 0 && vy <= 0 ? 0.01 : 0.08;
		}
	}

	@Test
	void theOtherGameFliesTheSame() {
		for (int late = 0; late <= 3; late++) {
			for (int hold : new int[] {3, 40, 240}) {
				Somebody one = new Somebody(c -> 0, 0, late), other = new Other(c -> 0, 0, late);
				for (Somebody each : List.of(one, other)) {
					each.jump = true;
					each.until(hold, i -> false);
					each.jump = false;
					each.until(600, i -> each.ground);
				}
				String both = " here and " + other.highest + " there, " + one.c + " and " + other.c + " along, held for " + hold + " and " + late + " late";
				assertTrue(Math.abs(one.highest - other.highest) < 1.5 + 0.2 * one.highest, one.highest + " up" + both);
				assertTrue(Math.abs(one.c - other.c) < 5 + 0.2 * one.c, one.highest + " up" + both);
				assertTrue(other.hit > -0.25, "comes down at " + other.hit);
			}
		}
	}

	@Test
	void aTapHangsAndDriftsBeforeItComesDown() {
		for (int late = 0; late <= 4; late++) {
			Somebody one = new Somebody(c -> 0, 0, late);
			one.jump = true;
			one.until(3, i -> false);
			one.jump = false;
			int took = one.until(400, i -> one.ground);
			assertTrue(one.highest > 1.3 && one.highest < 5, "a tap goes up " + one.highest);
			assertTrue(one.c > 14 && one.c < 40, "and along " + one.c);
			assertTrue(took > 40 && took < 110, "in " + took + " ticks");
		}
	}

	@Test
	void whoeverHoldsOnIsCarriedAndNeverComesDown() {
		for (int late = 0; late <= 4; late++) {
			// Dunes like the ones out there: up slowly, down quickly, eight high.
			Somebody one = new Somebody(c -> c < 20 ? 0 : 8 * hill((c - 20) / 58), 0, late);
			one.jump = true;
			one.until(3, i -> false);
			int took = one.until(900, i -> one.ground);
			assertTrue(one.highest > 9 && one.highest < 22, "holding on goes up " + one.highest);
			assertTrue(took > 260, "came down after " + took + " at " + one.c);
			assertTrue(one.c > 150, "and goes " + one.c);
		}
	}

	private static double hill(double v) {
		double f = v - Math.floor(v);
		return f < 0.68 ? Math.pow(f / 0.68, 1.35) : Math.pow(1 - (f - 0.68) / 0.32, 1.15);
	}

	@Test
	void theAirClimbsAWall() {
		DoubleUnaryOperator wall = c -> c < 60 ? 0 : Math.min(180, (c - 60) * 3.4);
		for (int late = 0; late <= 4; late += 2) {
			for (Somebody one : List.of(new Somebody(wall, 30, late), new Other(wall, 30, late))) {
				one.jump = true;
				int took = one.until(900, i -> one.y > 180 && one.c > 115);
				assertTrue(took < 460, "up the big dune in " + took);
				int down = one.until(200, i -> one.y > 240);
				assertTrue(down == 200, "nobody is thrown up to " + one.y);
			}
		}
	}

	@Test
	void crouchingComesDownAtOnce() {
		for (Somebody one : List.of(new Somebody(c -> 0, 0, 2), new Other(c -> 0, 0, 2))) {
			one.jump = true;
			one.until(40, i -> false);
			one.jump = false;
			one.crouch = true;
			int took = one.until(300, i -> one.ground);
			assertTrue(took < 40, "down in " + took);
		}
	}

	@Test
	void theThrowGoesAsFarAsTheMachineWould() {
		for (int late = 0; late <= 4; late += 2) {
			for (double pitch : new double[] {25, 38, 50}) {
				Somebody one = new Somebody(c -> 0, 0, late);
				one.y = 18;
				one.ground = false;
				one.body.thrown();
				one.gravity = Gust.THROWN;
				one.drag = Gust.SLIP;
				one.vc = -Gust.THROW * Math.cos(Math.toRadians(pitch));
				one.vy = Gust.THROW * Math.sin(Math.toRadians(pitch));
				one.until(900, i -> one.ground);
				assertTrue(one.ground && one.c < -290 && one.c > -400, "thrown to " + one.c + " at " + pitch);
				assertTrue(one.hit > -0.25, "comes down at " + one.hit);
			}
		}
	}

	@Test
	void theOtherGameIsThrownAsFar() {
		for (int late = 0; late <= 4; late += 2) {
			Other one = new Other(c -> c > -6 ? 18 : 0, 0, late);
			one.crouch = true;
			one.until(20, i -> false);
			one.body.thrown();
			one.speeds.clear();
			one.when.clear();
			one.flown.thrown(0, Gust.THROW * Math.sin(Math.toRadians(38)), -Gust.THROW * Math.cos(Math.toRadians(38)), Gust.THROWN, Gust.SLIP);
			one.speeds.add(one.flown.go(new Gust.Turn(Gust.THROWN, Gust.SLIP, 0, 0), 0, 0, 0));
			one.when.add(one.time + 1);
			one.until(12, i -> false);
			one.crouch = false;
			one.until(900, i -> one.ground);
			assertTrue(one.ground && one.c < -290 && one.c > -410, "thrown to " + one.c + " when word is late by " + late);
			assertTrue(one.hit > -0.3, "comes down at " + one.hit);
		}
	}

	@Test
	void whoeverStillCrouchesAtTheBarIsThrownAllTheSame() {
		for (int late = 0; late <= 4; late++) {
			// On the wing, holding on with their knees bent, and nobody lets go of a key in no time.
			Somebody one = new Somebody(c -> c > -6 ? 18 : 0, 0, late);
			one.crouch = true;
			one.until(20, i -> false);
			one.body.thrown();
			one.told.clear();
			one.gravity = Gust.THROWN;
			one.drag = Gust.SLIP;
			one.vc = -Gust.THROW * Math.cos(Math.toRadians(38));
			one.vy = Gust.THROW * Math.sin(Math.toRadians(38));
			one.until(12, i -> false);
			one.crouch = false;
			one.until(900, i -> one.ground);
			assertTrue(one.ground && one.c < -290 && one.c > -400, "thrown to " + one.c + " when word is late by " + late);
			// And crouching once more on the way brings them down.
			Somebody other = new Somebody(c -> 0, 0, late);
			other.y = 18;
			other.ground = false;
			other.body.thrown();
			other.vc = -2.5;
			other.vy = 1;
			other.until(30, i -> false);
			other.crouch = true;
			other.until(400, i -> other.ground);
			assertTrue(other.c > -200, "crouching comes down at " + other.c);
		}
	}
}
