package com.civilcraft.items.ability;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class PressTest {
	@Test
	void aHeldButtonIsOnePressHoweverLongItIsHeld() {
		Press press = new Press();
		press.spent("flag", 100);
		for (long tick = 100; tick < 200; tick += 4) {
			assertTrue(press.goesOn("flag", tick));
		}
	}

	@Test
	void afterLettingGoEveryClickCounts() {
		Press press = new Press();
		press.spent("flag", 100);
		assertTrue(press.goesOn("flag", 104));
		assertFalse(press.goesOn("flag", 140));
		assertFalse(press.goesOn("flag", 142), "clicking fast is not holding");
	}

	@Test
	void anotherThingInTheHandIsAnotherPress() {
		Press press = new Press();
		press.spent("bell", 100);
		assertFalse(press.goesOn("coin", 103));
	}

	@Test
	void aPressThatDidNothingIsNotSpent() {
		assertFalse(new Press().goesOn("flag", 0));
	}
}
