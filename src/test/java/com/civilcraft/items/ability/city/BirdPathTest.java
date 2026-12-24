package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.ability.city.BirdPath.Spot;
import org.junit.jupiter.api.Test;

class BirdPathTest {
	@Test
	void itLeavesTheHandAndIsGoneAtTheTop() {
		Spot hand = BirdPath.leaves(0), sky = BirdPath.leaves(1);
		assertTrue(Math.hypot(hand.ahead(), hand.right()) < 0.6 && hand.up() > 0.8 && hand.size() > 0.2);
		assertTrue(sky.up() > 5);
		assertEquals(0, sky.size(), 1e-9);
	}

	@Test
	void itComesOutOfNothingAndEndsInFrontOfTheChest() {
		assertEquals(0, BirdPath.comes(0).size(), 1e-9);
		Spot there = BirdPath.comes(1);
		assertEquals(1, there.size(), 1e-9);
		assertTrue(there.ahead() < 1.3 && there.up() > 1 && there.up() < 1.5);
	}

	@Test
	void itFliesWithoutJumps() {
		for (int i = 1; i <= 24; i++) {
			for (boolean away : new boolean[] {true, false}) {
				Spot a = away ? BirdPath.leaves((i - 1) / 24.0) : BirdPath.comes((i - 1) / 24.0), b = away ? BirdPath.leaves(i / 24.0) : BirdPath.comes(i / 24.0);
				assertTrue(Math.hypot(Math.hypot(b.ahead() - a.ahead(), b.right() - a.right()), b.up() - a.up()) < 1, "step " + i);
				assertTrue(b.up() > 0.5);
			}
		}
	}
}
