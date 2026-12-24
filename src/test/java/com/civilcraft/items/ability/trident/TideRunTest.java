package com.civilcraft.items.ability.trident;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class TideRunTest {
	private static final double TOP = 5;

	/** Mana spent by the end of this many seconds of holding, with the numbers the config starts with. */
	private static double spent(double seconds) {
		double sum = 0;
		for (int t = 0; t < seconds * 20; t++) {
			sum += TideRun.drain(t, 12, 1);
		}
		return sum;
	}

	@Test
	void goesFasterForAsLongAsItIsHeldAndThenStaysThere() {
		double last = 0;
		for (int t = 0; t <= TideRun.RAMP_TICKS; t++) {
			double now = TideRun.speed(t, TOP);
			assertTrue(now > last, "tick " + t);
			last = now;
		}
		assertEquals(TOP, last, 1e-9);
		assertEquals(TOP, TideRun.speed(10_000, TOP), 1e-9);
	}

	@Test
	void aTopSpeedBelowTheStartDoesNotRunBackwards() {
		assertEquals(TideRun.START_SPEED, TideRun.speed(60, 0.1), 1e-9);
	}

	@Test
	void theCostDoublesEverySecond() {
		for (int second = 0; second < 8; second++) {
			assertEquals(2, TideRun.drain((second + 1) * 20, 12, 1) / TideRun.drain(second * 20, 12, 1), 1e-9);
		}
		assertEquals(12, TideRun.drain(0, 12, 1) * 20, 1e-9);
	}

	@Test
	void waterMakesTheSameFlightCheaper() {
		assertTrue(TideRun.drain(80, 12, TideRun.WET) < TideRun.drain(80, 12, 1) / 2);
	}

	@Test
	void aBareManaBarBuysAShortHopAndADeepOneTheTopSpeed() {
		assertTrue(spent(2) < 100, "two seconds on a bare bar");
		assertTrue(spent(3) > 100, "three seconds on a bare bar");
		assertTrue(spent(6) < 1_200 && spent(6) > 800, "six seconds: " + spent(6));
		assertTrue(spent(9) > 7_000, "nine seconds: " + spent(9));
	}

	@Test
	void whatItHitsTakesMoreTheFasterItGoes() {
		assertTrue(TideRun.ram(TOP) > 2 * TideRun.ram(TideRun.START_SPEED));
		assertTrue(TideRun.landing(TOP) > TideRun.ram(TOP));
		assertTrue(TideRun.landingRadius(TOP) <= 9);
	}
}
