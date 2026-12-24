package com.civilcraft.politics;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.politics.Clerk.Entrant;
import com.civilcraft.politics.Clerk.How;
import com.civilcraft.politics.Clerk.Member;
import com.civilcraft.politics.Clerk.Race;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.UUID;
import org.junit.jupiter.api.Test;

/** The dull-case rules on their own, with no server and no clock but the numbers passed in. */
class ClerkTest {
	private static final long NOW = 1_800_000_000_000L;
	private static final long HOUR = Government.HOUR;
	private static final long DAY = Government.DAY;

	private static UUID id(int n) {
		return new UUID(0, n);
	}

	private static Entrant entrant(int n, int playerVotes, int villagerVotes, long playHours) {
		return new Entrant(id(n), playerVotes, villagerVotes, playHours * HOUR, NOW);
	}

	private static Race rank(int playerbase, int villagers, Entrant... entrants) {
		return Clerk.rank(List.of(entrants), playerbase, villagers);
	}

	@Test
	void nobodyStandingGivesNoWinner() {
		Race race = rank(10, 100);
		assertNull(race.winner());
		assertEquals(How.NONE, race.how());
	}

	@Test
	void aLoneCandidateWinsUnopposedWithNoVotes() {
		Race race = rank(10, 100, entrant(1, 0, 0, 20));
		assertEquals(id(1), race.winner());
		assertEquals(How.UNOPPOSED, race.how());
		assertNull(race.runnerUp());
	}

	@Test
	void moreThanHalfOfAllPlayersWinsOutrightWhateverTheVillagersDid() {
		Race race = rank(11, 50, entrant(1, 1, 40, 20), entrant(2, 6, 0, 10), entrant(3, 0, 10, 50));
		assertEquals(id(2), race.winner());
		assertEquals(How.MAJORITY, race.how());
		assertEquals(id(1), race.runnerUp());
	}

	@Test
	void exactlyHalfOfAllPlayersIsNotAMajority() {
		assertFalse(Clerk.majority(entrant(1, 5, 0, 1), 10));
		assertTrue(Clerk.majority(entrant(1, 6, 0, 1), 10));
		Race race = rank(10, 20, entrant(1, 5, 0, 20), entrant(2, 0, 20, 10));
		assertEquals(id(2), race.winner());
		assertEquals(How.SCORE, race.how());
	}

	@Test
	void withoutAMajorityTheScoreIsPlayerShareAndVillagerShare() {
		// Playerbase 10, 20 villagers. A: 3/10 + 2/20 = 0.40. B: 2/10 + 8/20 = 0.60. C: 4/10 + 0 = 0.40.
		Race race = rank(10, 20, entrant(1, 3, 2, 20), entrant(2, 2, 8, 10), entrant(3, 4, 0, 50));
		assertEquals(id(2), race.winner());
		assertEquals(How.SCORE, race.how());
		assertEquals(List.of(id(2), id(3), id(1)), race.ranked().stream().map(Entrant::id).toList());
		assertEquals(80, Clerk.score(entrant(1, 3, 2, 0), 10, 20));
		assertEquals(120, Clerk.score(entrant(2, 2, 8, 0), 10, 20));
	}

	@Test
	void withNoVillagersTheScoreIsPlayerShareAlone() {
		Race race = rank(10, 0, entrant(1, 2, 0, 20), entrant(2, 3, 0, 10));
		assertEquals(id(2), race.winner());
		assertEquals(How.SCORE, race.how());
	}

	@Test
	void aTieGoesToMorePlayerVotesThenTheLongerPlayerThenTheLowerId() {
		// Playerbase 10, 10 villagers: A 2/10 = 0.2 and B 0 + 2/10 = 0.2.
		Race byPlayers = rank(10, 10, entrant(2, 0, 2, 90), entrant(1, 2, 0, 5));
		assertEquals(id(1), byPlayers.winner());
		assertEquals(How.TIE_BREAK, byPlayers.how());
		assertEquals(id(2), rank(10, 10, entrant(1, 1, 1, 20), entrant(2, 1, 1, 30)).winner());
		assertEquals(id(1), rank(10, 10, entrant(2, 1, 1, 20), entrant(1, 1, 1, 20)).winner());
	}

	@Test
	void villagersEachPickOneCandidateAtRandom() {
		List<UUID> ids = List.of(id(1), id(2), id(3));
		Map<UUID, Integer> picks = Clerk.villagerVotes(ids, 300, new Random(5));
		assertEquals(300, picks.values().stream().mapToInt(Integer::intValue).sum());
		assertTrue(picks.keySet().stream().allMatch(ids::contains));
		assertTrue(picks.values().stream().allMatch(n -> n > 50));
		assertEquals(picks, Clerk.villagerVotes(ids, 300, new Random(5)));
		assertTrue(Clerk.villagerVotes(List.of(), 300, new Random(5)).isEmpty());
		assertTrue(Clerk.villagerVotes(ids, 0, new Random(5)).isEmpty());
	}

	@Test
	void aCandidateAwayForAWeekIsSkippedAndGetsNoVillagers() {
		Entrant gone = new Entrant(id(1), 9, 0, 90 * HOUR, NOW - 8 * DAY);
		Race race = Clerk.count(List.of(gone, entrant(2, 0, 0, 10)), 20, 50, new Random(1), NOW);
		assertEquals(id(2), race.winner());
		assertEquals(How.UNOPPOSED, race.how());
		assertEquals(50, race.winner() == null ? 0 : race.ranked().get(0).villagerVotes());
		assertTrue(Clerk.count(List.of(gone), 20, 50, new Random(1), NOW).ranked().isEmpty());
	}

	@Test
	void theClerkAppointsTheLongestPlayedActiveCitizenWhoHoldsNothing() {
		List<Member> pool = List.of(new Member(id(1), 90 * HOUR, NOW - 9 * DAY), new Member(id(2), 40 * HOUR, NOW), new Member(id(3), 60 * HOUR, NOW), new Member(id(4), 60 * HOUR, NOW - HOUR));
		assertEquals(id(3), Clerk.appoint(pool, Set.of(), NOW));
		assertEquals(id(4), Clerk.appoint(pool, Set.of(id(3)), NOW));
		assertNull(Clerk.appoint(pool, Set.of(id(2), id(3), id(4)), NOW));
		assertNull(Clerk.appoint(List.of(), Set.of(), NOW));
	}

	@Test
	void aPartyLeaderWhoLeftHandsOverToTheLongestPlayedActiveMember() {
		List<Member> members = List.of(new Member(id(1), 90 * HOUR, NOW - 20 * DAY), new Member(id(2), 40 * HOUR, NOW), new Member(id(3), 70 * HOUR, NOW - 2 * DAY));
		assertTrue(Clerk.left(NOW - 20 * DAY, NOW));
		assertEquals(id(3), Clerk.heir(members, id(1), NOW));
		assertNull(Clerk.heir(List.of(new Member(id(1), HOUR, NOW)), id(1), NOW));
	}

	@Test
	void aPartyNobodyHasVisitedFor45DaysIsAGhost() {
		assertTrue(Clerk.ghostParty(List.of(new Member(id(1), HOUR, NOW - 46 * DAY), new Member(id(2), HOUR, NOW - 50 * DAY)), NOW));
		assertFalse(Clerk.ghostParty(List.of(new Member(id(1), HOUR, NOW - 46 * DAY), new Member(id(2), HOUR, NOW - 2 * DAY)), NOW));
	}

	@Test
	void aVacantSeatWaitsADayForAnElection() {
		assertFalse(Clerk.vacancyDue(NOW - 23 * HOUR, NOW));
		assertTrue(Clerk.vacancyDue(NOW - 24 * HOUR, NOW));
	}
}
