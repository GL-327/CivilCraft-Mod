package com.civilcraft.economy.shop;

import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import java.util.List;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The parts of a ring, the desk and the finder are on the store's list at its steep prices, the big parts dearer than cable or a finder. */
class LabKitPricesTest {
	private static final String FINDER = "lab_finder";
	private static final List<String> KIT = List.of("ring_segment", "ring_cable", "ring_generator", "computer_desk", FINDER);

	@BeforeAll
	static void load() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
		Shop.lowestAsk = id -> 0;
	}

	@Test
	void everyPartIsSoldDear() {
		for (String id : KIT) {
			assertNull(StoreList.excluded(id), id + " is left off the store");
			assertTrue(StoreList.buyPrice(id) > 0, id + " has no price");
		}
	}

	@Test
	void theDeskAndTheRingCostMoreThanCableOrAFinder() {
		assertTrue(StoreList.buyPrice("computer_desk") > StoreList.buyPrice("ring_cable"));
		assertTrue(StoreList.buyPrice("ring_segment") > StoreList.buyPrice("ring_cable"));
		for (String id : List.of("ring_segment", "ring_generator", "computer_desk")) {
			assertTrue(StoreList.buyPrice(FINDER) < StoreList.buyPrice(id), FINDER + " costs more than " + id);
		}
	}
}
