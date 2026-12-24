package com.civilcraft.items.content;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.Recipe;
import com.civilcraft.items.Recipes;
import com.civilcraft.items.TestItems;
import java.util.List;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

class NetheriteArmourTest {
	@BeforeAll
	static void load() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
	}

	@AfterAll
	static void clear() {
		TestItems.reset();
	}

	private static int netherite(String result, String item) {
		return Recipes.all().stream()
			.filter(recipe -> recipe.result().equals(result) && !recipe.isUpgrade())
			.flatMap(recipe -> recipe.ingredients().stream())
			.filter(ingredient -> ingredient.id().equals("minecraft:" + item))
			.mapToInt(Recipe.Ingredient::count)
			.sum();
	}

	private static void check(List<String> pieces, String item, int... amounts) {
		for (int i = 0; i < pieces.size(); i++) {
			assertEquals(amounts[i], netherite(pieces.get(i), item), pieces.get(i));
		}
	}

	@Test
	void divisionPlateTakesScrap() {
		check(List.of("division_helmet", "division_chestplate", "division_leggings", "division_boots"), "netherite_scrap", 2, 4, 3, 2);
	}

	@Test
	void theHeavyPlateSetsTakeIngots() {
		check(List.of("redoubt_helmet", "redoubt_chestplate", "redoubt_leggings", "redoubt_boots"), "netherite_ingot", 2, 4, 3, 2);
		check(List.of("warplate_helmet", "warplate_chestplate", "warplate_leggings", "warplate_boots"), "netherite_ingot", 1, 2, 2, 1);
		check(List.of("echoplate_helmet", "echoplate_chestplate", "echoplate_leggings", "echoplate_boots"), "netherite_ingot", 2, 4, 3, 2);
	}

	@Test
	void theLightVaneRigTakesNone() {
		assertEquals(0, netherite("vane_helmet", "netherite_ingot"));
	}

	@Test
	void everySetStaysWithinTheGrid() {
		assertTrue(Recipes.all().stream().noneMatch(recipe -> recipe.ingredients().size() > 9));
	}
}
