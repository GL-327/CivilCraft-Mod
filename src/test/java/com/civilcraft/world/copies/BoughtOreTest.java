package com.civilcraft.world.copies;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.economy.shop.StoreList;
import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import java.util.Set;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/**
 * The stores now sell every copy's ore. A tunnel takes a piece of a copy's ore as its fare ({@code GateMenu.go}) but only
 * for a copy that is open to the player ({@link CopyAccess}), and a copy below another opens only for somebody who found the
 * thin point above it. Ore pays the price at a desk and never stands in for the thin point. So bought ore opens nothing.
 */
class BoughtOreTest {
	@BeforeAll
	static void load() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
	}

	@Test
	void everyCopyOreIsForSaleAndThoseMadeInACopyBelongToIt() {
		assertFalse(Copies.all().isEmpty());
		int own = 0;
		for (Copy copy : Copies.all()) {
			for (Copy.Ore ore : copy.ores()) {
				for (String id : new String[] {ore.rawId(), ore.pureId()}) {
					assertTrue(StoreList.price(id) > 0, id + " of copy " + copy.label + " is not for sale");
					// A few copies dig an ore of the deep world that is already an item, so the copy did not make it.
					if (StoreList.copyOf(id) != null) {
						assertEquals(copy.label, StoreList.copyOf(id).label, id);
						own++;
					}
				}
			}
		}
		assertTrue(own > 100, "most ore is made in the copy it comes from");
	}

	@Test
	void ownedOreOpensNothingWhileTheCopyIsNotInThePlayersRecord() {
		CopyAccess.File none = new CopyAccess.File(Set.of(), Set.of(), letter -> false, false);
		for (Copy copy : Copies.all()) {
			assertFalse(CopyAccess.open(copy, none), copy.label + " with an empty record and no research");
			assertNotEquals(CopyAccess.State.READY, CopyAccess.state(copy, none), copy.label + " is not ready without its thin point");
			assertFalse(CopyAccess.open(copy, new CopyAccess.File(Set.of("zz"), Set.of(), letter -> false, false)), copy.label + " with somebody else's record");
			assertTrue(CopyAccess.open(copy, new CopyAccess.File(Set.of(copy.label), Set.of(), letter -> false, false)), copy.label + " once the record has it");
		}
	}

	@Test
	void theStoreHoldsACopysGoodsBackUntilTheCopyIsReached() {
		CopyAccess.File none = new CopyAccess.File(Set.of(), Set.of(), letter -> false, false);
		for (Copy copy : Copies.all()) {
			boolean open = CopyAccess.open(copy, none);
			for (Copy.Ore ore : copy.ores()) {
				String why = StoreList.reason(copy.label, open, null, true, null);
				assertEquals(open, why == null, "raw " + ore.id() + " of copy " + copy.label);
				if (!open) {
					assertTrue(why.contains(copy.label), why);
				}
			}
		}
	}

	@Test
	void whatAnItemNeedsToBeUsedHoldsBackTheBuyerToo() {
		assertNull(StoreList.reason(null, true, null, true, null));
		assertEquals("Research Matter Compaction first.", StoreList.reason(null, true, "Matter Compaction", false, null));
		assertEquals("Not cleared: Mining 12", StoreList.reason(null, true, "Matter Compaction", true, "Not cleared: Mining 12"));
		assertEquals("Reach copy 7 first.", StoreList.reason("7", false, "Matter Compaction", false, "Not cleared: Mining 12"));
	}
}
