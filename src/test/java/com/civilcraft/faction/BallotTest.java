package com.civilcraft.faction;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class BallotTest {
	private static List<UUID> group(int size) {
		List<UUID> members = new ArrayList<>();
		for (int i = 0; i < size; i++) {
			members.add(UUID.randomUUID());
		}
		return members;
	}

	private static Ballot request() {
		Ballot ballot = new Ballot();
		ballot.applicant = UUID.randomUUID();
		ballot.agreed = true;
		return ballot;
	}

	@Test
	void anAskPassesAtTheNeededYesesForEverySize() {
		for (int size = 1; size <= 6; size++) {
			List<UUID> members = group(size);
			Ballot ballot = request();
			int needed = FactionRules.needed(size);
			for (int i = 0; i < needed - 1; i++) {
				ballot.vote(members.get(i), true);
			}
			if (needed > 1) {
				assertEquals(Ballot.Outcome.OPEN, ballot.outcome(members), "one short in a group of " + size);
			}
			ballot.vote(members.get(needed - 1), true);
			assertEquals(Ballot.Outcome.PASSED, ballot.outcome(members), "group of " + size);
		}
	}

	@Test
	void aLeadersInvitationCountsAsTheLeadersYes() {
		List<UUID> members = group(1);
		Ballot invitation = new Ballot();
		invitation.applicant = UUID.randomUUID();
		invitation.vote(members.getFirst(), true);
		assertEquals(Ballot.Outcome.OPEN, invitation.outcome(members), "the invited one has not said yes");
		invitation.agreed = true;
		assertEquals(Ballot.Outcome.PASSED, invitation.outcome(members));
	}

	@Test
	void aLeadersYesAloneIsNotEnoughForABiggerFaction() {
		List<UUID> members = group(4);
		Ballot invitation = new Ballot();
		invitation.applicant = UUID.randomUUID();
		invitation.agreed = true;
		invitation.vote(members.getFirst(), true);
		assertEquals(Ballot.Outcome.OPEN, invitation.outcome(members));
		invitation.vote(members.get(1), true);
		invitation.vote(members.get(2), true);
		assertEquals(Ballot.Outcome.PASSED, invitation.outcome(members));
	}

	@Test
	void enoughNoVotesRefuseBecauseTheYesCanNoLongerReachTheMark() {
		List<UUID> members = group(4);
		Ballot ballot = request();
		ballot.vote(members.get(0), false);
		assertEquals(Ballot.Outcome.OPEN, ballot.outcome(members));
		ballot.vote(members.get(1), false);
		assertEquals(Ballot.Outcome.REFUSED, ballot.outcome(members));
	}

	@Test
	void aMemberCanChangeTheirVote() {
		List<UUID> members = group(2);
		Ballot ballot = request();
		ballot.vote(members.get(0), false);
		assertEquals(Ballot.Outcome.REFUSED, ballot.outcome(members));
		ballot.vote(members.get(0), true);
		ballot.vote(members.get(1), true);
		assertEquals(Ballot.Outcome.PASSED, ballot.outcome(members));
		assertEquals(0, ballot.no.size());
	}

	@Test
	void theWordOfSomeoneWhoLeftIsNotCounted() {
		List<UUID> members = group(3);
		Ballot ballot = request();
		ballot.vote(members.get(0), true);
		ballot.vote(members.get(1), true);
		ballot.vote(UUID.randomUUID(), true);
		assertEquals(Ballot.Outcome.OPEN, ballot.outcome(members));
		ballot.vote(members.get(2), true);
		assertEquals(Ballot.Outcome.PASSED, ballot.outcome(members));
	}

	@Test
	void whenAMemberLeavesTheMarkFallsWithTheGroup() {
		List<UUID> members = group(4);
		Ballot ballot = request();
		ballot.vote(members.get(0), true);
		ballot.vote(members.get(1), true);
		assertEquals(Ballot.Outcome.OPEN, ballot.outcome(members));
		members.remove(3);
		members.remove(2);
		assertEquals(Ballot.Outcome.PASSED, ballot.outcome(members));
	}
}
