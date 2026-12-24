package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.ability.city.Breakfast.Bacon;
import org.junit.jupiter.api.Test;

class BreakfastTest {
	@Test
	void theBaconFallsIntoThePanAndEndsAtTheMouth() {
		assertTrue(Breakfast.at(0).up() > 1);
		assertEquals(0, Breakfast.at(10).up(), 1e-9);
		assertEquals(0, Breakfast.at(50).along(), 1e-9);
		assertEquals(1, Breakfast.at(Breakfast.DONE).along(), 1e-9);
	}

	@Test
	void itTurnsOverOnceAndLiesOnItsOtherSide() {
		assertEquals(0, Breakfast.at(20).turn() % 360, 1e-9);
		assertEquals(180, Breakfast.at(45).turn() % 360, 1e-9);
		assertFalse(Breakfast.cooked(20));
		assertTrue(Breakfast.cooked(45));
	}

	@Test
	void itNeverJumps() {
		Bacon last = Breakfast.at(0);
		for (int tick = 1; tick <= Breakfast.DONE; tick++) {
			Bacon now = Breakfast.at(tick);
			assertTrue(Math.abs(now.up() - last.up()) < 0.4 && now.along() - last.along() < 0.2, "tick " + tick);
			assertTrue(now.up() > -1e-9);
			assertFalse(Breakfast.fries(tick) && now.up() > 1e-9);
			last = now;
		}
	}

	@Test
	void threeSeconds() {
		assertEquals(3, Breakfast.seconds(0));
		assertEquals(2, Breakfast.seconds(20));
		assertEquals(1, Breakfast.seconds(59));
		assertEquals(0, Breakfast.seconds(60));
	}
}
