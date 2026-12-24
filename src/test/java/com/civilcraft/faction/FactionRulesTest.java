package com.civilcraft.faction;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class FactionRulesTest {
	@Test
	void threeQuartersRoundedUpForGroupsOfOneToSix() {
		int[] expected = {1, 2, 3, 3, 4, 5};
		for (int size = 1; size <= 6; size++) {
			assertEquals(expected[size - 1], FactionRules.needed(size), "group of " + size);
		}
	}

	@Test
	void theNeededVotesNeverPassTheGroupAndAlwaysReachThreeQuarters() {
		for (int size = 1; size <= 40; size++) {
			int needed = FactionRules.needed(size);
			assertTrue(needed <= size);
			assertTrue(needed * 4 >= size * 3, "at least 75% of " + size);
			assertTrue((needed - 1) * 4 < size * 3 || needed == 1, "not one vote more than it takes for " + size);
		}
	}

	@Test
	void aFactionStartsWithThreeAndEachSlotPickAddsOne() {
		assertEquals(3, FactionRules.capacity(0));
		assertEquals(5, FactionRules.capacity(2));
		assertEquals(3, FactionRules.capacity(-1));
	}

	@Test
	void aMarkComesAtEveryMultipleOfTwenty() {
		assertEquals(0, FactionRules.marksFor(0));
		assertEquals(0, FactionRules.marksFor(19.99));
		assertEquals(1, FactionRules.marksFor(20));
		assertEquals(1, FactionRules.marksFor(39.9));
		assertEquals(2, FactionRules.marksFor(40));
		assertEquals(5, FactionRules.marksFor(100));
	}

	@Test
	void marksNeverGoDownSoAPickIsKeptWhenTheAverageDrops() {
		int reached = FactionRules.advance(0, 21);
		assertEquals(1, reached);
		reached = FactionRules.advance(reached, 12);
		assertEquals(1, reached);
		assertEquals(0, FactionRules.pending(reached, 1));
	}

	@Test
	void theNextPickWaitsForTheNextMarkAndNotForTheSameOneAgain() {
		int reached = FactionRules.advance(0, 25);
		assertEquals(1, FactionRules.pending(reached, 0));
		int picked = 1;
		reached = FactionRules.advance(reached, 15);
		reached = FactionRules.advance(reached, 24);
		assertEquals(0, FactionRules.pending(reached, picked), "back over 20 earns nothing new");
		reached = FactionRules.advance(reached, 40);
		assertEquals(1, FactionRules.pending(reached, picked));
	}

	@Test
	void aJumpOverSeveralMarksEarnsEachOfThem() {
		assertEquals(3, FactionRules.pending(FactionRules.advance(0, 61), 0));
	}

	@Test
	void theAverageCountsEveryMemberWhetherOnlineOrNot() {
		List<UUID> members = List.of(UUID.randomUUID(), UUID.randomUUID(), UUID.randomUUID());
		Map<UUID, Integer> levels = new HashMap<>();
		levels.put(members.get(0), 10);
		levels.put(members.get(1), 20);
		levels.put(members.get(2), 60);
		assertEquals(30, FactionRules.average(members, levels::get), 1e-9);
		assertEquals(0, FactionRules.average(List.of(), levels::get));
	}

	@Test
	void researchCostsMoreForEachMemberPastTheFirst() {
		assertEquals(1.0, FactionRules.costFactor(1), 1e-9);
		assertEquals(1.15, FactionRules.costFactor(2), 1e-9);
		assertEquals(1.30, FactionRules.costFactor(3), 1e-9);
	}

	@Test
	void aFactionMateMayUseWhatAnotherMemberOwnsAndAStrangerMayNot() {
		UUID owner = UUID.randomUUID();
		UUID mate = UUID.randomUUID();
		UUID stranger = UUID.randomUUID();
		Faction faction = new Faction();
		faction.members.addAll(List.of(owner, mate));
		Map<UUID, Faction> of = Map.of(owner, faction, mate, faction);
		assertTrue(FactionRules.mayShare(owner, owner, of::get));
		assertTrue(FactionRules.mayShare(mate, owner, of::get));
		assertTrue(FactionRules.mayShare(owner, mate, of::get));
		assertFalse(FactionRules.mayShare(stranger, owner, of::get));
		assertFalse(FactionRules.mayShare(owner, stranger, of::get));
	}

	@Test
	void aMemberOfAnotherFactionMayNotUseAMinion() {
		UUID owner = UUID.randomUUID();
		UUID other = UUID.randomUUID();
		Faction ours = new Faction();
		ours.members.add(owner);
		Faction theirs = new Faction();
		theirs.members.add(other);
		Map<UUID, Faction> of = Map.of(owner, ours, other, theirs);
		assertFalse(FactionRules.mayShare(other, owner, of::get));
	}

	@Test
	void namesFollowTheOldTeamRules() {
		assertEquals(null, FactionNames.problem("Night Owls"));
		assertTrue(FactionNames.problem("ab") != null);
		assertTrue(FactionNames.problem("a".repeat(17)) != null);
		assertTrue(FactionNames.problem("Bad-Name") != null);
		assertEquals("A B", FactionNames.tidy("  A    B "));
	}
}
