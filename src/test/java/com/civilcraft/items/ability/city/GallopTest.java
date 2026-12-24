package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class GallopTest {
	private static Gallop north(double length) {
		return new Gallop(0, 64, 0, 0, -1, length);
	}

	private static int run(Gallop gallop, Gallop.Ground ground) {
		int ticks = 0;
		while (gallop.stride(ground)) {
			ticks++;
		}
		return ticks;
	}

	@Test
	void sheRunsHerWholeWayOnFlatGround() {
		Gallop gallop = north(Gallop.BEHIND + Gallop.AHEAD);
		int ticks = run(gallop, (x, z, near) -> 64);
		assertEquals(Gallop.BEHIND + Gallop.AHEAD, gallop.run(), 1e-9);
		assertEquals(-32, gallop.z(), 1e-9);
		assertTrue(ticks > 30 && ticks < 40);
	}

	@Test
	void sheClimbsAHillAndStopsAtAWall() {
		Gallop hill = north(26);
		run(hill, (x, z, near) -> 64 + Math.floor(-z / 3));
		assertEquals(26, hill.run(), 1e-9);
		assertTrue(hill.y() > 71);
		Gallop wall = north(26);
		run(wall, (x, z, near) -> z < -10 ? 67 : 64);
		assertTrue(wall.run() <= 10 && wall.run() > 9);
	}

	@Test
	void sheDoesNotRunIntoADropOrOverNothing() {
		Gallop cliff = north(26);
		run(cliff, (x, z, near) -> z < -5 ? 50 : 64);
		assertTrue(cliff.run() <= 5);
		Gallop edge = north(26);
		run(edge, (x, z, near) -> z < -5 ? Double.NaN : 64);
		assertTrue(edge.run() <= 5);
	}

	@Test
	void herBackFollowsTheGroundWithoutJumps() {
		Gallop gallop = north(26);
		double before = gallop.y();
		while (gallop.stride((x, z, near) -> 64 + Math.floor(-z / 4))) {
			assertTrue(Math.abs(gallop.y() - before) <= 0.75 + 1e-9);
			before = gallop.y();
		}
	}

	@Test
	void sheMeetsWhatIsInFrontOfHerAndNotWhatStandsBeside() {
		Gallop gallop = north(26);
		gallop.stride((x, z, near) -> 64);
		assertTrue(gallop.meets(0, 64, -3.5, 1.8, 0.3));
		assertTrue(gallop.meets(1.4, 64, -1, 1.8, 0.3));
		assertFalse(gallop.meets(2.5, 64, -1, 1.8, 0.3), "beside her");
		assertFalse(gallop.meets(0, 64, -8, 1.8, 0.3), "too far ahead");
		assertFalse(gallop.meets(0, 64, 4, 1.8, 0.3), "behind her");
		assertFalse(gallop.meets(0, 70, -1, 1.8, 0.3), "over her");
	}

	@Test
	void whoIsOnHerRightIsThrownToTheRight() {
		Gallop gallop = north(26);
		// She runs north, so east is on her right.
		assertTrue(gallop.side(1, -2) > 0);
		assertTrue(gallop.side(-1, -2) < 0);
	}
}
