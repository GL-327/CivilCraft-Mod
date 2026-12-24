package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class ComebackTest {
	@Test
	void theFlagGivesBackHealthAndNeverTakesAny() {
		assertEquals(18, Comeback.health(4, 18, 20));
		assertEquals(15, Comeback.health(15, 9, 20), "healthier than at the flag");
	}

	@Test
	void nobodyGetsMoreThanTheyCanHaveNow() {
		assertEquals(20, Comeback.health(4, 34, 20), "they had more hearts when they planted it");
	}

	@Test
	void theSecondsRunDownToNothing() {
		assertEquals(20, Comeback.seconds(0));
		assertEquals(20, Comeback.seconds(19));
		assertEquals(19, Comeback.seconds(20));
		assertEquals(1, Comeback.seconds(Comeback.STANDS - 1));
		assertEquals(0, Comeback.seconds(Comeback.STANDS));
	}

	@Test
	void theClothFliesFirstAndFoldsUpInTheEnd() {
		for (int age = 0; age <= Comeback.STANDS - 100; age++) {
			assertEquals(0, Comeback.strip(2, age).drop(), 1e-9);
			assertTrue(Math.abs(Comeback.strip(0, age).swing()) <= 9 && Math.abs(Comeback.strip(2, age).swing()) <= 27);
		}
		assertTrue(Comeback.strip(2, Comeback.STANDS).drop() > 0.1);
		assertTrue(Comeback.strip(0, Comeback.STANDS).swing() > 45 && Comeback.strip(1, Comeback.STANDS).swing() < -45);
	}
}
