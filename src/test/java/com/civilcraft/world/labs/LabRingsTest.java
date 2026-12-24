package com.civilcraft.world.labs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

/** The labs stand in three rings round the Capitol, fixed by the seed. */
class LabRingsTest {
	@Test
	void threeSixAndTenAtTheirDistances() {
		List<LabRings.Spot> spots = LabRings.spots(42, 100, -300);
		assertEquals(19, spots.size());
		int[] counts = new int[3];
		for (LabRings.Spot spot : spots) {
			counts[spot.ring() - 1]++;
			double distance = Math.hypot(spot.x() - 100, spot.z() + 300);
			double radius = LabRings.RADII[spot.ring() - 1];
			assertTrue(Math.abs(distance - radius) <= radius * LabRings.SPREAD + 1, spot + " is " + distance + " out");
			assertTrue(LabRings.SPECS.contains(spot.spec()));
			assertTrue(spot.rotation() >= 0 && spot.rotation() < 4);
		}
		assertEquals(List.of(3, 6, 10), List.of(counts[0], counts[1], counts[2]));
	}

	@Test
	void theSameSeedGivesTheSamePlaces() {
		assertEquals(LabRings.spots(7, 0, 0), LabRings.spots(7, 0, 0));
		assertNotEquals(LabRings.spots(7, 0, 0), LabRings.spots(8, 0, 0));
	}

	@Test
	void noTwoLabsStandCloseTogether() {
		for (long seed = 0; seed < 200; seed++) {
			List<LabRings.Spot> spots = LabRings.spots(seed, 0, 0);
			for (int i = 0; i < spots.size(); i++) {
				for (int j = i + 1; j < spots.size(); j++) {
					double apart = Math.hypot(spots.get(i).x() - spots.get(j).x(), spots.get(i).z() - spots.get(j).z());
					assertTrue(apart > 1_000, "seed " + seed + ": " + spots.get(i).key() + " and " + spots.get(j).key() + " are " + apart + " apart");
				}
			}
		}
	}

	@Test
	void everyLabHasItsOwnKey() {
		assertEquals(19, LabRings.spots(1, 0, 0).stream().map(LabRings.Spot::key).distinct().count());
	}
}
