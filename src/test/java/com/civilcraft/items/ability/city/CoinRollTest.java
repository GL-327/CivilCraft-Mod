package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class CoinRollTest {
	private static CoinRoll east() {
		return new CoinRoll(0, 64, 0, 1, 0);
	}

	private static int roll(CoinRoll coin, CoinRoll.Ground ground) {
		int ticks = 0;
		while (coin.roll(ground)) {
			assertTrue(++ticks < 500, "it has to come to an end");
		}
		return ticks;
	}

	@Test
	void itRollsTwentyBlocksAndGrowsTallerThanAPlayer() {
		CoinRoll coin = east();
		assertTrue(coin.radius() * 2 < 0.5);
		int ticks = roll(coin, (x, z, near) -> 64);
		assertEquals(20, coin.run(), 1e-6);
		assertTrue(coin.radius() * 2 > 1.8);
		assertTrue(ticks > 20 && ticks < 50, "ticks " + ticks);
		assertFalse(coin.walled());
	}

	@Test
	void itNeverSlips() {
		CoinRoll coin = east();
		double x = 0, turn = 0, r = coin.radius();
		while (coin.roll((a, b, near) -> 64)) {
			assertEquals(coin.x() - x, Math.toRadians(coin.turn() - turn) * r, 1e-9);
			x = coin.x();
			turn = coin.turn();
			r = coin.radius();
		}
	}

	@Test
	void itGoesUpAStepDownALedgeAndStopsInFrontOfAWall() {
		CoinRoll coin = east();
		roll(coin, (x, z, near) -> x < 5 ? 64 : x < 9 ? 65 : 62);
		assertEquals(20, coin.run(), 1e-6);
		assertEquals(62, coin.y(), 1e-9);
		CoinRoll wall = east();
		roll(wall, (x, z, near) -> x < 12 ? 64 : 67);
		assertTrue(wall.walled());
		assertTrue(wall.x() + wall.radius() < 12.9 && wall.x() > 9, "at " + wall.x());
	}

	@Test
	void itDoesNotRollOverNothing() {
		CoinRoll coin = east();
		roll(coin, (x, z, near) -> x < 6 ? 64 : Double.NaN);
		assertTrue(coin.x() < 6);
		assertFalse(coin.walled());
	}

	@Test
	void itMeetsWhatStandsInItsWay() {
		CoinRoll coin = east();
		while (coin.run() < 10) {
			coin.roll((x, z, near) -> 64);
		}
		assertTrue(coin.meets(coin.x() + 1, 64, 0.2, 1.8, 0.3));
		assertFalse(coin.meets(coin.x() + 1, 64, 1.5, 1.8, 0.3), "beside it");
		assertFalse(coin.meets(coin.x() - 3, 64, 0, 1.8, 0.3), "behind it");
		assertFalse(coin.meets(coin.x(), 67, 0, 1.8, 0.3), "over it");
		// It rolls east, so south is on its right.
		assertTrue(coin.side(coin.x(), 1) > 0);
	}

	@Test
	void itFallsOverAndRingsFasterAndFaster() {
		assertEquals(0, CoinRoll.lean(0));
		assertEquals(90, CoinRoll.lean(CoinRoll.FALLS), 1e-9);
		int early = 0, late = 0;
		for (int tick = 1; tick <= CoinRoll.FALLS; tick++) {
			assertTrue(CoinRoll.lean(tick) > CoinRoll.lean(tick - 1));
			if (CoinRoll.rings(tick)) {
				if (tick <= CoinRoll.FALLS / 2) {
					early++;
				} else {
					late++;
				}
			}
		}
		assertTrue(late > early && early > 0);
	}
}
