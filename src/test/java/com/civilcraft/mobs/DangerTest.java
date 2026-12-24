package com.civilcraft.mobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import net.minecraft.util.RandomSource;
import org.junit.jupiter.api.Test;

class DangerTest {
	@Test
	void ringsStartWhereTheDesignSays() {
		assertEquals(0, Danger.ring(0).index());
		assertEquals(0, Danger.ring(399.9).index());
		assertEquals(1, Danger.ring(400).index());
		assertEquals(1, Danger.ring(1_499).index());
		assertEquals(2, Danger.ring(1_500).index());
		assertEquals(3, Danger.ring(3_000).index());
		assertEquals(4, Danger.ring(6_000).index());
		assertEquals(4, Danger.ring(50_000).index());
	}

	@Test
	void levelsStayInsideTheRing() {
		RandomSource random = RandomSource.create(1);
		for (int i = 0; i < 2_000; i++) {
			double distance = random.nextDouble() * 12_000;
			Danger.Ring ring = Danger.ring(distance);
			int level = Danger.level(distance, random);
			assertTrue(level >= ring.minLevel() && level <= ring.maxLevel(), distance + " gave level " + level);
		}
		assertEquals(1, Danger.level(100, random));
	}

	@Test
	void levelsRiseAcrossARing() {
		RandomSource random = RandomSource.create(2);
		double nearEdge = 0, farEdge = 0;
		for (int i = 0; i < 500; i++) {
			nearEdge += Danger.level(1_550, random);
			farEdge += Danger.level(2_950, random);
		}
		assertTrue(farEdge > nearEdge + 500 * 8);
	}

	@Test
	void onlyTheCapitolLandsAreCalm() {
		assertTrue(Danger.inCapitolLands(0));
		assertTrue(Danger.inCapitolLands(399));
		assertFalse(Danger.inCapitolLands(400));
	}
}
