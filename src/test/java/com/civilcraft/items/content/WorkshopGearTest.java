package com.civilcraft.items.content;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.Ability;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.Recipe;
import com.civilcraft.items.Recipes;
import com.civilcraft.items.TestItems;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.mastery.WeaponType;
import com.civilcraft.research.ResearchNode;
import com.civilcraft.research.ResearchTree;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The workshop kit: ten maces and twenty other things, each with a node, a recipe and a use. */
class WorkshopGearTest {
	private static final List<String> MACES = List.of("cairn_mace", "pitchpot_mace", "bellows_mace", "crosscut_mace", "ram_mace", "hive_mace",
		"lodestone_mace", "outrider_mace", "mooring_mace", "sinkhead_mace");
	private static final List<String> MATERIALS = List.of("tar_pitch", "bellows_leather", "vent_coil", "hive_wax", "lode_core");
	private static final List<String> SUPPLIES = List.of("whetting_block", "smoke_pot", "trail_biscuit");
	private static final List<String> CHARMS = List.of("plumb_nail", "knuckle_ring", "heat_ward", "stirrup_charm");
	private static final List<String> TOOLS = List.of("gad_pick", "barrel_axe", "dibber", "trail_spade");
	private static final List<String> WEAPONS = List.of("wedge_knife", "scatterbow", "peg_spear", "wick_staff");
	/** The eight research steps that were added for them, and so the only places the kit may open. */
	private static final Set<String> NODES = Set.of("bench_work", "field_fitting", "mining_timbering", "combat_heavy", "combat_sinkworks",
		"farming_hive", "arcana_lode", "explore_trail");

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

	private static List<String> all() {
		List<String> ids = new java.util.ArrayList<>(MACES);
		ids.addAll(MATERIALS);
		ids.addAll(SUPPLIES);
		ids.addAll(CHARMS);
		ids.addAll(TOOLS);
		ids.addAll(WEAPONS);
		return ids;
	}

	private static boolean usedInARecipe(String material) {
		for (Recipe recipe : Recipes.all()) {
			for (Recipe.Ingredient ingredient : recipe.ingredients()) {
				if (ingredient.id().equals(material)) {
					return true;
				}
			}
		}
		return false;
	}

	@Test
	void thereAreTenMacesAndTwentyOtherThings() {
		assertEquals(10, MACES.size());
		assertEquals(20, MATERIALS.size() + SUPPLIES.size() + CHARMS.size() + TOOLS.size() + WEAPONS.size());
		assertEquals(30, new HashSet<>(all()).size());
	}

	@Test
	void everyItemHasANodeARecipeAndAUse() {
		for (String id : all()) {
			CustomItem item = CustomItems.find(id);
			assertNotNull(item, id);
			ResearchNode node = ResearchTree.nodeListing(id);
			assertNotNull(node, id + " is not listed by a research node");
			assertTrue(NODES.contains(node.id()), id + " opens at " + node.id() + ", which is not one of the new nodes");
			assertFalse(Recipes.byResult(id).isEmpty(), id + " has no recipe");
			switch (item.kind()) {
				case MATERIAL -> assertTrue(usedInARecipe(id), id + " is made into nothing");
				case CONSUMABLE -> assertTrue(item.abilities().stream().anyMatch(a -> a.trigger() == Trigger.RIGHT_CLICK), id + " cannot be used");
				case RELIC -> assertFalse(item.stats().isEmpty(), id + " does nothing");
				default -> assertFalse(item.stats().isEmpty(), id + " has no stats");
			}
		}
	}

	@Test
	void everyNewNodeOpensSomething() {
		for (String id : NODES) {
			assertFalse(ResearchTree.unlocksFor(id).isEmpty(), id + " opens nothing");
		}
	}

	@Test
	void everyMaceIsAHammerWithItsSmashAndOneIdeaOfItsOwn() {
		Set<String> ideas = new HashSet<>();
		for (String id : MACES) {
			CustomItem item = CustomItems.get(id);
			assertEquals(ItemKind.MACE, item.kind(), id);
			assertEquals(WeaponType.HAMMER, WeaponType.of(item), id);
			List<Ability> abilities = item.abilities();
			assertEquals("Smash", abilities.getFirst().name(), id);
			assertTrue(abilities.size() >= 2, id + " has no idea of its own");
			for (Ability own : abilities.subList(1, abilities.size())) {
				assertTrue(ideas.add(own.name()), id + " repeats the ability " + own.name());
				assertFalse(own.description().isBlank(), id);
			}
			assertEquals(net.minecraft.world.item.Items.MACE, item.look().base(), id);
		}
	}

	@Test
	void everyMaterialIsUsedByTheKitOrMadeIntoSomethingNew() {
		assertTrue(Recipes.byResult("pitchpot_mace").getFirst().ingredients().stream().anyMatch(i -> i.id().equals("tar_pitch")));
		assertTrue(Recipes.byResult("bellows_mace").getFirst().ingredients().stream().anyMatch(i -> i.id().equals("bellows_leather")));
		assertTrue(Recipes.byResult("sinkhead_mace").getFirst().ingredients().stream().anyMatch(i -> i.id().equals("vent_coil")));
		assertTrue(Recipes.byResult("hive_mace").getFirst().ingredients().stream().anyMatch(i -> i.id().equals("hive_wax")));
		assertTrue(Recipes.byResult("lodestone_mace").getFirst().ingredients().stream().anyMatch(i -> i.id().equals("lode_core")));
	}

	@Test
	void theCairnStacksOnOneTargetAndFallsOverOnAnother() {
		assertEquals(1, WorkshopGear.stonesAfter(true, 10, 0));
		assertEquals(3, WorkshopGear.stonesAfter(true, 79, 2));
		assertEquals(WorkshopGear.CAIRN_MOST, WorkshopGear.stonesAfter(true, 5, WorkshopGear.CAIRN_MOST));
		assertEquals(0, WorkshopGear.stonesAfter(true, WorkshopGear.CAIRN_WINDOW + 1, 4));
		assertEquals(0, WorkshopGear.stonesAfter(false, 5, 4));
	}

	@Test
	void theSinkheadFillsToItsMostAndCoolsAfterSixSeconds() {
		assertEquals(1, WorkshopGear.heatAfter(0, 5));
		assertEquals(3, WorkshopGear.heatAfter(2, 40));
		assertEquals(WorkshopGear.HEAT_MOST, WorkshopGear.heatAfter(WorkshopGear.HEAT_MOST, 1));
		assertEquals(1, WorkshopGear.heatAfter(4, WorkshopGear.HEAT_KEEP + 1));
	}

	@Test
	void theKnifeOnlyOpensAWoundedTargetAndTheCrosscutOnlyWorksDeep() {
		assertEquals(WorkshopGear.WEDGE_PERCENT, WorkshopGear.wedgePercent(29, 100));
		assertEquals(0, WorkshopGear.wedgePercent(30, 100));
		assertEquals(0, WorkshopGear.wedgePercent(5, 0));
		assertEquals(WorkshopGear.DEPTH_PERCENT, WorkshopGear.depthPercent(40, 63));
		assertEquals(0, WorkshopGear.depthPercent(63, 63));
	}
}
