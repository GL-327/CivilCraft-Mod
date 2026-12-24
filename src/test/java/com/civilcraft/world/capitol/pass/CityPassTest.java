package com.civilcraft.world.capitol.pass;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.HashSet;
import java.util.Set;
import org.junit.jupiter.api.Test;

class CityPassTest {
	@Test
	void whatIsForSaleHasAPriceAndNothingIsSoldTwice() {
		Set<String> seen = new HashSet<>();
		for (CityPass.House house : CityPass.HOUSES) {
			assertEquals(house.goods() == null, house.price() == 0, house.piece());
			assertTrue(house.goods() == null || seen.add(house.goods()), house.piece());
		}
		assertFalse(seen.contains(CityPass.KEY), "the key is earned");
	}

	@Test
	void theKeyNeedsEveryStamp() {
		CityPass.Data data = new CityPass.Data();
		assertFalse(CityPass.full(data));
		CityPass.HOUSES.forEach(house -> data.stamps.add(house.piece()));
		assertTrue(CityPass.full(data));
		data.stamps.removeFirst();
		assertFalse(CityPass.full(data));
	}

	@Test
	void theOpenPlacesAreHouses() {
		assertTrue(CityPass.HOUSES.stream().map(CityPass.House::piece).toList().containsAll(CityPass.OPEN));
	}
}
