package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.ability.city.PageSpiral.Place;
import org.junit.jupiter.api.Test;

class PageSpiralTest {
	@Test
	void aPageLeavesTheBookAndEndsAtTheEdge() {
		Place first = PageSpiral.at(30, 0.5, 0), last = PageSpiral.at(30, 0.5, PageSpiral.FLIES);
		assertTrue(Math.hypot(first.x(), first.z()) < 0.5);
		assertEquals(PageSpiral.REACH, Math.hypot(last.x(), last.z()), 1e-9);
		assertEquals(0, first.size(), 1e-9);
		assertEquals(0, last.size(), 1e-9);
	}

	@Test
	void itOnlyGoesOutwardsAndOneWayRound() {
		double far = 0, angle = -1;
		for (int tick = 0; tick <= PageSpiral.FLIES; tick++) {
			Place place = PageSpiral.at(0, 0, tick);
			double now = Math.hypot(place.x(), place.z());
			assertTrue(now >= far && place.angle() > angle);
			assertTrue(now <= PageSpiral.REACH + 1e-9);
			far = now;
			angle = place.angle();
		}
	}

	@Test
	void itStaysNearTheBook() {
		for (double low = 0; low <= 1; low += 0.25) {
			for (int tick = 0; tick <= PageSpiral.FLIES; tick++) {
				double y = PageSpiral.at(0, low, tick).y();
				assertTrue(y > -1.6 && y < 1.8, "height " + y);
			}
		}
	}
}
