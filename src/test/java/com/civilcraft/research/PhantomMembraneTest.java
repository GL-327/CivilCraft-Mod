package com.civilcraft.research;

import static org.junit.jupiter.api.Assertions.assertFalse;

import com.civilcraft.items.Recipe;
import com.civilcraft.items.Recipes;
import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** Phantoms are switched off on the server, so nothing a player must craft or research may need phantom membrane. */
class PhantomMembraneTest {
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

	private static boolean isMembrane(String id) {
		return id != null && (id.equals("phantom_membrane") || id.equals("minecraft:phantom_membrane"));
	}

	@Test
	void no_recipe_takes_phantom_membrane() {
		for (Recipe recipe : Recipes.all()) {
			for (Recipe.Ingredient ingredient : recipe.ingredients()) {
				assertFalse(isMembrane(ingredient.id()), recipe.result() + " takes phantom membrane");
			}
		}
	}

	@Test
	void no_research_requirement_takes_phantom_membrane() {
		for (ResearchNode node : ResearchTree.all()) {
			for (ResearchNode.Req req : node.requirements()) {
				assertFalse(isMembrane(req.itemId()), node.id() + " asks for phantom membrane");
				assertFalse(isMembrane(req.altItemId()), node.id() + " accepts phantom membrane");
			}
		}
	}
}
