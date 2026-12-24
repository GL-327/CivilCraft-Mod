package com.civilcraft.items.ability.survey;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Random;
import org.junit.jupiter.api.Test;

class TracerTest {
	private static final double EPS = 1e-9;

	@Test
	void theErrorGrowsWithDistanceBetweenAFloorAndACeiling() {
		assertEquals(Tracer.MIN_ERROR, Tracer.errorDegrees(0), EPS);
		assertTrue(Tracer.errorDegrees(200) > Tracer.errorDegrees(100));
		assertEquals(Tracer.MAX_ERROR, Tracer.errorDegrees(100_000), EPS);
	}

	@Test
	void withNoRollTheHeadingPointsStraightAtTheTarget() {
		double[] heading = Tracer.heading(30, 40, 50, 0);
		assertEquals(0.6, heading[0], 1e-9);
		assertEquals(0.8, heading[1], 1e-9);
	}

	@Test
	void theHeadingStaysWithinTheErrorOfTheTrueBearing() {
		Random random = new Random(7);
		double bearing = Math.atan2(-120, 200);
		double distance = Math.hypot(200, -120);
		double most = Math.toRadians(Tracer.errorDegrees(distance));
		for (int i = 0; i < 500; i++) {
			double[] heading = Tracer.heading(200, -120, distance, random.nextDouble() * 2 - 1);
			assertEquals(1, Math.hypot(heading[0], heading[1]), 1e-9);
			double off = Math.abs(Math.atan2(heading[1], heading[0]) - bearing);
			assertTrue(off <= most + 1e-9, "off by " + off);
		}
	}

	@Test
	void aWideRollIsClamped() {
		double[] clamped = Tracer.heading(10, 0, 10, 9);
		double[] edge = Tracer.heading(10, 0, 10, 1);
		assertEquals(edge[0], clamped[0], EPS);
		assertEquals(edge[1], clamped[1], EPS);
	}

	@Test
	void itFliesAShortWayAndNeverPastTheTarget() {
		assertEquals(Tracer.FLIGHT, Tracer.flight(500), EPS);
		assertEquals(9, Tracer.flight(9), EPS);
		assertEquals(0, Tracer.flight(-3), EPS);
	}

	@Test
	void itBreaksOnAboutOneLandingInFive() {
		assertTrue(Tracer.breaks(0));
		assertTrue(Tracer.breaks(0.19));
		assertFalse(Tracer.breaks(0.2));
		assertFalse(Tracer.breaks(0.99));
		Random random = new Random(11);
		int broke = 0;
		for (int i = 0; i < 10_000; i++) {
			if (Tracer.breaks(random.nextDouble())) {
				broke++;
			}
		}
		assertEquals(0.2, broke / 10_000.0, 0.02);
	}

	@Test
	void anEligibleTargetHasNoRefusal() {
		assertNull(Tracer.refusal(true, true, false, false));
	}

	@Test
	void eachBarSaysSoInTurn() {
		assertEquals("That is your own file.", Tracer.refusal(true, true, false, true));
		assertTrue(Tracer.refusal(false, false, false, false).contains("nobody on site"));
		assertTrue(Tracer.refusal(true, false, false, false).contains("another world"));
		assertTrue(Tracer.refusal(true, true, true, false).contains("Capitol"));
	}

	@Test
	void namesAreTrimmedAndCheckedLikeAccountNames() {
		assertEquals("Steve_1", Tracer.cleanName("  Steve_1 "));
		assertEquals("", Tracer.cleanName("two words"));
		assertEquals("", Tracer.cleanName("a".repeat(17)));
		assertEquals("", Tracer.cleanName(""));
	}
}
