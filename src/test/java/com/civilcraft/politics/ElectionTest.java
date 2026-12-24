package com.civilcraft.politics;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.core.config.Config;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class ElectionTest extends PoliticsFixture {
	@Test
	void aFreshNationStartsInTermAndOpensNominationAfterTenDays() {
		assertEquals(Phase.TERM, Government.phase());
		assertNull(Government.chair());
		pass(10 * DAY - 1);
		assertTrue(Election.advance(now).isEmpty());
		pass(1);
		List<Election.Transition> done = Election.advance(now);
		assertEquals(1, done.size());
		assertEquals(Phase.NOMINATION, done.get(0).entered());
		assertEquals(48 * HOUR, Election.timeLeft(now));
	}

	@Test
	void aFullCycleElectsChairViceChairAndJudge() {
		UUID a = citizen("Ada");
		UUID b = citizen("Bo");
		UUID c = citizen("Cy");
		UUID d = citizen("Di");
		UUID e = citizen("Ed");
		nominationOpens();
		votingOpens();
		vote(d, Office.CHAIR, a);
		vote(e, Office.CHAIR, a);
		vote(a, Office.CHAIR, b);
		vote(d, Office.JUDGE, c);
		List<Election.Transition> done = advanceToEnd();
		assertEquals(Phase.TERM, done.get(0).entered());
		assertEquals(a, Government.chair());
		assertEquals(b, Government.viceChair());
		assertEquals(c, Government.judge());
		assertEquals("Chair", Government.title(a));
		State.OfficeResult chair = done.get(0).result().offices.get(Office.CHAIR);
		assertEquals(2, chair.tally.get(0).votes);
		assertEquals(1, chair.tally.get(1).votes);
		assertEquals(1, Government.state().chairStreak);
	}

	private List<Election.Transition> advanceToEnd() {
		pass(48 * HOUR);
		return Election.advance(now);
	}

	@Test
	void aBoundaryMissedInDowntimeFiresOnceAndTheNextPhaseGetsItsFullLength() {
		pass(40 * DAY);
		List<Election.Transition> done = Election.advance(now);
		assertEquals(List.of(Phase.NOMINATION), done.stream().map(Election.Transition::entered).toList());
		assertEquals(Phase.NOMINATION, Government.phase());
		assertEquals(48 * HOUR, Election.timeLeft(now));
		assertTrue(Election.advance(now).isEmpty());
	}

	@Test
	void whenEveryoneStandsDownTheSittingChairServesAnotherTerm() {
		UUID a = citizen("Ada");
		UUID b = citizen("Bo");
		seat(a, b, null);
		Government.state().chairStreak = 1;
		nominationOpens();
		emptyBallot();
		votingOpens();
		List<Election.Transition> done = advanceToEnd();
		assertEquals(a, Government.chair());
		assertEquals(b, Government.viceChair());
		assertEquals(2, Government.state().chairStreak);
		assertTrue(done.get(0).result().offices.get(Office.CHAIR).note.contains("sitting Chair"));
	}

	@Test
	void anEmptyBallotAndNoChairLetsTheClerkAppointTheLongestPlayed() {
		UUID b = citizen("Bo");
		UUID c = citizen("Cy");
		playHours(c, 40);
		nominationOpens();
		emptyBallot();
		votingOpens();
		List<Election.Transition> done = advanceToEnd();
		assertEquals(c, Government.chair());
		assertEquals(b, Government.judge());
		assertTrue(done.get(0).result().offices.get(Office.CHAIR).note.contains("clerk"));
	}

	@Test
	void theViceChairTakesTheChairBeforeTheClerkAppointsAnyoneToIt() {
		UUID a = citizen("Ada");
		UUID b = citizen("Bo");
		playHours(a, 50);
		seat(null, b, null);
		nominationOpens();
		emptyBallot();
		votingOpens();
		advanceToEnd();
		assertEquals(b, Government.chair());
		assertEquals(a, Government.judge());
	}

	@Test
	void aNationWithNoPlayersAndNoPersonasKeepsAnEmptyChairAndRetriesSoon() {
		nominationOpens();
		Government.state().slate.clear();
		votingOpens();
		advanceToEnd();
		assertNull(Government.chair());
		assertEquals(Schedule.VACANT_TERM_MS, Election.timeLeft(now));
	}

	@Test
	void aNationWithNoPlayersStillSeatsAPersona() {
		nominationOpens();
		assertTrue(Government.state().slate.size() >= Npcs.MIN_SLATE);
		votingOpens();
		advanceToEnd();
		assertNotNull(Government.chair());
		assertTrue(Npcs.is(Government.chair()));
	}

	@Test
	void aLoneCandidateWinsUnopposed() {
		UUID a = citizen("Ada");
		UUID b = citizen("Bo");
		seat(a, null, null);
		nominationOpens();
		emptyBallot();
		Election.setStanding(b, Office.CHAIR, true);
		votingOpens();
		List<Election.Transition> done = advanceToEnd();
		assertEquals(b, Government.chair());
		assertEquals("Unopposed.", done.get(0).result().offices.get(Office.CHAIR).note);
	}

	@Test
	void aTieGoesToTheLongerPlayer() {
		UUID a = citizen("Ada");
		UUID b = citizen("Bo");
		UUID c = citizen("Cy");
		UUID d = citizen("Di");
		playHours(b, 50);
		nominationOpens();
		votingOpens();
		vote(c, Office.CHAIR, a);
		vote(d, Office.CHAIR, b);
		List<Election.Transition> done = advanceToEnd();
		assertEquals(b, Government.chair());
		assertEquals(a, Government.viceChair());
		assertEquals(Clerk.How.TIE_BREAK.note, done.get(0).result().offices.get(Office.CHAIR).note);
	}

	@Test
	void noVotesFallBackToTheLongestPlayerBeforeAnyPersona() {
		citizen("Ada");
		UUID b = citizen("Bo");
		citizen("Cy");
		playHours(b, 30);
		nominationOpens();
		votingOpens();
		advanceToEnd();
		assertEquals(b, Government.chair());
	}

	/** The candidate the villagers all pick when the dice always roll the lowest, and a citizen who is someone else. */
	private UUID villagerPick(Office office) {
		return Election.contenders(office, now).stream().map(Election.Contender::id).min(Comparator.naturalOrder()).orElseThrow();
	}

	private UUID otherThan(UUID id) {
		return everyone.stream().filter(c -> !c.equals(id)).findFirst().orElseThrow();
	}

	@Test
	void moreThanHalfOfAllPlayersWinsOutrightWhateverTheVillagersDid() {
		Config.get().electionVillagerVotes = 100;
		Election.random = () -> 0L;
		for (String name : List.of("Ada", "Bo", "Cy", "Di", "Ed")) {
			citizen(name);
		}
		nominationOpens();
		votingOpens();
		UUID rival = villagerPick(Office.CHAIR);
		UUID favourite = otherThan(rival);
		List<UUID> backers = everyone.stream().filter(c -> !c.equals(favourite) && !c.equals(rival)).limit(3).toList();
		for (UUID backer : backers) {
			vote(backer, Office.CHAIR, favourite);
		}
		List<Election.Transition> done = advanceToEnd();
		State.OfficeResult chair = done.get(0).result().offices.get(Office.CHAIR);
		assertEquals(favourite, Government.chair());
		assertEquals(Clerk.How.MAJORITY.note, chair.note);
		State.Tally rivalTally = chair.tally.stream().filter(t -> t.candidate.equals(rival)).findFirst().orElseThrow();
		assertEquals(100, rivalTally.villagers);
	}

	@Test
	void exactlyHalfOfAllPlayersIsNotAMajority() {
		Config.get().electionVillagerVotes = 100;
		Election.random = () -> 0L;
		for (String name : List.of("Ada", "Bo", "Cy", "Di")) {
			citizen(name);
		}
		nominationOpens();
		votingOpens();
		UUID rival = villagerPick(Office.CHAIR);
		UUID favourite = otherThan(rival);
		everyone.stream().filter(c -> !c.equals(favourite) && !c.equals(rival)).limit(2).forEach(c -> vote(c, Office.CHAIR, favourite));
		advanceToEnd();
		assertEquals(rival, Government.chair());
	}

	@Test
	void withoutAMajorityPlayerShareAndVillagerShareAddUp() {
		Config.get().electionVillagerVotes = 10;
		Election.random = () -> 0L;
		for (String name : List.of("Ada", "Bo", "Cy", "Di", "Ed")) {
			citizen(name);
		}
		nominationOpens();
		votingOpens();
		UUID rival = villagerPick(Office.CHAIR);
		UUID favourite = otherThan(rival);
		everyone.stream().filter(c -> !c.equals(favourite) && !c.equals(rival)).limit(2).forEach(c -> vote(c, Office.CHAIR, favourite));
		List<Election.Transition> done = advanceToEnd();
		State.OfficeResult chair = done.get(0).result().offices.get(Office.CHAIR);
		assertEquals(Clerk.How.SCORE.note, chair.note);
		// Two of five players is 40%. All ten villagers is 100%, so the villagers' pick takes it.
		assertEquals(rival, Government.chair());
		assertEquals(2, chair.tally.stream().filter(t -> t.candidate.equals(favourite)).findFirst().orElseThrow().votes);
		assertEquals(10, chair.tally.stream().mapToInt(t -> t.villagers).sum());
	}

	@Test
	void aPersonaWhoWinsHoldsTheSeatAndSwitchesItsPlatformOn() {
		for (String name : List.of("Ada", "Bo", "Cy", "Di")) {
			citizen(name);
		}
		fundTreasury(5_000_000);
		State s = Government.state();
		State.ActivePerk old = new State.ActivePerk();
		old.perk = Perk.DEEP_VEINS;
		s.perks.add(old);
		nominationOpens();
		Npcs.Persona garrick = Npcs.byKey("garrick");
		s.slate = new java.util.ArrayList<>(List.of("garrick", "edda"));
		votingOpens();
		everyone.stream().limit(3).forEach(c -> vote(c, Office.CHAIR, garrick.uuid()));
		advanceToEnd();
		assertEquals(garrick.uuid(), Government.chair());
		assertTrue(Government.isChair(garrick.uuid()));
		assertEquals("Chair", Government.title(garrick.uuid()));
		assertEquals("Garrick Stowe", Citizens.name(garrick.uuid()));
		assertEquals(java.util.Set.of(Perk.MILITIA_DRILLS, Perk.SLAYER_SUBSIDY, Perk.RIFT_WATCH), java.util.Set.copyOf(Perks.active()));
		assertFalse(Perks.isActive(Perk.DEEP_VEINS));
		assertNotNull(Government.viceChair());
		assertFalse(Npcs.is(Government.viceChair()));
	}

	@Test
	void aPersonaChairIsNeverAbsentSoTheViceChairDoesNotTakeOver() {
		UUID a = citizen("Ada");
		Npcs.Persona edda = Npcs.byKey("edda");
		seat(edda.uuid(), a, null);
		pass(30 * DAY);
		assertEquals(edda.uuid(), Government.chair());
		Vacancies.tick(now);
		assertEquals(edda.uuid(), Government.state().chair);
	}

	@Test
	void aPlayerWhoStandsDownIsOffTheBallotAndTheirVotesAreRefused() {
		UUID a = citizen("Ada");
		UUID b = citizen("Bo");
		UUID c = citizen("Cy");
		nominationOpens();
		assertTrue(Election.contenders(Office.CHAIR, now).stream().anyMatch(x -> x.id().equals(a)));
		Election.setStanding(a, Office.CHAIR, false);
		assertTrue(Election.withdrawn(a, Office.CHAIR));
		assertFalse(Election.contenders(Office.CHAIR, now).stream().anyMatch(x -> x.id().equals(a)));
		assertTrue(Election.contenders(Office.JUDGE, now).stream().anyMatch(x -> x.id().equals(a)));
		votingOpens();
		assertNotNull(Election.vote(c, Office.CHAIR, a, now));
		vote(b, Office.JUDGE, a);
		Election.setStanding(a, Office.CHAIR, true);
		vote(c, Office.CHAIR, a);
		Election.setStanding(a, Office.CHAIR, false);
		advanceToEnd();
		assertNotEquals(a, Government.chair());
		assertNotEquals(a, Government.viceChair());
		assertEquals(a, Government.judge());
	}

	@Test
	void ballotsCanBeChangedUntilVotingEndsAndAnyPlayerMayVote() {
		UUID a = citizen("Ada");
		UUID b = citizen("Bo");
		UUID c = citizen("Cy");
		UUID fresh = newcomer("Newt");
		nominationOpens();
		assertNotNull(Election.vote(c, Office.CHAIR, a, now));
		votingOpens();
		assertNotNull(Election.vote(UUID.randomUUID(), Office.CHAIR, a, now));
		assertNotNull(Election.vote(c, Office.CHAIR, UUID.randomUUID(), now));
		assertNotNull(Election.vote(c, Office.JUDGE, Npcs.ROSTER.get(0).uuid(), now));
		vote(fresh, Office.CHAIR, a);
		vote(c, Office.CHAIR, a);
		vote(c, Office.CHAIR, b);
		assertEquals(b, Election.ballot(c, Office.CHAIR));
		assertEquals(2, Election.turnout());
		assertNull(Election.ballot(c, Office.JUDGE));
	}

	@Test
	void whoIsOnTheBallot() {
		UUID a = citizen("Ada");
		UUID gone = citizen("Gone");
		UUID removed = citizen("Rex");
		UUID dictator = citizen("Dee");
		UUID fresh = newcomer("Newt");
		Citizens.seen(gone, now - 15 * DAY);
		assertNull(Election.barred(fresh, Office.CHAIR, now));
		assertTrue(Election.standing(fresh, Office.JUDGE, now));
		assertNotNull(Election.barred(gone, Office.CHAIR, now));
		Government.state().removed.put(removed, now - 10 * DAY);
		assertFalse(Election.standing(removed, Office.CHAIR, now));
		Government.state().removed.put(removed, now - 31 * DAY);
		assertTrue(Election.standing(removed, Office.CHAIR, now));
		Government.state().dictator = dictator;
		assertFalse(Election.standing(dictator, Office.JUDGE, now));
		assertTrue(Election.standing(a, Office.CHAIR, now));
	}

	@Test
	void theBallotListsPersonasFirstThenPlayersByPlaytime() {
		UUID a = citizen("Ada");
		UUID b = citizen("Bo");
		playHours(b, 90);
		nominationOpens();
		List<Election.Contender> chair = Election.contenders(Office.CHAIR, now);
		int personas = Government.state().slate.size();
		assertTrue(personas >= Npcs.MIN_SLATE && personas <= Npcs.MAX_SLATE);
		assertTrue(chair.subList(0, personas).stream().allMatch(Election.Contender::persona));
		assertEquals(b, chair.get(personas).id());
		assertEquals(a, chair.get(personas + 1).id());
		assertTrue(Election.contenders(Office.JUDGE, now).stream().noneMatch(Election.Contender::persona));
	}

	@Test
	void thePlayerbaseIsEveryonePlayersSeenInTheLastFourteenDays() {
		UUID a = citizen("Ada");
		citizen("Bo");
		citizen("Cy");
		UUID dead = citizen("Dead");
		everyone.remove(dead);
		Citizens.seen(dead, now - 20 * DAY);
		assertEquals(3, Citizens.playerbaseSize(now));
		assertTrue(Citizens.inPlayerbase(a, now));
		assertFalse(Citizens.inPlayerbase(dead, now));
		Citizens.seen(dead, now - 14 * DAY);
		assertEquals(4, Citizens.playerbaseSize(now));
		Citizens.seen(dead, now - 14 * DAY - 1);
		assertEquals(3, Citizens.playerbaseSize(now));
		Config.get().electionPlayerbaseDays = 30;
		assertEquals(4, Citizens.playerbaseSize(now));
		Config.get().electionPlayerbaseDays = 14;
		newcomer("Newt");
		assertEquals(4, Citizens.playerbaseSize(now));
		assertTrue(Citizens.playerbase(now).stream().noneMatch(Npcs::is));
	}

	@Test
	void anAccountGoneForTwoWeeksCannotMakeAMajorityImpossible() {
		Config.get().electionVillagerVotes = 100;
		Election.random = () -> 0L;
		citizen("Ada");
		citizen("Bo");
		citizen("Cy");
		UUID dead = citizen("Dead");
		everyone.remove(dead);
		Citizens.seen(dead, now - 20 * DAY);
		nominationOpens();
		votingOpens();
		assertEquals(3, Citizens.playerbaseSize(now));
		UUID rival = villagerPick(Office.CHAIR);
		UUID favourite = otherThan(rival);
		// Two of three live players is a majority. With the dead account counted it would be two of four.
		everyone.stream().filter(c -> !c.equals(favourite)).limit(2).forEach(c -> vote(c, Office.CHAIR, favourite));
		List<Election.Transition> done = advanceToEnd();
		assertEquals(favourite, Government.chair());
		assertEquals(Clerk.How.MAJORITY.note, done.get(0).result().offices.get(Office.CHAIR).note);
	}

	@Test
	void anEmptyServerStillHasAPlayerbaseOfOne() {
		assertEquals(1, Citizens.playerbaseSize(now));
	}

	@Test
	void anOfflineWinnerTakesOfficeAndTheViceCoversOnlyAfterSeventyTwoHours() {
		UUID a = citizen("Ada");
		UUID b = citizen("Bo");
		UUID c = citizen("Cy");
		nominationOpens();
		votingOpens();
		vote(c, Office.CHAIR, a);
		vote(b, Office.CHAIR, a);
		vote(a, Office.CHAIR, b);
		everyone.remove(a);
		Citizens.seen(a, now - 5 * DAY);
		advanceToEnd();
		assertEquals(a, Government.chair());
		pass(71 * HOUR);
		assertEquals(a, Government.chair());
		pass(2 * HOUR);
		assertEquals(b, Government.chair());
		Citizens.seen(a, now);
		assertEquals(a, Government.chair());
	}

	@Test
	void aChairMayServeTwoTermsInARowButNotThree() {
		UUID a = citizen("Ada");
		seat(a, null, null);
		Government.state().chairStreak = 2;
		nominationOpens();
		assertNotNull(Election.barred(a, Office.CHAIR, now));
		assertFalse(Election.standing(a, Office.CHAIR, now));
		assertTrue(Election.standing(a, Office.JUDGE, now));
	}

	@Test
	void theDictatorCannotStandAndTheElectionEndsTheirRule() {
		UUID a = citizen("Ada");
		UUID b = citizen("Bo");
		citizen("Cy");
		seat(b, null, null);
		Government.state().dictator = a;
		assertNull(Government.chair());
		nominationOpens();
		assertFalse(Election.standing(a, Office.CHAIR, now));
		votingOpens();
		advanceToEnd();
		assertNull(Government.dictator());
		assertNotNull(Government.chair());
		assertNotEquals(a, Government.chair());
		assertFalse(Government.isDictator(a));
	}

	@Test
	void aSittingJudgeWhoWinsTheChairLeavesTheBench() {
		UUID a = citizen("Ada");
		citizen("Bo");
		UUID c = citizen("Cy");
		UUID d = citizen("Di");
		seat(null, null, a);
		nominationOpens();
		votingOpens();
		vote(c, Office.CHAIR, a);
		vote(d, Office.CHAIR, a);
		advanceToEnd();
		assertEquals(a, Government.chair());
		assertNotEquals(a, Government.judge());
	}

	@Test
	void adminSteppingMovesThroughEachPhaseAndCountsOnTheWay() {
		assertEquals(List.of(Phase.NOMINATION), Election.stepTo(Phase.NOMINATION, now).stream().map(Election.Transition::entered).toList());
		Government.state().slate.clear();
		assertEquals(List.of(Phase.VOTING, Phase.TERM), Election.stepTo(Phase.TERM, now).stream().map(Election.Transition::entered).toList());
		assertEquals(now + Schedule.VACANT_TERM_MS, Government.state().phaseEnd);
	}
}
