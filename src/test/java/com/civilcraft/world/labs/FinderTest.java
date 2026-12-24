package com.civilcraft.world.labs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

/** The finder points to the nearest lab or running doorway, flies a short way and breaks one time in five. */
class FinderTest {
	@Test
	void itPicksTheNearestWhetherLabOrDoorway() {
		List<Finder.Target> targets = List.of(new Finder.Target(2_000, 0, false), new Finder.Target(-300, 400, true), new Finder.Target(0, 5_000, false));
		assertEquals(targets.get(1), Finder.nearest(targets, 0, 0));
		assertEquals(targets.get(2), Finder.nearest(targets, 0, 4_000));
		assertNull(Finder.nearest(List.of(), 0, 0));
	}

	@Test
	void aFlightIsShortStraightAndNeverPastTheTarget() {
		double[] far = Finder.landing(0, 0, new Finder.Target(300, 400, false));
		assertEquals(Finder.FLIGHT, Math.hypot(far[0], far[1]), 1e-9);
		assertEquals(0.6, far[0] / Finder.FLIGHT, 1e-9);
		double[] close = Finder.landing(0, 0, new Finder.Target(3, 4, false));
		assertEquals(3, close[0], 1e-9);
		assertEquals(4, close[1], 1e-9);
	}

	@Test
	void itBreaksOneTimeInFive() {
		assertTrue(Finder.breaks(0.0));
		assertTrue(Finder.breaks(0.19));
		assertFalse(Finder.breaks(0.2));
		assertFalse(Finder.breaks(0.99));
	}
}
