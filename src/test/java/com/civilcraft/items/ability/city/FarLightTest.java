package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.ability.city.FarLight.Spot;
import org.junit.jupiter.api.Test;

class FarLightTest {
	@Test
	void aLightNearbyStandsWhereItIs() {
		Spot spot = FarLight.seenFrom(0, 65, 0, 12, 64, -5);
		assertEquals(12, spot.x(), 1e-9);
		assertEquals(64, spot.y(), 1e-9);
		assertEquals(-5, spot.z(), 1e-9);
		assertEquals(13, spot.blocks());
		assertFalse(spot.moved());
	}

	@Test
	void aFarOneIsDrawnCloserInTheSameDirection() {
		Spot spot = FarLight.seenFrom(100, 70, 100, 700, 120, -700);
		assertTrue(spot.moved());
		double dx = spot.x() - 100, dy = spot.y() - 70, dz = spot.z() - 100;
		assertEquals(FarLight.DRAWN, Math.sqrt(dx * dx + dy * dy + dz * dz), 1e-9);
		assertEquals(Math.atan2(-800, 600), Math.atan2(dz, dx), 1e-9);
		assertEquals(50.0 / 1000, dy / Math.hypot(dx, dz), 1e-9);
		assertEquals(1001, spot.blocks());
	}

	@Test
	void theWordsGrowWithTheDistanceAndNoFurther() {
		double last = 0;
		for (int far = 0; far <= 400; far += 4) {
			double now = FarLight.seenFrom(0, 0, 0, far, 0, 0).words();
			assertTrue(now > last - 1e-9 && now >= 1 && now < 6);
			last = now;
		}
	}
}
