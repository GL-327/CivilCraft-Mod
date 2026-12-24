package com.civilcraft.fishing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class FightScaleTest {
	@Test
	void nothingChangesAtOrBelowTheCreaturesLevel() {
		assertEquals(1, FightScale.hp(10, 10));
		assertEquals(1, FightScale.hp(3, 20));
		assertEquals(1, FightScale.damage(3, 20));
		assertEquals(1, FightScale.reward(3, 20));
	}

	@Test
	void skillRaisesHealthDamageAndPayTogetherUpToACap() {
		assertEquals(1.4, FightScale.hp(20, 10), 1e-9);
		assertEquals(1.2, FightScale.damage(20, 10), 1e-9);
		assertEquals(1.3, FightScale.reward(20, 10), 1e-9);
		assertEquals(FightScale.HP_CAP, FightScale.hp(100, 1));
		assertEquals(FightScale.DAMAGE_CAP, FightScale.damage(100, 1));
		assertEquals(FightScale.REWARD_CAP, FightScale.reward(100, 1));
	}

	@Test
	void theCreatureGrowsHarderFasterThanItPaysNothingExtra() {
		for (int level = 1; level <= 60; level++) {
			assertTrue(FightScale.hp(level, 1) >= FightScale.hp(level - 1 < 1 ? 1 : level - 1, 1));
			assertTrue(FightScale.reward(level, 1) <= FightScale.hp(level, 1) + 0.5, "pay should not outrun the toughness by much");
		}
	}
}
