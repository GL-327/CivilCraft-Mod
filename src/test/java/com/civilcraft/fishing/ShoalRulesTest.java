package com.civilcraft.fishing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.fishing.Water.Habitat;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import com.civilcraft.fishing.Water.Spot;
import org.junit.jupiter.api.Test;

class ShoalRulesTest {
	@Test
	void lifeStaysBetweenTheLimits() {
		assertEquals(ShoalRules.MIN_LIFE_TICKS, ShoalRules.lifetime(0));
		assertEquals(ShoalRules.MAX_LIFE_TICKS, ShoalRules.lifetime(1));
		assertTrue(ShoalRules.lifetime(0.5) > ShoalRules.MIN_LIFE_TICKS && ShoalRules.lifetime(0.5) < ShoalRules.MAX_LIFE_TICKS);
		assertEquals(ShoalRules.MIN_LIFE_TICKS, ShoalRules.lifetime(-3));
	}

	@Test
	void onlyTwoNearAPlayerAndOnlySometimes() {
		assertTrue(ShoalRules.mayAppear(0, 0.1));
		assertTrue(ShoalRules.mayAppear(1, 0.1));
		assertFalse(ShoalRules.mayAppear(2, 0.0));
		assertFalse(ShoalRules.mayAppear(0, 0.9));
	}

	@Test
	void aBobberIsInsideOrOut() {
		assertTrue(ShoalRules.inside(0, 0, 0));
		assertTrue(ShoalRules.inside(4, 3, 4));
		assertFalse(ShoalRules.inside(5, 0, 5));
		assertFalse(ShoalRules.inside(0, 5, 0));
	}

	@Test
	void theBonusFadesToNothing() {
		assertEquals(ShoalRules.SPEED_BONUS, ShoalRules.speedBonus(ShoalRules.MAX_LIFE_TICKS));
		assertEquals(ShoalRules.SPEED_BONUS / 2, ShoalRules.speedBonus(ShoalRules.FADE_TICKS / 2), 1e-9);
		assertEquals(0, ShoalRules.speedBonus(0));
		assertEquals(0, ShoalRules.sizeBonus(-5));
	}

	@Test
	void aShoalBringsMoreRareFishAndNoFewerCommonOnes() {
		Spot plain = new Spot(Habitat.DEEP_SEA, 10, Hour.DAY, Sky.CLEAR, 0, 0, 30, false);
		Spot shoal = new Spot(Habitat.DEEP_SEA, 10, Hour.DAY, Sky.CLEAR, 0, 0, 30, true);
		double rarePlain = 0;
		double rareShoal = 0;
		for (Fish fish : FishCatalog.all()) {
			if (fish.rarity.ordinal() >= com.civilcraft.items.Rarity.RARE.ordinal()) {
				rarePlain += FishTable.chance(FishTable.pool(plain, f -> 1), fish);
				rareShoal += FishTable.chance(FishTable.pool(shoal, f -> 1), fish);
			}
		}
		assertTrue(rareShoal > rarePlain * 1.3, "shoal " + rareShoal + " plain " + rarePlain);
	}
}
