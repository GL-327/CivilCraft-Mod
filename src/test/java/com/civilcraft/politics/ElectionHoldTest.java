package com.civilcraft.politics;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

import com.civilcraft.core.config.Config;

class ElectionHoldTest extends PoliticsFixture {
	@Test
	void aHeldClockLosesNoTimeAndTakesNoVotes() {
		State s = Government.state();
		s.phase = Phase.VOTING;
		s.phaseStart = 1_000;
		s.phaseEnd = 11_000;
		Election.hold(false, 1_000);
		Election.hold(true, 2_000);
		Election.hold(true, 5_000);
		Election.hold(true, 50_000);
		assertEquals(9_000, Election.timeLeft(50_000));
		Election.hold(false, 51_000);
		Election.hold(false, 52_000);
		assertEquals(59_000, s.phaseEnd);
		Config.get().elections = false;
		try {
			assertEquals(Election.CLOSED, Election.voterProblem(java.util.UUID.randomUUID(), 52_000));
		} finally {
			Config.get().elections = true;
		}
	}
}
