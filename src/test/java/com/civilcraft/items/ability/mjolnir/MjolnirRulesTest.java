package com.civilcraft.items.ability.mjolnir;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.ability.mjolnir.MjolnirRules.Cause;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.State;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.Verdict;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.Where;
import org.junit.jupiter.api.Test;

class MjolnirRulesTest {
	private static State fresh() {
		State state = new State();
		state.ensure("one", 0);
		return state;
	}

	@Test
	void creativeAndFlaggedPlayersAreWorthyAndOthersAreNot() {
		assertTrue(MjolnirRules.worthy(true, false));
		assertTrue(MjolnirRules.worthy(false, true));
		assertFalse(MjolnirRules.worthy(false, false));
	}

	@Test
	void onlyAWorthyPlayerLiftsItFromThePodiumAndOnlyFromThePodium() {
		State state = fresh();
		assertTrue(state.mayLift(true, false));
		assertFalse(state.mayLift(false, false));
		state.heldBy("a", "A", 5);
		assertFalse(state.mayLift(true, true));
	}

	@Test
	void theFlagCanBeGivenAndTakenAndSaysSoOnlyWhenItChanged() {
		State state = fresh();
		assertTrue(state.setWorthy("a", true));
		assertFalse(state.setWorthy("a", true));
		assertTrue(state.isWorthy("a"));
		assertTrue(state.setWorthy("a", false));
		assertFalse(state.isWorthy("a"));
		assertFalse(state.setWorthy("a", false));
	}

	@Test
	void theFirstIdIsKeptAndNeverReplacedByEnsure() {
		State state = fresh();
		state.ensure("two", 10);
		assertEquals("one", state.id);
	}

	@Test
	void chargeFallsInFlightAndRefillsFasterInRainAndFastestInThunder() {
		double calm = MjolnirRules.charge(50, 100, false, false, false, 1, 0.1, 4, 8);
		double rain = MjolnirRules.charge(50, 100, false, true, false, 1, 0.1, 4, 8);
		double thunder = MjolnirRules.charge(50, 100, false, true, true, 1, 0.1, 4, 8);
		assertTrue(calm < rain && rain < thunder);
		assertEquals(49, MjolnirRules.charge(50, 100, true, true, true, 1, 0.1, 4, 8));
		assertEquals(0, MjolnirRules.charge(0.5, 100, true, false, false, 1, 0.1, 4, 8));
		assertEquals(100, MjolnirRules.charge(99.99, 100, false, true, true, 1, 0.1, 4, 8));
	}

	@Test
	void aFlightNeedsPartOfTheMeterToStart() {
		assertTrue(MjolnirRules.canSpin(30, 100, 0.25));
		assertFalse(MjolnirRules.canSpin(24, 100, 0.25));
	}

	@Test
	void flightStartsSlowTopsOutAndGlidesOnAnEmptyMeter() {
		double start = MjolnirRules.flightSpeed(0, 60, 0.6, 1.6, 1);
		double mid = MjolnirRules.flightSpeed(30, 60, 0.6, 1.6, 1);
		double top = MjolnirRules.flightSpeed(600, 60, 0.6, 1.6, 1);
		assertEquals(0.6, start, 1e-9);
		assertTrue(mid > start && mid < top);
		assertEquals(1.6, top, 1e-9);
		assertEquals(0.96, MjolnirRules.flightSpeed(600, 60, 0.6, 1.6, 0), 1e-9);
	}

	@Test
	void steeringTurnsAtMostTheAllowedAngleAndStaysAUnitVector() {
		double[] east = {1, 0, 0};
		double[] north = {0, 0, -1};
		double[] turned = MjolnirRules.steer(east, north, 10);
		double angle = Math.toDegrees(Math.acos(turned[0] * east[0] + turned[1] * east[1] + turned[2] * east[2]));
		assertEquals(10, angle, 0.5);
		assertEquals(1, Math.sqrt(turned[0] * turned[0] + turned[1] * turned[1] + turned[2] * turned[2]), 1e-9);
		assertEquals(-1, MjolnirRules.steer(east, north, 100)[2], 1e-9);
		double[] about = MjolnirRules.steer(east, new double[] {-1, 0, 0}, 10);
		assertTrue(about[1] > 0.1, "looking straight back turns up instead of stalling");
	}

	@Test
	void theHolderTakesFarLessFromTheStormAndFallsAndABitLessFromTheRest() {
		assertEquals(0.1, MjolnirRules.damageTaken(Cause.LIGHTNING, 0.9, 0.2), 1e-9);
		assertEquals(0.1, MjolnirRules.damageTaken(Cause.FALL, 0.9, 0.2), 1e-9);
		assertEquals(0.8, MjolnirRules.damageTaken(Cause.OTHER, 0.9, 0.2), 1e-9);
		assertEquals(1, MjolnirRules.damageTaken(Cause.OTHER, 0, 0), 1e-9);
	}

	@Test
	void aChainWeakensWithEveryJump() {
		assertEquals(100, MjolnirRules.chainDamage(100, 0, 0.6), 1e-9);
		assertEquals(60, MjolnirRules.chainDamage(100, 1, 0.6), 1e-9);
		assertEquals(36, MjolnirRules.chainDamage(100, 2, 0.6), 1e-9);
	}

	@Test
	void theWeatherWaitCountsDownToZero() {
		long ten = 10 * 60_000L;
		assertEquals(600, MjolnirRules.weatherWaitSeconds(1_000, 1_000, ten));
		assertEquals(1, MjolnirRules.weatherWaitSeconds(1_000 + ten - 1, 1_000, ten));
		assertEquals(0, MjolnirRules.weatherWaitSeconds(1_000 + ten, 1_000, ten));
		assertEquals(0, MjolnirRules.weatherWaitSeconds(5, 0, 0));
	}

	@Test
	void strikeSpotsStayInsideTheRadiusAndApartAndRepeatForASeed() {
		var spots = MjolnirRules.strikeSpots(8, 10, 42);
		assertEquals(8, spots.size());
		for (double[] spot : spots) {
			assertTrue(Math.hypot(spot[0], spot[1]) <= 10 + 1e-9);
		}
		for (int a = 0; a < spots.size(); a++) {
			for (int b = a + 1; b < spots.size(); b++) {
				assertTrue(Math.hypot(spots.get(a)[0] - spots.get(b)[0], spots.get(a)[1] - spots.get(b)[1]) >= 2);
			}
		}
		assertEquals(spots.get(3)[0], MjolnirRules.strikeSpots(8, 10, 42).get(3)[0]);
	}

	@Test
	void theRegisteredStackAtTheRecordedPlaceIsKept() {
		State state = fresh();
		state.heldBy("alice", "Alice", 10);
		assertEquals(Verdict.KEEP, state.see("one", false, Where.HELD, "alice"));
	}

	@Test
	void aStackWithAnotherIdOrNoIdIsRemoved() {
		State state = fresh();
		state.heldBy("alice", "Alice", 10);
		assertEquals(Verdict.REMOVE, state.see("other", false, Where.HELD, "alice"));
		assertEquals(Verdict.REMOVE, state.see(null, false, Where.HELD, "alice"));
		assertEquals(Verdict.REMOVE, state.see("", false, Where.HELD, "alice"));
	}

	@Test
	void aSecondStackWithTheRightIdInAnotherPlaceIsADupe() {
		State state = fresh();
		state.heldBy("alice", "Alice", 10);
		assertEquals(Verdict.REMOVE, state.see("one", false, Where.HELD, "bob"));
		assertEquals(Verdict.REMOVE, state.see("one", false, Where.CONTAINER, "chest"));
		assertEquals(Verdict.REMOVE, state.see("one", false, Where.DROPPED, "entity"));
	}

	@Test
	void nothingIsAStackWhileItStandsOnThePodium() {
		State state = fresh();
		assertEquals(Verdict.REMOVE, state.see("one", false, Where.HELD, "alice"));
		assertEquals(Verdict.REMOVE, state.see("one", false, Where.PODIUM, ""));
	}

	@Test
	void aTestingCopyIsNeverCountedAndNeverTouchesTheRecord() {
		State state = fresh();
		assertEquals(Verdict.TESTING, state.see("anything", true, Where.HELD, "alice"));
		assertEquals(Where.PODIUM, state.where);
		assertEquals("one", state.id);
	}

	@Test
	void aContainerWithNoKeyYetTakesTheFirstSightingAndRefusesAnotherChest() {
		State state = fresh();
		state.heldBy("alice", "Alice", 10);
		state.storedIn("", 20);
		assertEquals(Verdict.KEEP, state.see("one", false, Where.CONTAINER, "dim|1|2|3"));
		assertEquals(Verdict.KEEP, state.see("one", false, Where.CONTAINER, "dim|1|2|3"));
		assertEquals(Verdict.REMOVE, state.see("one", false, Where.CONTAINER, "dim|9|9|9"));
	}

	@Test
	void aDroppedHammerIsTheEntityItWasDroppedAs() {
		State state = fresh();
		state.heldBy("alice", "Alice", 10);
		state.droppedAs("item-1", "minecraft:overworld", 1, 64, 2, 30);
		assertEquals(Verdict.KEEP, state.see("one", false, Where.DROPPED, "item-1"));
		assertEquals(Verdict.REMOVE, state.see("one", false, Where.DROPPED, "item-2"));
		assertEquals(64, state.y);
	}

	@Test
	void everyLossSendsItBackWithANewIdSoOldStacksBecomeCopies() {
		for (MjolnirRules.Loss loss : MjolnirRules.Loss.values()) {
			State state = fresh();
			state.heldBy("alice", "Alice", 10);
			String before = state.id;
			String after = state.backToPodium("id-" + loss, 50);
			assertEquals(Where.PODIUM, state.where, loss.name());
			assertNotEquals(before, after);
			assertEquals(Verdict.REMOVE, state.see(before, false, Where.HELD, "alice"));
			assertEquals("alice", state.lastHolder);
		}
	}

	@Test
	void aHolderAwayLongerThanTheLimitLosesItAndTheClockRestartsOnEverySighting() {
		State state = fresh();
		state.heldBy("alice", "Alice", 0);
		assertFalse(state.awayTooLong(13 * MjolnirRules.DAY_MS, 14));
		assertTrue(state.awayTooLong(15 * MjolnirRules.DAY_MS, 14));
		state.touch(14 * MjolnirRules.DAY_MS);
		assertFalse(state.awayTooLong(15 * MjolnirRules.DAY_MS, 14));
		assertFalse(state.awayTooLong(100 * MjolnirRules.DAY_MS, 0), "zero days turns the rule off");
		state.backToPodium("two", 16 * MjolnirRules.DAY_MS);
		assertFalse(state.awayTooLong(900 * MjolnirRules.DAY_MS, 14), "on the podium it is never away");
	}

	@Test
	void aTestingCopyIsValidOnlyForItsOwnerWhileOnlineAndInCreative() {
		assertTrue(MjolnirRules.testingCopyValid("a", "a", true, true));
		assertFalse(MjolnirRules.testingCopyValid("a", "b", true, true));
		assertFalse(MjolnirRules.testingCopyValid("a", "a", false, true));
		assertFalse(MjolnirRules.testingCopyValid("a", "a", true, false));
		assertFalse(MjolnirRules.testingCopyValid("", "a", true, true));
	}

	@Test
	void theRecordSurvivesBeingSavedAndRead() {
		State state = fresh();
		state.heldBy("alice", "Alice", 123);
		state.setWorthy("alice", true);
		state.podiumDimension = "minecraft:the_end";
		state.podiumX = 4;
		state.weatherAt = 99;
		State back = com.civilcraft.core.data.Json.GSON.fromJson(com.civilcraft.core.data.Json.GSON.toJson(state), State.class);
		assertEquals(Where.HELD, back.where);
		assertEquals("one", back.id);
		assertEquals("alice", back.key);
		assertEquals(123, back.seenAt);
		assertTrue(back.isWorthy("alice"));
		assertEquals("minecraft:the_end", back.podiumDimension);
		assertEquals(4, back.podiumX);
		assertEquals(99, back.weatherAt);
	}

	@Test
	void aFileFromBeforeTheHammerReadsAsAFreshRecord() {
		State back = com.civilcraft.core.data.Json.GSON.fromJson("{}", State.class);
		assertFalse(back.registered());
		back.ensure("first", 5);
		assertEquals(Where.PODIUM, back.where);
		assertEquals("first", back.id);
	}
}
