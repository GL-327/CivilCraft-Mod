package com.civilcraft.economy.shop;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.economy.shop.ShopCatalog.Entry;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Source;
import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/**
 * The store's long list for the mod's own items: every one is priced or left out with a reason, every price is steep next
 * to what the item costs to make, and what the stores pay back is a small slice of it. Vanilla goods are in
 * {@link StoreListVanillaTest}, since the stand-ins of these tests use up the vanilla items.
 */
class StoreListTest {
	@BeforeAll
	static void load() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
		Shop.lowestAsk = id -> 0;
	}

	@Test
	void everyItemIsPricedOrLeftOutWithAReason() {
		List<String> problems = new ArrayList<>();
		for (CustomItem item : CustomItems.all()) {
			String id = item.id();
			String why = StoreList.excluded(id);
			boolean sold = StoreList.buyPrice(id) > 0;
			if (why == null && !sold) {
				problems.add(id + " has no store price and no reason");
			}
			if (why != null && (why.isBlank() || sold)) {
				problems.add(id + " is left out (" + why + ") yet priced " + StoreList.buyPrice(id));
			}
		}
		assertTrue(problems.isEmpty(), String.join("\n", problems));
	}

	@Test
	void theFileTracerIsOnTheListAndDear() {
		assertNull(StoreList.excluded("file_tracer"));
		assertTrue(StoreList.buyPrice("file_tracer") >= 500_000, "price " + StoreList.buyPrice("file_tracer"));
	}

	@Test
	void theWrittenExclusionsNameRealItemsAndMostGoodsStayOn() {
		for (String id : StoreList.customExclusions().keySet()) {
			assertNotNull(CustomItems.find(id), id + " is on the exclusion list but is not an item");
		}
		long left = CustomItems.all().stream().filter(item -> StoreList.excluded(item.id()) != null).count();
		assertTrue(left < CustomItems.all().size() / 20, left + " of " + CustomItems.all().size() + " items left out is more than a few");
		assertNotNull(StoreList.excluded("hunt_token"));
		assertNotNull(StoreList.excluded("copy_fragment"));
		assertNotNull(StoreList.excluded("laser_drill"));
	}

	@Test
	void everyPriceIsAtLeastTwelveTimesWhatTheItemIsWorthAndPastItsRarityMinimum() {
		List<String> problems = new ArrayList<>();
		for (CustomItem item : CustomItems.all()) {
			long price = StoreList.price(item.id());
			if (price <= 0) {
				continue;
			}
			if (price < StoreList.MULTIPLE * StoreList.worth(item.id()) - 1e-6) {
				problems.add(item.id() + " costs " + price + " but is worth " + StoreList.worth(item.id()));
			}
			long floor = StoreList.CUSTOM_FLOOR[item.rarity().ordinal()];
			if (price < floor) {
				problems.add(item.id() + " (" + item.rarity() + ") costs " + price + ", under the " + floor + " minimum");
			}
		}
		assertTrue(problems.isEmpty(), String.join("\n", problems));
	}

	@Test
	void theMinimumsRunFromTheLowThousandsToTensOfMillions() {
		assertTrue(StoreList.CUSTOM_FLOOR[0] >= 1_000 && StoreList.CUSTOM_FLOOR[0] <= 5_000);
		assertTrue(StoreList.CUSTOM_FLOOR[StoreList.CUSTOM_FLOOR.length - 1] >= 10_000_000);
		for (int i = 1; i < StoreList.CUSTOM_FLOOR.length; i++) {
			assertTrue(StoreList.CUSTOM_FLOOR[i] > StoreList.CUSTOM_FLOOR[i - 1], "rarity " + i + " must cost more than the one below");
		}
	}

	@Test
	void everyGoodCostsMoreThanItsCheapestMake() {
		List<String> problems = new ArrayList<>();
		for (CustomItem item : CustomItems.all()) {
			long price = StoreList.price(item.id());
			if (price <= 0) {
				continue;
			}
			double make = StoreList.makeCost(item.id());
			if (make > 0 && price <= make) {
				problems.add(item.id() + " costs " + price + " but its parts are worth " + make);
			}
			Double stores = StoreCosts.cost(item.id());
			if (stores != null && price <= stores) {
				problems.add(item.id() + " costs " + price + " but can be made from store goods for " + stores);
			}
		}
		assertTrue(problems.isEmpty(), String.join("\n", problems));
	}

	@Test
	void nothingSellsBackForMoreThanATenthOfTheNightMarketPrice() {
		List<String> problems = new ArrayList<>();
		for (CustomItem item : CustomItems.all()) {
			long price = StoreList.price(item.id());
			if (price <= 0) {
				continue;
			}
			long cheapest = Shop.buyCost(price, 1, StoreCosts.BEST_PERMILLE);
			long paid = Shop.sellPrice(item.id());
			if (paid * 10 > cheapest) {
				problems.add(item.id() + " sells for " + paid + " but costs " + cheapest + " at the deepest discount");
			}
		}
		assertTrue(problems.isEmpty(), String.join("\n", problems));
	}

	@Test
	void theBasicsKeepTheirOwnRatioAndTheListNeverRepricesThem() {
		for (Entry entry : ShopCatalog.all()) {
			if (entry.sold()) {
				assertEquals(0, StoreList.price(entry.id()), entry.id() + " is priced by the catalog");
				if (entry.bought()) {
					assertTrue(entry.sell() * 4 <= entry.buy() * entry.per(), entry.id());
				}
			}
		}
	}

	@Test
	void whatNothingMakesIsPricedFromWhereItComesFromAndBossPartsAreDearest() {
		List<String> problems = new ArrayList<>();
		for (CustomItem item : CustomItems.all()) {
			long price = StoreList.price(item.id());
			if (price <= 0 || StoreList.makeCost(item.id()) > 0) {
				continue;
			}
			long floor = StoreList.CUSTOM_FLOOR[item.rarity().ordinal()];
			if (item.source() == Source.BOSS && price < floor * 3) {
				problems.add(item.id() + " is a boss drop at " + price + ", under three times the " + floor + " minimum");
			}
			if (item.source() == Source.SLAYER && price < floor * 2) {
				problems.add(item.id() + " is a slayer drop at " + price + ", under twice the " + floor + " minimum");
			}
		}
		assertTrue(problems.isEmpty(), String.join("\n", problems));
	}

	@Test
	void enchantedMaterialsAreOnTheListAndThenAskAsMuchAsTheirSupplyLine() {
		int found = 0;
		for (CustomItem item : CustomItems.all()) {
			if (ItemDiscovery.isEnchanted(item.id())) {
				found++;
				assertTrue(StoreList.price(item.id()) > 0, item.id());
				assertTrue(ItemDiscovery.stackUnlockBuyPrice(item.id()) >= StoreList.price(item.id()), item.id());
			}
		}
		assertTrue(found > 10);
	}

	@Test
	void theListIsFarLongerThanAMenuPageAndKeepsOnePerItem() {
		List<Entry> all = StoreList.entries(null);
		assertTrue(all.size() > 1_000, "the menu has to page " + all.size() + " goods");
		assertEquals(all.size(), all.stream().map(Entry::id).distinct().count());
		for (Entry entry : all) {
			assertTrue(entry.sold() && entry.per() == 1, entry.id());
			assertFalse(ItemDiscovery.isEnchanted(entry.id()), "enchanted materials keep their own rows");
		}
		for (ShopCatalog.Category shelf : ShopCatalog.Category.values()) {
			assertTrue(all.containsAll(StoreList.entries(shelf)));
		}
		assertNull(StoreList.excluded("raw_kerrite"));
	}

	@Test
	void priceRoundingNeverGoesDownAndKeepsThreeFigures() {
		assertEquals(1, StoreList.nice(0.2));
		assertEquals(999, StoreList.nice(998.4));
		assertEquals(12_300, StoreList.nice(12_291));
		assertEquals(12_300, StoreList.nice(12_300));
		assertEquals(1_040_000_000L, StoreList.nice(1_031_000_001));
	}
}
