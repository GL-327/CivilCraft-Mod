package com.civilcraft.economy.shop;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.economy.shop.ShopCatalog.Entry;
import com.civilcraft.items.TestItems;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The vanilla half of the long list. No mod items are registered, so every vanilla item is free to be looked at. */
class StoreListVanillaTest {
	@BeforeAll
	static void load() {
		TestItems.bootstrap();
		TestItems.reset();
		Shop.lowestAsk = id -> 0;
	}

	private static List<String> vanillaIds() {
		List<String> ids = new ArrayList<>();
		for (var item : BuiltInRegistries.ITEM) {
			Identifier key = BuiltInRegistries.ITEM.getKey(item);
			if (key.getNamespace().equals("minecraft")) {
				ids.add(key.toString());
			}
		}
		return ids;
	}

	@Test
	void everyVanillaItemIsSoldByTheCatalogPricedOrLeftOutWithAReason() {
		List<String> problems = new ArrayList<>();
		for (String id : vanillaIds()) {
			Entry catalog = ShopCatalog.find(id);
			boolean sold = StoreList.buyPrice(id) > 0;
			String why = StoreList.excluded(id);
			if (why == null && !sold) {
				problems.add(id + " has no price and no reason");
			}
			if (why != null && sold && !(catalog != null && catalog.sold())) {
				problems.add(id + " is left out yet priced");
			}
		}
		assertTrue(problems.isEmpty(), String.join("\n", problems));
	}

	@Test
	void operatorItemsSpawnEggsAndBedrockStayOut() {
		for (String id : List.of("minecraft:command_block", "minecraft:chain_command_block", "minecraft:repeating_command_block", "minecraft:bedrock",
			"minecraft:barrier", "minecraft:structure_block", "minecraft:jigsaw", "minecraft:debug_stick", "minecraft:spawner", "minecraft:zombie_spawn_egg",
			"minecraft:creeper_spawn_egg", "minecraft:enchanted_book", "minecraft:potion")) {
			assertNotNull(StoreList.excluded(id), id);
			assertEquals(0, StoreList.price(id), id);
		}
		for (String id : vanillaIds()) {
			if (id.endsWith("_spawn_egg") || id.endsWith("command_block")) {
				assertNotNull(StoreList.excluded(id), id);
			}
		}
	}

	@Test
	void ordinaryBlocksAndItemsAreForSaleAtSteepPrices() {
		for (String id : List.of("minecraft:dirt", "minecraft:oak_log", "minecraft:glass", "minecraft:white_wool", "minecraft:bookshelf", "minecraft:diamond_sword",
			"minecraft:netherite_chestplate", "minecraft:elytra", "minecraft:totem_of_undying", "minecraft:cobblestone", "minecraft:iron_block")) {
			assertNull(StoreList.excluded(id), id);
			assertTrue(StoreList.buyPrice(id) > 0, id);
		}
		assertTrue(StoreList.price("minecraft:dirt") >= 40, "even dirt is not cheap");
		assertTrue(StoreList.price("minecraft:diamond_sword") > 12 * 2 * ShopCatalog.find("minecraft:diamond").sell(), "a diamond sword costs more than its diamonds twelve times over");
		assertTrue(StoreList.price("minecraft:netherite_chestplate") > StoreList.price("minecraft:diamond_chestplate"));
		assertTrue(StoreList.price("minecraft:cobblestone") >= 12 * ShopCatalog.find("minecraft:cobblestone").sell());
	}

	@Test
	void everyVanillaPriceBeatsWhatItIsWorthAndWhatItCostsToMake() {
		List<String> problems = new ArrayList<>();
		for (String id : vanillaIds()) {
			long price = StoreList.price(id);
			if (price <= 0) {
				continue;
			}
			if (price < StoreList.MULTIPLE * StoreList.worth(id) - 1e-6) {
				problems.add(id + " costs " + price + " but is worth " + StoreList.worth(id));
			}
			double make = StoreList.makeCost(id);
			if (make > 0 && price <= make) {
				problems.add(id + " costs " + price + " but its parts are worth " + make);
			}
			Double stores = StoreCosts.cost(id);
			if (stores != null && price <= stores) {
				problems.add(id + " costs " + price + " but can be made from store goods for " + stores);
			}
			long cheapest = Shop.buyCost(price, 1, StoreCosts.BEST_PERMILLE);
			long paid = Shop.sellPrice(id);
			if (paid * 10 > cheapest) {
				problems.add(id + " sells for " + paid + " but costs " + cheapest + " at the deepest discount");
			}
		}
		assertTrue(problems.isEmpty(), String.join("\n", problems));
	}

	@Test
	void theCatalogsOwnGoodsStayWithTheCatalog() {
		for (Entry entry : ShopCatalog.all()) {
			if (entry.sold()) {
				assertEquals(0, StoreList.price(entry.id()), entry.id());
				assertTrue(StoreList.buyPrice(entry.id()) > 0, entry.id());
			}
		}
	}

	@Test
	void theWholeGameFillsMoreThanAThousandRows() {
		assertTrue(StoreList.entries(null).size() > 1_000);
	}
}
