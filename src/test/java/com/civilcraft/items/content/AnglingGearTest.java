package com.civilcraft.items.content;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.fishing.Fish;
import com.civilcraft.fishing.FishCatalog;
import com.civilcraft.fishing.Tackle;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.TestItems;
import com.civilcraft.research.ResearchTree;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

class AnglingGearTest {
	@BeforeAll
	static void content() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
	}

	@AfterAll
	static void clean() {
		TestItems.reset();
	}

	@Test
	void everyFishAndPartIsAnItem() {
		for (Fish fish : FishCatalog.custom()) {
			assertNotNull(CustomItems.find(fish.id), fish.id);
			assertEquals(0, CustomItems.get(fish.id).sellPrice(), fish.id + " is priced by size at the kitchens, not by the stores");
		}
		for (Tackle.Part part : Tackle.all()) {
			assertNotNull(CustomItems.find(part.id), part.id);
		}
		assertEquals(ItemKind.FISHING_ROD, CustomItems.get("fathom_rod").kind());
	}

	@Test
	void everyCraftedThingIsOpenedByAFishingNode() {
		String[] crafted = Tackle.all().stream().map(part -> part.id).toArray(String[]::new);
		for (String id : crafted) {
			assertEquals(com.civilcraft.research.ResearchBranch.FISHING, ResearchTree.nodeForItem(id).branch(), id);
		}
		for (String id : new String[] {"reed_trap", "wire_trap", "fathom_rod"}) {
			assertEquals(com.civilcraft.research.ResearchBranch.FISHING, ResearchTree.nodeForItem(id).branch(), id);
		}
		assertTrue(ResearchTree.byBranch(com.civilcraft.research.ResearchBranch.FISHING).size() >= 6);
	}
}
