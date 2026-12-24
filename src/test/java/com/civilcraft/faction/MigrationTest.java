package com.civilcraft.faction;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

class MigrationTest {
	private final AtomicInteger counter = new AtomicInteger();
	private final UUID a = UUID.randomUUID();
	private final UUID b = UUID.randomUUID();
	private final UUID c = UUID.randomUUID();
	private final UUID d = UUID.randomUUID();
	private final UUID e = UUID.randomUUID();
	private final UUID f = UUID.randomUUID();

	private Migration.Result run(List<Migration.Team> teams, List<Migration.Town> towns) {
		return Migration.run(teams, towns, () -> "new" + counter.incrementAndGet());
	}

	private static Migration.Team team(String id, UUID leader, UUID... members) {
		return new Migration.Team(id, "Team " + id, leader, new ArrayList<>(List.of(members)), 0);
	}

	private static Migration.Town town(String id, long founded, UUID mayor, UUID... members) {
		List<UUID> roster = new ArrayList<>(List.of(mayor));
		for (UUID member : members) {
			roster.add(member);
		}
		return new Migration.Town(id, "Town " + id, "red", mayor, roster, founded);
	}

	private static Faction of(Migration.Result result, UUID player) {
		return result.factions().stream().filter(faction -> faction.members.contains(player)).findFirst().orElse(null);
	}

	private static void assertNobodyTwice(Migration.Result result) {
		Set<UUID> seen = new HashSet<>();
		for (Faction faction : result.factions()) {
			for (UUID member : faction.members) {
				assertTrue(seen.add(member), "in two factions");
			}
			assertTrue(faction.members.contains(faction.leader), "the leader is a member");
		}
	}

	@Test
	void everyTeamBecomesAFactionWithTheSameMembers() {
		Migration.Result result = run(List.of(team("t1", a, a, b, c), team("t2", d, d, e)), List.of());
		assertEquals(2, result.factions().size());
		assertEquals(List.of(a, b, c), of(result, a).members);
		assertEquals(a, of(result, a).leader);
		assertEquals("Team t2", of(result, d).name);
		assertTrue(result.holdings().isEmpty());
	}

	@Test
	void aTeamOfFourKeepsItsFourThoughANewFactionHoldsThree() {
		Migration.Result result = run(List.of(team("t1", a, a, b, c, d)), List.of());
		assertEquals(4, of(result, a).members.size());
	}

	@Test
	void aSettlementBecomesTheHoldingOfItsMayorsFaction() {
		Migration.Result result = run(List.of(team("t1", a, a, b)), List.of(town("s1", 1, a, b)));
		assertEquals("t1", result.holdings().get("s1"));
		assertEquals(List.of(a, b), of(result, a).members);
		assertEquals("red", of(result, a).color);
	}

	@Test
	void theMayorLeadsTheFactionThatHoldsTheirSettlement() {
		Migration.Result result = run(List.of(team("t1", a, a, b)), List.of(town("s1", 1, b, a)));
		assertEquals(b, of(result, a).leader);
		assertEquals(b, of(result, a).members.getFirst());
	}

	@Test
	void aTeamMemberWhoIsNotOnTheRosterStaysInTheFactionAndAnyoneOnlyOnTheRosterJoinsIt() {
		Migration.Result result = run(List.of(team("t1", a, a, b, c)), List.of(town("s1", 1, a, d)));
		Faction faction = of(result, a);
		assertEquals(Set.of(a, b, c, d), new HashSet<>(faction.members));
		assertEquals(4, faction.members.size());
	}

	@Test
	void aMayorWithNoTeamStartsAFactionNamedAfterTheSettlement() {
		Migration.Result result = run(List.of(), List.of(town("s1", 1, a, b)));
		assertEquals(1, result.factions().size());
		Faction faction = result.factions().getFirst();
		assertEquals("Town s1", faction.name);
		assertEquals(a, faction.leader);
		assertEquals(List.of(a, b), faction.members);
		assertEquals(faction.id, result.holdings().get("s1"));
	}

	@Test
	void aRosterMemberInAnotherTeamMovesToTheMayorsFactionAndTheOtherTeamCarriesOn() {
		Migration.Result result = run(List.of(team("t1", a, a, b), team("t2", c, c, d, e)), List.of(town("s1", 1, a, b, d)));
		assertEquals(Set.of(a, b, d), new HashSet<>(of(result, a).members));
		assertEquals(List.of(c, e), of(result, c).members);
		assertEquals("t1", result.holdings().get("s1"));
		assertNobodyTwice(result);
	}

	@Test
	void aTeamLeftWithNobodyIsDropped() {
		Migration.Result result = run(List.of(team("t1", a, a, b), team("t2", c, c)), List.of(town("s1", 1, a, b, c)));
		assertTrue(result.factions().stream().noneMatch(x -> x.id.equals("t2")));
		assertEquals(3, of(result, a).members.size());
		assertEquals(1, result.factions().size());
	}

	@Test
	void twoMayorsInOneTeamSplitSoNobodyLosesTheirLand() {
		Migration.Result result = run(List.of(team("t1", a, a, b, c, d)), List.of(town("s1", 1, a, b), town("s2", 2, c, d)));
		Faction first = of(result, a);
		Faction second = of(result, c);
		assertEquals("t1", first.id);
		assertFalse(first == second);
		assertEquals(Set.of(a, b), new HashSet<>(first.members));
		assertEquals(Set.of(c, d), new HashSet<>(second.members));
		assertEquals(c, second.leader);
		assertEquals(first.id, result.holdings().get("s1"));
		assertEquals(second.id, result.holdings().get("s2"));
		assertNobodyTwice(result);
	}

	@Test
	void theTeamKeepsTheSettlementOfItsOwnLeaderWhenMayorsShareATeam() {
		Migration.Result result = run(List.of(team("t1", c, a, b, c, d)), List.of(town("s1", 1, a, b), town("s2", 2, c, d)));
		assertEquals("t1", result.holdings().get("s2"));
		assertNotNull(result.holdings().get("s1"));
		assertFalse(result.holdings().get("s1").equals("t1"));
		assertEquals(c, of(result, c).leader);
		assertEquals(a, of(result, a).leader);
		assertNobodyTwice(result);
	}

	@Test
	void everySettlementKeepsAFactionAndEveryRosterMemberKeepsAPlace() {
		List<Migration.Town> towns = List.of(town("s1", 1, a, b, c), town("s2", 2, d, e), town("s3", 3, f));
		Migration.Result result = run(List.of(team("t1", b, a, b, d)), towns);
		assertEquals(3, result.holdings().size());
		for (Migration.Town town : towns) {
			Faction holder = result.factions().stream().filter(x -> x.id.equals(result.holdings().get(town.id()))).findFirst().orElseThrow();
			assertEquals(town.mayor(), holder.leader);
			assertTrue(holder.members.containsAll(town.members()), town.id() + " keeps its roster");
		}
		assertEquals(3, result.holdings().values().stream().distinct().count(), "one settlement for each faction");
		assertNobodyTwice(result);
	}

	@Test
	void theWaitAfterLosingAMemberCarriesOver() {
		Migration.Result result = run(List.of(new Migration.Team("t1", "Old", a, new ArrayList<>(List.of(a, b)), 12_345L)), List.of());
		assertEquals(12_345L, of(result, a).lostMember);
	}

	@Test
	void aNameFromASettlementIsMadeIntoOneAFactionMayHave() {
		Migration.Result result = run(List.of(), List.of(
			new Migration.Town("s1", "Bram's Rest!!", "blue", a, List.of(a), 1),
			new Migration.Town("s2", "Brams Rest", "blue", b, List.of(b), 2)));
		for (Faction faction : result.factions()) {
			assertEquals(null, FactionNames.problem(faction.name), faction.name);
		}
		assertEquals(2, result.factions().stream().map(x -> x.name.toLowerCase()).distinct().count());
	}

	@Test
	void runningItOnNothingMakesNothing() {
		Migration.Result result = run(List.of(), List.of());
		assertTrue(result.factions().isEmpty());
		assertTrue(result.holdings().isEmpty());
	}
}
