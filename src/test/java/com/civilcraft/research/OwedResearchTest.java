package com.civilcraft.research;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** Nodes added between ones that were already there: nobody loses anything, and whoever is already past them is owed them. */
class OwedResearchTest {
	/** The eight nodes added after the tree was built, with the node each stands before. */
	private static final Map<String, String> ADDED = Map.of("bench_work", "field_fitting", "field_fitting", "branch_nexus",
		"mining_timbering", "mining_2", "combat_heavy", "combat_2", "combat_sinkworks", "combat_4", "farming_hive", "farming_3",
		"arcana_lode", "arcana_3", "explore_trail", "explore_2");
	private static final Set<String> OLD_TRUNK = Set.of("first_steps", "pattern_press", "matter_compaction", "branch_nexus");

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

	/** Everything a player could have researched before the eight were added: every node except them. */
	private static Set<String> everythingOld() {
		Set<String> have = new LinkedHashSet<>();
		for (ResearchNode node : ResearchTree.all()) {
			if (!ADDED.containsKey(node.id()) && node.branch() != ResearchBranch.COPIES) {
				have.add(node.id());
			}
		}
		return have;
	}

	@Test
	void theTrunkIsSixLongBeforeTheSplit() {
		List<String> trunk = ResearchTree.byBranch(ResearchBranch.TRUNK).stream().map(ResearchNode::id).toList();
		assertEquals(List.of("first_steps", "pattern_press", "matter_compaction", "bench_work", "field_fitting", "branch_nexus"), trunk);
		assertEquals(List.of("field_fitting"), ResearchTree.get("branch_nexus").parents());
		assertTrue(trunk.size() <= ResearchMenu.TRUNK_ROOM);
		for (ResearchBranch branch : ResearchBranch.values()) {
			if (branch.isSpecialization() && branch != ResearchBranch.COPIES) {
				assertTrue(ResearchTree.byBranch(branch).getFirst().parents().contains("branch_nexus"), branch.toString());
			}
		}
	}

	@Test
	void sixNodesAreSlottedBetweenOnesThatWereThere() {
		Map<String, String> after = Map.of("mining_timbering", "mining_1", "combat_heavy", "combat_1", "combat_sinkworks", "combat_3",
			"farming_hive", "farming_2", "arcana_lode", "arcana_2", "explore_trail", "explore_1");
		for (Map.Entry<String, String> slot : after.entrySet()) {
			ResearchNode node = ResearchTree.get(slot.getKey());
			assertNotNull(node, slot.getKey());
			assertEquals(List.of(slot.getValue()), node.parents(), slot.getKey());
			assertEquals(List.of(slot.getKey()), ResearchTree.get(ADDED.get(slot.getKey())).parents(), ADDED.get(slot.getKey()));
			List<ResearchNode> line = ResearchTree.byBranch(node.branch());
			assertEquals(line.indexOf(ResearchTree.get(slot.getValue())) + 1, line.indexOf(node), slot.getKey() + " is not drawn after its parent");
		}
	}

	@Test
	void noExistingItemWasMovedToANewNode() {
		for (CustomItem item : CustomItems.all()) {
			ResearchNode node = ResearchTree.nodeForItem(item.id());
			if (node != null && ADDED.containsKey(node.id())) {
				assertTrue(ResearchTree.nodeListing(item.id()) != null && ResearchTree.nodeListing(item.id()).equals(node), item.id() + " fell into " + node.id());
			}
		}
		Map<String, String> before = Map.of("sporecap_mace", "pattern_press", "ironbark_mace", "branch_nexus", "soulwick_censer", "combat_3",
			"tempered_pickaxe", "mining_1", "seismic_pickaxe", "mining_2", "bountiful_hoe", "farming_2", "riftstep_blade", "arcana_2",
			"skyglider_cloak", "explore_1", "scrap_drill", "first_steps", "grappling_hook", "matter_compaction");
		before.forEach((item, node) -> assertEquals(node, ResearchTree.nodeForItem(item).id(), item));
	}

	@Test
	void aPlayerPastTheSplitKeepsEverythingAndIsOwedTheNewSteps() {
		Set<String> have = everythingOld();
		assertTrue(have.containsAll(OLD_TRUNK));
		List<String> owed = ResearchTree.owed(have).stream().map(ResearchNode::id).toList();
		assertEquals(Set.copyOf(ADDED.keySet()), Set.copyOf(owed));
		for (ResearchNode node : ResearchTree.all()) {
			if (have.contains(node.id())) {
				assertFalse(ResearchTree.isOwed(have, node), node.id() + " is done and cannot be owed");
			}
		}
		// The owed steps can be done in tree order, each standing on what is held or on the step done just before it. The first is open at once.
		assertTrue(ResearchTree.parentsDone(have, ResearchTree.get("bench_work")));
		Set<String> doing = new LinkedHashSet<>(have);
		for (String id : owed) {
			assertTrue(ResearchTree.parentsDone(doing, ResearchTree.get(id)), id + " cannot be researched by someone past it");
			doing.add(id);
		}
		assertTrue(ResearchTree.owed(doing).isEmpty());
		assertTrue(have.contains("branch_nexus"));
		// The first node of each branch is still open to them.
		for (ResearchBranch branch : ResearchBranch.values()) {
			if (branch.isSpecialization() && branch != ResearchBranch.COPIES) {
				assertTrue(ResearchTree.parentsDone(have, ResearchTree.byBranch(branch).getFirst()), branch.toString());
			}
		}
	}

	@Test
	void aNewPlayerOwesNothingAndMustDoBothTrunkNodesBeforeTheSplit() {
		assertTrue(ResearchTree.owed(Set.of()).isEmpty());
		assertTrue(ResearchTree.owed(Set.of("first_steps", "pattern_press")).isEmpty());
		Set<String> three = Set.of("first_steps", "pattern_press", "matter_compaction");
		assertTrue(ResearchTree.owed(three).isEmpty());
		assertTrue(ResearchTree.parentsDone(three, ResearchTree.get("bench_work")));
		assertFalse(ResearchTree.parentsDone(three, ResearchTree.get("branch_nexus")));
		assertFalse(ResearchTree.parentsDone(Set.of("first_steps", "pattern_press", "matter_compaction", "bench_work"), ResearchTree.get("branch_nexus")));
		assertTrue(ResearchTree.parentsDone(Set.of("matter_compaction", "bench_work", "field_fitting"), ResearchTree.get("branch_nexus")));
	}

	@Test
	void aStepInTheMiddleOfABranchIsOnlyOwedOnceSomethingAfterItIsDone() {
		Set<String> have = Set.of("first_steps", "pattern_press", "matter_compaction", "bench_work", "field_fitting", "branch_nexus", "mining_1");
		assertTrue(ResearchTree.owed(have).isEmpty());
		Set<String> past = new LinkedHashSet<>(have);
		past.add("mining_2");
		assertEquals(List.of("mining_timbering"), ResearchTree.owed(past).stream().map(ResearchNode::id).toList());
	}

	@Test
	void theNewNodesAskForThingsThatExist() {
		for (String id : ADDED.keySet()) {
			ResearchNode node = ResearchTree.get(id);
			assertNotNull(node, id);
			for (ResearchNode.Req req : node.requirements()) {
				assertTrue(CustomItems.exists(req.itemId()), id + " asks for unknown " + req.itemId());
			}
		}
	}
}
