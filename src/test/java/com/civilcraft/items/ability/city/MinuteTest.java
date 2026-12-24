package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class MinuteTest {
	@Test
	void aWholeMinutePassesAndNotATickMore() {
		int ticks = 0;
		for (int age = 0; age < Minute.SHORT; age++) {
			assertTrue(Minute.extra(age) >= 0);
			ticks += Minute.extra(age) + 1;
		}
		assertEquals(Minute.LONG, ticks);
	}

	@Test
	void nothingPassesOnceItIsOver() {
		assertEquals(0, Minute.extra(Minute.SHORT));
		assertEquals(1, Minute.passed(Minute.SHORT + 40));
	}

	@Test
	void theCogOnlyTurnsForward() {
		double before = 0;
		for (int age = 1; age <= Minute.SHORT; age++) {
			assertTrue(Minute.turn(age) > before);
			before = Minute.turn(age);
		}
		assertEquals(0, before % 360, 1e-6, "it stops as it began");
	}

	@Test
	void aPlantGetsAllItsChances() {
		int chances = 0;
		for (int age = 0; age < Minute.SHORT; age++) {
			chances += Minute.grows(age, 20) ? 1 : 0;
		}
		assertEquals(20, chances);
	}
}
