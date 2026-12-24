package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

/** How an elephant of E12 walks and what somebody can do in the castle on his back. */
class ElephantTest {
	/** A foot that is down stays where it is on the road while he goes on over it. */
	@Test
	void aFootStaysWhereItIsPutDown() {
		for (int leg = 0; leg < 4; leg++) {
			double put = Double.NaN;
			for (double s = 0; s < 3 * Elephant.STRIDE; s += 0.05) {
				double[] foot = Elephant.feet(s / Elephant.STRIDE)[leg];
				if (foot[2] < 0) {
					put = Double.NaN;
				} else if (Double.isNaN(put)) {
					put = s + foot[0];
				} else {
					assertEquals(put, s + foot[0], 0.05, "leg " + leg + " slides after " + s);
				}
			}
		}
	}

	/** The end of each leg is where the foot is said to be, and no leg is torn off. */
	@Test
	void theLegsHoldTogether() {
		for (double steps = 0; steps < 2; steps += 0.01) {
			Elephant.Pin[] pins = Elephant.pose(steps, 0);
			double[][] feet = Elephant.feet(steps);
			for (int leg = 0; leg < 4; leg++) {
				Elephant.Pin thigh = pins[9 + leg * 3], shin = pins[10 + leg * 3], foot = pins[11 + leg * 3];
				assertEquals(10.0, Math.hypot(shin.a() - thigh.a(), shin.h() - thigh.h()), 1.0E-6);
				assertEquals(7.4, Math.hypot(foot.a() - shin.a(), foot.h() - shin.h()), 1.0E-6);
				assertEquals(feet[leg][0], foot.a(), 0.06, "leg " + leg + " at " + steps);
				assertTrue(foot.h() > 2.6 && foot.h() < 6, "an ankle at " + foot.h());
				if (feet[leg][2] >= 0) {
					// How low the heel or the toes are, whichever is lower.
					double sole = foot.h() - 2.8 * Math.cos(foot.turn()) - 2.7 * Math.abs(Math.sin(foot.turn()));
					assertEquals(0, sole, 0.25, "leg " + leg + " is off the ground at " + steps);
				}
			}
			assertEquals(3, java.util.Arrays.stream(feet).filter(foot -> foot[2] >= 0).count(), 1, "he stands on three or two at " + steps);
		}
	}

	/** A place on him and a place in the world are the same place, whichever way it is asked and however he stands. */
	@Test
	void whereSomethingIsOnHimCanBeAskedBothWays() {
		for (double heading = -7; heading < 7; heading += 0.7) {
			for (double slope = -0.1; slope <= 0.1; slope += 0.05) {
				Vec3 on = new Vec3(9.8, 50.4, -1.2), back = Elephant.on(heading, slope, Elephant.place(heading, slope, on.x, on.y, on.z));
				assertEquals(0, on.distanceTo(back), 1.0E-9);
			}
		}
		assertEquals(1, Elephant.place(0, 0, 1, 0, 0).x, 1.0E-9);
		assertEquals(1, Elephant.place(0, 0, 0, 0, 1).z, 1.0E-9);
	}

	private static ElephantCastle.Body walk(ElephantCastle.Body m, int ticks, double along, double across, boolean up, boolean down) {
		for (int i = 0; i < ticks; i++) {
			ElephantCastle.step(m, along, across, up, down, false);
			assertFalse(ElephantCastle.blocked(m.a, m.h + 1.0E-4, m.b), "in a wall at " + m.a + " " + m.h + " " + m.b + " after " + i);
		}
		return m;
	}

	/** Up the rope from the road, in at the door and up every ladder to the top of the front tower. */
	@Test
	void everyFloorIsReached() {
		for (int side = -1; side <= 1; side += 2) {
			ElephantCastle.Body m = new ElephantCastle.Body(ElephantCastle.ROPE, 0.8, side * ElephantCastle.ROPE_OUT);
			walk(m, 240, 1, 0, false, false);
			assertTrue(m.h >= ElephantCastle.DECK - 0.01 && Math.abs(m.b) < 2.9, "not in the door: " + m.a + " " + m.h + " " + m.b);
			walk(m, 14, 0, -side, false, false);
			assertEquals(ElephantCastle.DECK, m.h, 0.01);
			assertTrue(Math.abs(m.b) < 1.8, "not through the door: " + m.b);
			// To the ladder on his left side and up it.
			go(m, -3.9, 0);
			go(m, -3.9, -1.7);
			walk(m, 90, 0, -1, false, false);
			go(m, 0, 0);
			assertEquals(ElephantCastle.WALK, m.h, 0.01);
			go(m, 3.2, 0);
			go(m, 3.2, -1.7);
			walk(m, 90, 0, -1, false, false);
			go(m, 6, 0);
			assertEquals(ElephantCastle.ROOM, m.h, 0.01);
			go(m, 7.8, 0);
			go(m, 7.8, -1.7);
			walk(m, 90, 0, -1, false, false);
			go(m, 5, 0);
			assertEquals(ElephantCastle.FRONT, m.h, 0.01);
		}
	}

	/** And down again: with a look at their feet at the head of each ladder, and out of the door on to the rope. */
	@Test
	void everyFloorIsLeftAgain() {
		ElephantCastle.Body m = new ElephantCastle.Body(5, ElephantCastle.FRONT, 0);
		double[][] ways = {{7.8, ElephantCastle.ROOM}, {3.2, ElephantCastle.WALK}, {-3.9, ElephantCastle.DECK}};
		for (double[] way : ways) {
			go(m, way[0], 0);
			go(m, way[0], -1.6);
			walk(m, 90, 0, -1, false, true);
			assertEquals(way[1], m.h, 0.35, "did not get down at " + way[0]);
			go(m, way[0], 0);
			assertEquals(way[1], m.h, 0.01);
		}
		go(m, ElephantCastle.ROPE, 0);
		walk(m, 260, 0, 1, false, false);
		assertTrue(ElephantCastle.foot(m) && m.h > 0 && Math.abs(m.b - ElephantCastle.ROPE_OUT) < 0.2, "not at the foot of the rope: " + m.a + " " + m.h + " " + m.b);
	}

	/** Walks to a place on the same floor. */
	private static void go(ElephantCastle.Body m, double a, double b) {
		for (int i = 0; i < 200 && Math.hypot(a - m.a, b - m.b) > 0.12; i++) {
			double far = Math.hypot(a - m.a, b - m.b), slow = Math.min(1, far * 2);
			ElephantCastle.step(m, (a - m.a) / far * slow, (b - m.b) / far * slow, false, false, false);
		}
		assertEquals(0, Math.hypot(a - m.a, b - m.b), 0.3, "did not get to " + a + " " + b + " but to " + m.a + " " + m.h + " " + m.b);
	}

	/** From the gallery of one to the gallery of the next, which goes beside him half a castle further on. */
	@Test
	void theNextCastleIsAJumpAway() {
		for (double turn : new double[] {-0.12, 0, 0.12}) {
			ElephantCastle.Body m = new ElephantCastle.Body(10, ElephantCastle.WALK, 1.6);
			walk(m, 3, 0, 0, false, false);
			boolean over = false;
			double lowest = m.h;
			for (int i = 0; i < 40 && !over; i++) {
				ElephantCastle.step(m, 0, 1, i == 2, false, true);
				lowest = Math.min(lowest, m.h);
				// The next one, 21.75 blocks on and 7.2 to the side.
				Vec3 on = Elephant.on(turn, 0, new Vec3(m.a - 21.75, m.h, m.b - 7.2));
				over = i > 4 && m.b > 3 && ElephantCastle.inside(on.x, on.y, on.z);
			}
			assertTrue(over, "fell short: " + m.a + " " + m.h + " " + m.b);
			assertTrue(lowest > ElephantCastle.WALK - 0.3, "came in too low: " + lowest);
		}
	}

	/** Nobody walks off the floor of a castle without a jump: every edge has a wall, a parapet or a rail. */
	@Test
	void nobodyWalksOutOfIt() {
		for (double way = 0; way < Math.PI * 2; way += Math.PI / 16) {
			for (double[] from : new double[][] {{0, ElephantCastle.WALK}, {-8, ElephantCastle.WALK}, {6, ElephantCastle.WALK}, {-7.5, ElephantCastle.REAR}, {5, ElephantCastle.FRONT}, {6, ElephantCastle.ROOM}}) {
				ElephantCastle.Body m = new ElephantCastle.Body(from[0], from[1], 0);
				for (int i = 0; i < 200; i++) {
					ElephantCastle.step(m, Math.cos(way), Math.sin(way), false, false, false);
				}
				boolean gallery = m.h > ElephantCastle.WALK - 0.1 && m.h < ElephantCastle.WALK + 0.1;
				assertTrue(ElephantCastle.inside(m.a, m.h, m.b) || gallery, "walked out at " + m.a + " " + m.h + " " + m.b + " going " + way);
			}
		}
	}

	@Test
	void somebodyWhoComesInThroughAWallFindsRoom() {
		for (double a = -13; a < 11; a += 0.5) {
			for (double h = 43; h < 68; h += 1.5) {
				Vec3 at = ElephantCastle.room(a, h, 2.3);
				assertFalse(ElephantCastle.blocked(at.x, at.y + 0.001, at.z));
				assertTrue(ElephantCastle.inside(at.x, at.y, at.z));
			}
		}
	}
}
