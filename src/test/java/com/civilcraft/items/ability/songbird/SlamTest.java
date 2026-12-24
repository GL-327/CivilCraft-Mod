package com.civilcraft.items.ability.songbird;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.core.config.Config;
import com.civilcraft.items.Maces;
import org.junit.jupiter.api.Test;

class SlamTest {
	private static final Config DEFAULTS = new Config();

	private static double crouched(double fallen) {
		return Slam.crouchedPercent(fallen, Maces.LEAST_FALL, Maces.PERCENT_A_BLOCK, DEFAULTS.songbirdSmashMultiplier, DEFAULTS.songbirdSmashMost);
	}

	private static double miss(double fallen) {
		return Slam.missShare(fallen, DEFAULTS.songbirdMissGrace, DEFAULTS.songbirdMissLethal);
	}

	@Test
	void aCrouchedSlamHitsFarHarderThanAPlainOneForTheSameFall() {
		for (double fallen : new double[] {3, 6, 12, 20, 30}) {
			assertTrue(crouched(fallen) >= 2 * Maces.bonusPercent(fallen), fallen + " blocks");
		}
		assertTrue(crouched(20) > 4 * Maces.bonusPercent(20));
	}

	@Test
	void theCrouchedBonusStartsWhereTheMaceDoesAndStopsAtTheMost() {
		assertEquals(0, crouched(Maces.LEAST_FALL - 0.1));
		assertTrue(crouched(Maces.LEAST_FALL) > 0);
		assertEquals(crouched(DEFAULTS.songbirdSmashMost), crouched(DEFAULTS.songbirdSmashMost * 3), 1e-9);
	}

	@Test
	void aMultiplierBelowOneNeverMakesTheSlamWeakerThanThePlainBonus() {
		assertEquals(Maces.bonusPercent(8), Slam.crouchedPercent(8, Maces.LEAST_FALL, Maces.PERCENT_A_BLOCK, 0.2, Maces.MOST_FALL));
	}

	@Test
	void aMissCostsNothingInTheGraceAndEverythingByTheLethalHeight() {
		assertEquals(0, miss(DEFAULTS.songbirdMissGrace));
		assertEquals(0, miss(2));
		assertTrue(miss(DEFAULTS.songbirdMissLethal) >= 1);
		assertTrue(miss(8) < 0.5, "eight blocks should hurt and not kill: " + miss(8));
	}

	@Test
	void aMissGetsWorseTheFurtherItFalls() {
		double last = 0;
		for (double fallen = 5; fallen <= 22; fallen += 1) {
			double now = miss(fallen);
			assertTrue(now > last, "at " + fallen);
			last = now;
		}
	}

	@Test
	void aMissIsLethalFromAboutTwelveToFifteenBlocksOnTopOfTheFallItself() {
		// The game's own damage for the fall is (fallen - 3) of a 20 point bar, and the miss comes on top of it.
		for (double fallen : new double[] {12, 13, 14, 15}) {
			assertTrue(miss(fallen) + (fallen - 3) / 20 >= 1, fallen + " blocks");
		}
		assertTrue(miss(9) + 6.0 / 20 < 1, "nine blocks should leave somebody alive");
	}

	@Test
	void aSoftLandingTakesTheMissWithIt() {
		assertEquals(0, Slam.landingShare(0, 20));
		assertEquals(0.2, Slam.landingShare(3.4, 20), 1e-9);
		assertEquals(1, Slam.landingShare(17, 20), 1e-9);
		assertEquals(1, Slam.landingShare(40, 20), 1e-9);
		assertEquals(0, Slam.landingShare(5, 2));
	}

	@Test
	void divingNeedsAirCrouchingAFallAndNothingHoldingYouUp() {
		assertTrue(Slam.diving(true, true, -0.4, false));
		assertFalse(Slam.diving(false, true, -0.4, false), "on the ground");
		assertFalse(Slam.diving(true, false, -0.4, false), "standing");
		assertFalse(Slam.diving(true, true, 0.3, false), "still going up");
		assertFalse(Slam.diving(true, true, -0.4, true), "water, a ladder, wings or flight");
	}

	@Test
	void theDiveSpeedsUpAndStopsAtTheCap() {
		double speed = -0.5;
		double cap = 70.0 / 20;
		for (int i = 0; i < 100; i++) {
			double next = Slam.dive(speed, cap);
			assertTrue(next <= speed, "tick " + i);
			speed = next;
		}
		assertEquals(-cap, speed, 1e-9);
		assertEquals(-5.0, Slam.dive(-5.0, cap), "a fall already faster than the cap is left as it is");
		assertEquals(0.4, Slam.dive(0.4, cap), "going up is left alone");
	}

	@Test
	void theLaunchGoesAboutAsHighAsAsked() {
		for (double height : new double[] {8, 12, 14, 18}) {
			assertEquals(height, Slam.apex(Slam.launchSpeed(height)), 0.15, height + " blocks");
		}
	}
}
