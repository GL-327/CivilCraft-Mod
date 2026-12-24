package com.civilcraft.mobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import net.minecraft.util.RandomSource;
import org.junit.jupiter.api.Test;

class SpawnLevelTest {
	private static final double EPS = 1e-9;

	@Test
	void nobodyNearMeansNoTarget() {
		assertTrue(Double.isNaN(SpawnLevel.target(List.of())));
		assertTrue(Double.isNaN(SpawnLevel.target(List.of(new SpawnLevel.Near(40, SpawnLevel.RADIUS + 1)))));
	}

	@Test
	void onePlayerIsTheirOwnLevel() {
		assertEquals(17, SpawnLevel.target(List.of(new SpawnLevel.Near(17, 5))), EPS);
		assertEquals(17, SpawnLevel.target(List.of(new SpawnLevel.Near(17, 120))), EPS);
	}

	@Test
	void theStrongestCountsMostAndTheCloserCountMore() {
		double mixed = SpawnLevel.target(List.of(new SpawnLevel.Near(60, 10), new SpawnLevel.Near(1, 10)));
		assertTrue(mixed > 30.5 && mixed < 60, "between the average and the top: " + mixed);
		double newcomerClose = SpawnLevel.target(List.of(new SpawnLevel.Near(60, 120), new SpawnLevel.Near(1, 5)));
		double veteranClose = SpawnLevel.target(List.of(new SpawnLevel.Near(60, 5), new SpawnLevel.Near(1, 120)));
		assertTrue(newcomerClose < veteranClose);
	}

	@Test
	void weightFallsFromFullToEdge() {
		assertEquals(1, SpawnLevel.weight(0), EPS);
		assertEquals(1, SpawnLevel.weight(SpawnLevel.FULL_WEIGHT), EPS);
		assertEquals(SpawnLevel.EDGE_WEIGHT, SpawnLevel.weight(SpawnLevel.RADIUS), EPS);
	}

	@Test
	void withoutPlayersThePlaceDecides() {
		RandomSource random = RandomSource.create(4);
		for (int i = 0; i < 200; i++) {
			int level = SpawnLevel.pick(20, 10, 25, Double.NaN, random);
			assertTrue(level >= 20 - SpawnLevel.SPREAD && level <= 20 + SpawnLevel.SPREAD, "level " + level);
		}
	}

	@Test
	void playersPullTheLevelButNeverOutOfTheBand() {
		RandomSource random = RandomSource.create(5);
		long low = 0, high = 0;
		for (int i = 0; i < 500; i++) {
			int weak = SpawnLevel.pick(17.5, 10, 25, 1, random);
			int strong = SpawnLevel.pick(17.5, 10, 25, 80, random);
			assertTrue(weak >= 10 && weak <= 25);
			assertTrue(strong >= 10 && strong <= 25);
			low += weak;
			high += strong;
		}
		// A fresh file meets the floor of the ring and a full one meets its ceiling.
		assertEquals(10, low / 500.0, 0.01);
		assertEquals(25, high / 500.0, 0.01);
	}

	@Test
	void aMatchingPlayerMeetsMobsNearTheirLevel() {
		RandomSource random = RandomSource.create(6);
		long sum = 0;
		for (int i = 0; i < 1000; i++) {
			sum += SpawnLevel.pick(10, 10, 25, 22, random);
		}
		// 10 + 0.75 * (22 - 10) = 19, with an even spread around it.
		assertEquals(19, sum / 1000.0, 0.2);
	}

	@Test
	void anEmptyBandStillGivesItsFloor() {
		assertEquals(1, SpawnLevel.pick(1, 1, 1, 50, RandomSource.create(7)));
	}

	@Test
	void openMobsAreAtThePlayersLevelOrUpToFiveAbove() {
		RandomSource random = RandomSource.create(8);
		int[] seen = new int[SpawnLevel.ABOVE + 1];
		for (int i = 0; i < 20_000; i++) {
			int level = SpawnLevel.open(1, 30, 0, random);
			assertTrue(level >= 30 && level <= 30 + SpawnLevel.ABOVE, "level " + level);
			seen[level - 30]++;
		}
		for (int step = 1; step < seen.length; step++) {
			assertTrue(seen[step] > 0, "level +" + step + " never came up");
			assertTrue(seen[step] < seen[step - 1], "+" + step + " is not rarer than +" + (step - 1));
		}
		assertTrue(seen[0] > 20_000 * 0.3, "at their own level most often: " + seen[0]);
	}

	@Test
	void warpLiftsTheLevelFurtherButNotAtZero() {
		RandomSource random = RandomSource.create(9);
		int highest = 0;
		double plain = 0, warped = 0;
		for (int i = 0; i < 5_000; i++) {
			plain += SpawnLevel.open(1, 30, 0, random);
			int level = SpawnLevel.open(1, 30, 100, random);
			warped += level;
			highest = Math.max(highest, level);
			assertTrue(level >= 30 && level <= 30 + SpawnLevel.ABOVE + SpawnLevel.LIFT_MAX);
		}
		assertTrue(warped / 5_000 > plain / 5_000 + 3, "warped " + warped / 5_000 + " plain " + plain / 5_000);
		assertEquals(30 + SpawnLevel.ABOVE + SpawnLevel.LIFT_MAX, highest);
		assertEquals(0, SpawnLevel.lift(0, random));
		assertEquals(0, SpawnLevel.lift(-5, random));
	}

	@Test
	void openLevelsKeepToTheRange() {
		RandomSource random = RandomSource.create(10);
		assertTrue(SpawnLevel.open(12, Double.NaN, 0, random) >= 12 - SpawnLevel.SPREAD);
		assertTrue(SpawnLevel.open(1, 249, 100, random) <= SpawnLevel.MAX_LEVEL);
		assertTrue(SpawnLevel.open(1, 0, 0, random) >= 1);
	}
}
