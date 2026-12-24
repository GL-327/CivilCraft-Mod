package com.civilcraft.mobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.warp.Warp;
import net.minecraft.util.RandomSource;
import org.junit.jupiter.api.Test;

class TierOddsTest {
	private static final int ROLLS = 100_000;

	private static double rate(double warp, int cap) {
		RandomSource random = RandomSource.create(11);
		int tiered = 0;
		for (int i = 0; i < ROLLS; i++) {
			tiered += TierOdds.roll(warp, cap, false, 0, random) > 0 ? 1 : 0;
		}
		return tiered / (double) ROLLS;
	}

	private static int highest(double warp) {
		RandomSource random = RandomSource.create(12);
		int top = 0;
		for (int i = 0; i < ROLLS * 2; i++) {
			top = Math.max(top, TierOdds.roll(warp, MobTiers.MAX, false, 0, random));
		}
		return top;
	}

	@Test
	void awayFromWarpItIsALowFlatChanceOfALowTier() {
		assertEquals(TierOdds.FLAT_CHANCE, TierOdds.chance(0), 1e-9);
		assertEquals(TierOdds.FLAT_CHANCE, rate(0, MobTiers.MAX), 0.005);
		assertEquals(TierOdds.FLAT_MAX, highest(0));
	}

	@Test
	void warpRaisesBothTheChanceAndTheHighestTier() {
		double lastChance = 0;
		int lastCeiling = 0;
		for (int warp = 0; warp <= 100; warp += 5) {
			assertTrue(TierOdds.chance(warp) >= lastChance, "chance at " + warp);
			assertTrue(TierOdds.ceiling(warp) >= lastCeiling, "ceiling at " + warp);
			lastChance = TierOdds.chance(warp);
			lastCeiling = TierOdds.ceiling(warp);
		}
		assertEquals(TierOdds.FULL_CHANCE, TierOdds.chance(100), 1e-9);
		assertEquals(TierOdds.FULL_CHANCE, rate(100, MobTiers.MAX), 0.01);
		assertTrue(rate(50, MobTiers.MAX) > rate(0, MobTiers.MAX) * 3);
	}

	@Test
	void theThreeNewTiersNeedWarpSeventyFiveOrMore() {
		assertEquals(MobTiers.BASE_MAX, TierOdds.ceiling(Warp.BEYOND - 0.5));
		assertEquals(MobTiers.BASE_MAX + 1, TierOdds.ceiling(Warp.BEYOND));
		assertEquals(MobTiers.MAX, TierOdds.ceiling(100));
		assertEquals(MobTiers.BASE_MAX, highest(Warp.BEYOND - 1));
		assertEquals(MobTiers.MAX, highest(100));
		for (double warp = 0; warp < Warp.BEYOND; warp += 5) {
			assertTrue(TierOdds.ceiling(warp) <= MobTiers.BASE_MAX, "ceiling at " + warp);
		}
	}

	@Test
	void theCapitolNeverRollsAndSpawnersStayLow() {
		RandomSource random = RandomSource.create(13);
		for (int i = 0; i < 20_000; i++) {
			assertEquals(0, TierOdds.roll(100, MobTiers.MAX, true, 1, random));
			assertTrue(TierOdds.roll(100, 1, false, 0, random) <= 1);
			assertEquals(0, TierOdds.roll(100, 0, false, 1, random));
		}
	}

	@Test
	void seasonsAndEventsAddToTheChance() {
		RandomSource random = RandomSource.create(14);
		int plain = 0, hunted = 0;
		for (int i = 0; i < ROLLS; i++) {
			plain += TierOdds.roll(0, MobTiers.MAX, false, 0, random) > 0 ? 1 : 0;
			hunted += TierOdds.roll(0, MobTiers.MAX, false, 0.1, random) > 0 ? 1 : 0;
		}
		assertEquals(0.1, (hunted - plain) / (double) ROLLS, 0.01);
	}
}
