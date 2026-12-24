package com.civilcraft.fishing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.fishing.TrapRules.Kind;
import org.junit.jupiter.api.Test;

class TrapRulesTest {
	private static final long MIN = 60_000;

	@Test
	void oneFishAnIntervalUpToWhatTheTrapHolds() {
		assertEquals(0, TrapRules.made(Kind.REED, 19 * MIN, 0));
		assertEquals(1, TrapRules.made(Kind.REED, 20 * MIN, 0));
		assertEquals(3, TrapRules.made(Kind.REED, 61 * MIN, 0));
		assertEquals(2, TrapRules.made(Kind.REED, 1_000 * MIN, 10));
		assertEquals(0, TrapRules.made(Kind.REED, 1_000 * MIN, 12));
		assertEquals(0, TrapRules.made(Kind.WIRE, -5, 0));
	}

	@Test
	void unfinishedTimeIsKeptButAFullTrapStartsFresh() {
		assertEquals(40 * MIN, TrapRules.nextStart(Kind.REED, 0, 50 * MIN, 2, 2));
		assertEquals(50 * MIN, TrapRules.nextStart(Kind.REED, 0, 50 * MIN, 2, 12));
	}

	@Test
	void aTrapNeverOutEarnsAnAnglerAtTheRod() {
		for (Kind kind : Kind.values()) {
			assertTrue(TrapRules.perHour(kind) <= 5, kind.label);
			assertTrue(kind.capacity <= 24);
		}
		assertTrue(TrapRules.perHour(Kind.WIRE) * TrapRules.MAX_PER_PLAYER <= 20, "four wire traps are a few fish an hour, not a fishery");
	}

	@Test
	void trapsOnlyTakePlainFish() {
		assertTrue(TrapRules.takes(Kind.REED, FishCatalog.byId("perch")));
		assertFalse(TrapRules.takes(Kind.REED, FishCatalog.byId("pike")));
		assertTrue(TrapRules.takes(Kind.WIRE, FishCatalog.byId("pike")));
		assertFalse(TrapRules.takes(Kind.WIRE, FishCatalog.byId("sturgeon")));
		assertFalse(TrapRules.takes(Kind.WIRE, FishCatalog.byId("static_trout")));
		assertFalse(TrapRules.takes(Kind.WIRE, FishCatalog.byId("oarfish")));
		assertFalse(TrapRules.takes(Kind.WIRE, FishCatalog.byId("cod")));
	}
}
