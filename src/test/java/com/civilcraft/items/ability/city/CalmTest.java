package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.UUID;
import org.junit.jupiter.api.Test;

class CalmTest {
	private static final UUID A = new UUID(0, 1);
	private static final UUID BOSS = new UUID(0, 2);

	@Test
	void fourSecondsForMostAndOneForABoss() {
		Calm calm = new Calm();
		calm.calm(A, false);
		calm.calm(BOSS, true);
		assertTrue(calm.isCalm(A, 79) && calm.isCalm(BOSS, 19));
		assertFalse(calm.isCalm(BOSS, 20));
		assertFalse(calm.isCalm(A, 80));
		assertTrue(calm.goesOn(79));
		assertFalse(calm.goesOn(80));
		assertEquals(2, calm.count());
	}

	@Test
	void aBlowWakesTheOneItHitsAndNobodyElse() {
		Calm calm = new Calm();
		calm.calm(A, false);
		calm.calm(BOSS, true);
		assertTrue(calm.wake(A, 5));
		assertFalse(calm.wake(A, 6), "it is awake already");
		assertFalse(calm.isCalm(A, 6));
		assertTrue(calm.isCalm(BOSS, 6));
	}

	@Test
	void strangersWereNeverCalm() {
		assertFalse(new Calm().isCalm(A, 0));
	}
}
