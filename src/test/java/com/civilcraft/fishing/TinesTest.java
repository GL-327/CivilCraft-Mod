package com.civilcraft.fishing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.fishing.Water.Habitat;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import com.civilcraft.fishing.Water.Spot;
import org.junit.jupiter.api.Test;

class TinesTest {
	private static Spot spot(Habitat habitat, Hour hour, Sky sky, int copy, int level) {
		return new Spot(habitat, 10, hour, sky, 0, copy, level, false);
	}

	@Test
	void eachWaterHoldsItsOwnTine() {
		assertEquals(Tines.SALT, Tines.in(spot(Habitat.DEEP_SEA, Hour.NIGHT, Sky.CLEAR, 0, 30)));
		assertEquals(Tines.STORM, Tines.in(spot(Habitat.RIVER, Hour.DAY, Sky.STORM, 0, 30)));
		assertEquals(Tines.FAR, Tines.in(spot(Habitat.RIVER, Hour.DAY, Sky.CLEAR, 3, 30)));
	}

	@Test
	void theRestOfTheWaterHoldsNone() {
		assertNull(Tines.in(spot(Habitat.DEEP_SEA, Hour.DAY, Sky.CLEAR, 0, 50)));
		assertNull(Tines.in(spot(Habitat.RIVER, Hour.NIGHT, Sky.RAIN, 0, 50)));
		assertNull(Tines.in(spot(Habitat.CAVE, Hour.DAY, Sky.STORM, 0, 50)));
		assertNull(Tines.in(spot(Habitat.DEEP_SEA, Hour.NIGHT, Sky.CLEAR, 0, Tines.LEVEL - 1)), "a young line cannot lift it");
	}

	@Test
	void patienceIsEnoughInTheEnd() {
		assertTrue(Tines.rises(0, 0));
		assertFalse(Tines.rises(0, 0.99));
		assertFalse(Tines.rises(Tines.PATIENCE - 1, 0.99));
		assertTrue(Tines.rises(Tines.PATIENCE, 0.99));
	}
}
