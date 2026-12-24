package com.civilcraft.world.travel;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class TpaRulesTest {
	@Test
	void aRequestExpiresAtTheTimeout() {
		assertFalse(TpaRules.expired(100, 100 + 59 * 20, 60));
		assertTrue(TpaRules.expired(100, 100 + 60 * 20, 60));
	}

	@Test
	void theCooldownRoundsUpAndEnds() {
		assertEquals(0, TpaRules.secondsLeft(200, 200));
		assertEquals(0, TpaRules.secondsLeft(200, 300));
		assertEquals(1, TpaRules.secondsLeft(201, 200));
		assertEquals(2, TpaRules.secondsLeft(240, 200));
		assertEquals(120, TpaRules.secondsLeft(2400, 0));
	}

	@Test
	void smallDriftIsStillButAStepIsMoving() {
		assertFalse(TpaRules.moved(0.1, 0, 0.1));
		assertFalse(TpaRules.moved(0, 0, 0));
		assertTrue(TpaRules.moved(0.5, 0, 0));
		assertTrue(TpaRules.moved(0, 1, 0));
	}

	@Test
	void onlyLosingHealthCountsAsHurt() {
		assertTrue(TpaRules.hurt(20f, 19.5f));
		assertFalse(TpaRules.hurt(20f, 20f));
		assertFalse(TpaRules.hurt(10f, 12f));
	}

	@Test
	void travelIsBlockedInAFightInACopyOrInTheCells() {
		assertNull(TpaRules.blocker(false, false, false));
		assertEquals("in a fight", TpaRules.blocker(true, true, true));
		assertEquals("inside a copy", TpaRules.blocker(false, true, true));
		assertEquals("held in the Capitol cells", TpaRules.blocker(false, false, true));
	}
}
