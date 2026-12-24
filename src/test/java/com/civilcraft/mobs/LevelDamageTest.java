package com.civilcraft.mobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class LevelDamageTest {
	private static final double EPS = 1e-9;
	/** A zombie's vanilla hit on normal is 3 points, 15 HP. */
	private static final double ZOMBIE_HIT = 15;
	private static final double FRESH_HP = 100;

	@Test
	void levelOneIsUnchanged() {
		assertEquals(1, MobTiers.levelDamage(1), EPS);
		assertEquals(1, MobTiers.levelDamage(0), EPS);
	}

	@Test
	void meaningfulEarlySteeperLater() {
		assertTrue(MobTiers.levelDamage(10) > 2.5 && MobTiers.levelDamage(10) < 3.5);
		assertTrue(MobTiers.levelDamage(25) > 11 && MobTiers.levelDamage(25) < 16);
		assertTrue(MobTiers.levelDamage(60) > 75 && MobTiers.levelDamage(60) < 105);
		double last = 0;
		for (int level = 1; level <= 240; level += 10) {
			double step = MobTiers.levelDamage(level + 10) - MobTiers.levelDamage(level);
			assertTrue(step > last, "step at " + level);
			last = step;
		}
	}

	@Test
	void damageClimbsSlowerThanHealthAtTheTop() {
		for (int level = 50; level <= 80; level += 10) {
			assertTrue(MobTiers.levelDamage(level) < MobTiers.levelScale(level), "level " + level);
		}
		assertTrue(MobTiers.levelDamage(78) < 220);
	}

	@Test
	void tierMultipliesOnTopOfLevel() {
		assertEquals(MobTiers.levelDamage(30) * MobTiers.tier(4).damage(), MobTiers.damageScale(30, 4), EPS);
		assertEquals(MobTiers.levelDamage(30), MobTiers.damageScale(30, 0), EPS);
	}

	@Test
	void freshPlayersAreNotOneShotAwayFromWarp() {
		int level = 1 + SpawnLevel.ABOVE;
		double hit = ZOMBIE_HIT * MobTiers.damageScale(level, TierOdds.ceiling(0));
		assertTrue(hit < FRESH_HP, "a level " + level + " mob of the highest tier away from warp hits for " + hit);
	}

	/** A mob up to five levels over a player is a hard fight and not a wall, at every level there is. */
	@Test
	void fiveLevelsAboveIsAHardFairFight() {
		for (int level = 1; level <= 120; level++) {
			double hp = MobTiers.levelScale(level + SpawnLevel.ABOVE) / MobTiers.levelScale(level);
			double damage = MobTiers.levelDamage(level + SpawnLevel.ABOVE) / MobTiers.levelDamage(level);
			assertTrue(hp > 1 && hp <= 1.6, "hp x" + hp + " at level " + level);
			assertTrue(damage > 1 && damage <= 2.0, "damage x" + damage + " at level " + level);
			assertTrue(hp * damage <= 3.0, "a mob five levels up is x" + hp * damage + " as strong at level " + level);
		}
	}

	/** Each tier is a real step up on the one below and never a cliff. */
	@Test
	void everyTierIsAboutTwiceTheLastInStrength() {
		for (int tier = 2; tier <= MobTiers.MAX; tier++) {
			double now = MobTiers.tier(tier).hp() * MobTiers.tier(tier).damage();
			double before = MobTiers.tier(tier - 1).hp() * MobTiers.tier(tier - 1).damage();
			assertTrue(now / before >= 1.5 && now / before <= 2.3, "tier " + tier + " is x" + now / before + " the one below");
		}
	}
}
