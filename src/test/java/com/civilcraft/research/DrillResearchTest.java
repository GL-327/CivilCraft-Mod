package com.civilcraft.research;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.Recipe;
import com.civilcraft.items.Recipes;
import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** Where each drill opens, and that its materials open no later than it does. */
class DrillResearchTest {
	private static final Map<String, String> OPENS_AT = Map.of(
		"scrap_drill", "first_steps",
		"scrap_quarrier", "first_steps",
		"seam_siphon", "mining_2",
		"laser_quarrier", "mining_3",
		"laser_drill", "mining_3",
		"coring_drill", "mining_3");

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

	/** The node itself and every node it grows from. */
	private static Set<String> reachable(String nodeId) {
		Set<String> out = new HashSet<>();
		Deque<String> todo = new ArrayDeque<>();
		todo.push(nodeId);
		while (!todo.isEmpty()) {
			String id = todo.pop();
			if (out.add(id)) {
				ResearchNode node = ResearchTree.get(id);
				if (node != null) {
					node.parents().forEach(todo::push);
				}
			}
		}
		return out;
	}

	@Test
	void each_drill_opens_at_its_node() {
		OPENS_AT.forEach((drill, node) -> {
			ResearchNode found = ResearchTree.nodeForItem(drill);
			assertEquals(node, found == null ? null : found.id(), drill);
		});
	}

	@Test
	void every_material_opens_no_later_than_its_drill() {
		OPENS_AT.forEach((drill, node) -> {
			Set<String> open = reachable(node);
			for (Recipe recipe : Recipes.byResult(drill)) {
				for (Recipe.Ingredient ingredient : recipe.ingredients()) {
					ResearchNode need = ResearchTree.nodeForItem(ingredient.id());
					if (need != null) {
						assertTrue(open.contains(need.id()), drill + " needs " + ingredient.id() + " from " + need.id() + ", after " + node);
					}
				}
			}
		});
	}
}
