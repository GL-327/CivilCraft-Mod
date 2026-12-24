package com.civilcraft.world.copies.valhalla;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.valhalla.Trials.Params;
import com.civilcraft.world.copies.valhalla.Trials.Progress;
import com.civilcraft.world.copies.valhalla.Trials.Result;
import org.junit.jupiter.api.Test;

class TrialsTest {
	private static final Params P = new Params(20, 10, 10, 10, 3, 10, 50);
	private final Trials trials = new Trials(P);

	private static Progress at(int stage) {
		Progress p = new Progress();
		p.stage = stage;
		return p;
	}

	@Test
	void courageNeedsTheFallAndTheWater() {
		Progress p = at(0);
		Result fail = trials.enteredPool(p, 0, 5);
		assertTrue(fail.failed());
		assertEquals(0, p.stage);
		assertEquals(0, trials.enteredPool(p, 10, 30).kind().ordinal(), "waiting after a fail");
		assertTrue(trials.enteredPool(p, 50, 30).progressed());
		assertEquals(1, p.stage);
	}

	@Test
	void aLongFallThatEndsOnAFloorIsATryAndAShortOneIsNothing() {
		Progress p = at(0);
		assertTrue(trials.fellElsewhere(p, 0).failed());
		assertEquals(0, p.stage);
		assertEquals(Trials.Kind.NOTHING, trials.fellElsewhere(p, 10).kind(), "no second try inside the wait");
		assertEquals(Trials.Kind.NOTHING, trials.fellElsewhere(at(2), 0).kind(), "and it is only the first trial's");
		assertTrue(trials.enteredPool(p, 300, 30).progressed());
	}

	@Test
	void mercyNeedsFoodAndALiveWolf() {
		Progress p = at(1);
		assertFalse(trials.wolfAliveTick(p, 0).progressed());
		trials.fedWolf(p, 0);
		for (int i = 0; i < 9; i++) {
			assertFalse(trials.wolfAliveTick(p, i).progressed());
		}
		assertTrue(trials.wolfAliveTick(p, 9).progressed());
		assertEquals(2, p.stage);
	}

	@Test
	void mercyFailsWhenTheWolfDies() {
		Progress p = at(1);
		assertEquals(Trials.Kind.NOTHING, trials.wolfDied(p, 0).kind(), "unfed wolf dying is nobody's fault");
		trials.fedWolf(p, 0);
		trials.wolfAliveTick(p, 1);
		assertTrue(trials.wolfDied(p, 2).failed());
		assertEquals(1, p.stage);
		assertEquals(0, p.counter);
		assertFalse(p.flag);
	}

	@Test
	void patienceCountsOnlyWhenStillAndNear() {
		Progress p = at(2);
		for (int i = 0; i < 9; i++) {
			trials.stillTick(p, i, true, true);
		}
		assertTrue(trials.stillTick(p, 9, true, true).progressed());
		assertEquals(3, p.stage);
	}

	@Test
	void patienceFailsOnMovementAndResetsWhenAway() {
		Progress p = at(2);
		trials.stillTick(p, 0, true, true);
		assertTrue(trials.stillTick(p, 1, true, false).failed());
		Progress q = at(2);
		trials.stillTick(q, 0, true, true);
		assertEquals(Trials.Kind.NOTHING, trials.stillTick(q, 1, false, true).kind());
		assertEquals(0, q.counter);
		assertEquals(Trials.Kind.NOTHING, trials.stillTick(q, 2, true, false).kind(), "restless but not counting is no failure");
	}

	@Test
	void strengthNeedsTheShieldUpInTheMiddle() {
		Progress p = at(3);
		for (int i = 0; i < 9; i++) {
			trials.shieldTick(p, i, true, true);
		}
		assertTrue(trials.shieldTick(p, 9, true, true).progressed());
		assertEquals(4, p.stage);
	}

	@Test
	void strengthFailsOnAStrikeOrALongGap() {
		Progress p = at(3);
		trials.shieldTick(p, 0, true, true);
		assertTrue(trials.struckFighter(p, 1).failed());
		Progress q = at(3);
		trials.shieldTick(q, 0, true, true);
		for (int i = 0; i < 3; i++) {
			assertFalse(trials.shieldTick(q, 1 + i, true, false).failed());
		}
		assertTrue(trials.shieldTick(q, 5, true, false).failed());
		Progress r = at(3);
		trials.shieldTick(r, 0, true, true);
		trials.shieldTick(r, 1, true, false);
		trials.shieldTick(r, 2, true, true);
		assertEquals(0, r.gap, "a short drop of the arm is forgiven");
	}

	@Test
	void honestyNeedsThePurseInTheBowl() {
		Progress p = at(4);
		assertFalse(trials.purseBowled(p, 0).progressed(), "an empty hand has nothing to give");
		trials.purseTaken(p, 0);
		assertTrue(trials.purseBowled(p, 1).progressed());
		assertEquals(5, p.stage);
	}

	@Test
	void honestyFailsWhenTheHallIsLeftWithIt() {
		Progress p = at(4);
		assertEquals(Trials.Kind.NOTHING, trials.leftHallWithPurse(p, 0).kind());
		trials.purseTaken(p, 0);
		assertTrue(trials.leftHallWithPurse(p, 1).failed());
		assertEquals(4, p.stage);
		assertFalse(p.flag);
	}

	@Test
	void givingNeedsTheLevelsAndTakesNothingOtherwise() {
		Progress p = at(5);
		Result poor = trials.paidLevels(p, 0, 9);
		assertTrue(poor.failed());
		assertEquals(0, p.retryAt, "a poor try has no wait");
		assertTrue(trials.paidLevels(p, 0, 10).progressed());
		assertTrue(p.done());
		assertTrue(trials.canPay(10));
		assertFalse(trials.canPay(9));
	}

	@Test
	void laterEventsDoNothingOutOfOrder() {
		Progress p = at(0);
		assertEquals(Trials.Kind.NOTHING, trials.paidLevels(p, 0, 99).kind());
		trials.purseTaken(p, 0);
		assertEquals(Trials.Kind.NOTHING, trials.purseBowled(p, 1).kind());
		trials.fedWolf(p, 0);
		assertEquals(Trials.Kind.NOTHING, trials.wolfAliveTick(p, 1).kind());
		for (int i = 0; i < 20; i++) {
			assertEquals(Trials.Kind.NOTHING, trials.stillTick(p, i, true, true).kind());
			assertEquals(Trials.Kind.NOTHING, trials.shieldTick(p, i, true, true).kind());
		}
		assertEquals(0, p.stage);
		assertFalse(p.flag);
		assertEquals(Trials.Kind.NOTHING, trials.enteredPool(at(6), 0, 99).kind(), "nothing after the last");
	}

	@Test
	void theWholeChainInOrder() {
		Progress p = new Progress();
		assertTrue(trials.enteredPool(p, 0, 25).progressed());
		trials.fedWolf(p, 0);
		for (int i = 0; i < 10; i++) {
			trials.wolfAliveTick(p, i);
		}
		assertEquals(2, p.stage);
		for (int i = 0; i < 10; i++) {
			trials.stillTick(p, i, true, true);
		}
		assertEquals(3, p.stage);
		for (int i = 0; i < 10; i++) {
			trials.shieldTick(p, i, true, true);
		}
		assertEquals(4, p.stage);
		trials.purseTaken(p, 0);
		assertTrue(trials.purseBowled(p, 1).progressed());
		assertTrue(trials.paidLevels(p, 2, 12).progressed());
		assertEquals(Trials.COUNT, p.stage);
	}

	@Test
	void setClampsAndClears() {
		Progress p = at(2);
		p.counter = 4;
		p.flag = true;
		Trials.set(p, 99);
		assertEquals(6, p.stage);
		Trials.set(p, -3);
		assertEquals(0, p.stage);
		assertEquals(0, p.counter);
		assertFalse(p.flag);
	}
}
