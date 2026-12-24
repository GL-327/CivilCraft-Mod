package com.civilcraft.world.labs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

/** The order a doorway is rebuilt in and how many parts each step still wants. */
class PartsTest {
	private static Parts.Progress fresh() {
		return new Parts.Progress(4, 16, 4, 9, false, false, true);
	}

	@Test
	void aWreckOpensEverythingButTheLeavesAndTheStart() {
		assertEquals(List.of(Parts.Step.RING, Parts.Step.COOLANT, Parts.Step.CABLE, Parts.Step.POWER), Parts.open(fresh()));
		assertEquals(Parts.Step.RING, Parts.waitsOn(Parts.Step.LEAVES, fresh()));
	}

	@Test
	void theLeavesWaitForAWholeRing() {
		Parts.Progress ring = new Parts.Progress(0, 16, 4, 9, false, false, true);
		assertTrue(Parts.open(ring).contains(Parts.Step.LEAVES));
		assertNull(Parts.waitsOn(Parts.Step.LEAVES, ring));
	}

	@Test
	void itStartsOnlyWhenEverythingIsInAndTheDeskIsThere() {
		Parts.Progress built = new Parts.Progress(0, 0, 0, 0, true, false, true);
		assertEquals(List.of(Parts.Step.START), Parts.open(built));
		assertTrue(Parts.ready(built));
		assertFalse(Parts.ready(new Parts.Progress(0, 0, 0, 0, true, false, false)));
		assertFalse(Parts.ready(new Parts.Progress(0, 0, 1, 0, true, false, true)));
	}

	@Test
	void itRunsWhenStartedAndGoesDarkWithoutItsDesk() {
		assertTrue(Parts.running(new Parts.Progress(0, 0, 0, 0, true, true, true)));
		assertFalse(Parts.running(new Parts.Progress(0, 0, 0, 0, true, true, false)));
		assertFalse(Parts.running(new Parts.Progress(0, 0, 0, 0, true, false, true)));
		assertTrue(Parts.open(new Parts.Progress(0, 0, 0, 0, true, true, true)).isEmpty());
	}

	@Test
	void eachPartLaysItsShareAndTheLastOneTakesWhatIsLeft() {
		assertEquals(4, Parts.wanted(Parts.Step.COOLANT, fresh()));
		assertEquals(3, Parts.wanted(Parts.Step.CABLE, fresh()));
		assertEquals(1, Parts.wanted(Parts.Step.COOLANT, new Parts.Progress(0, 1, 0, 0, true, false, true)));
		assertEquals(5, Parts.wanted(Parts.Step.COOLANT, new Parts.Progress(0, 20, 0, 0, true, false, true)));
		assertEquals(4, Parts.wanted(Parts.Step.RING, fresh()));
		assertEquals(1, Parts.wanted(Parts.Step.POWER, fresh()));
		assertEquals(0, Parts.items(0, 3));
	}

	@Test
	void everyPartBelongsToOneStep() {
		assertEquals(Parts.Step.RING, Parts.stepFor(Parts.SEGMENT));
		assertEquals(Parts.Step.LEAVES, Parts.stepFor("aperture_leaf"));
		assertEquals(Parts.Step.COOLANT, Parts.stepFor("coolant_line"));
		assertEquals(Parts.Step.CABLE, Parts.stepFor(Parts.CABLE));
		assertEquals(Parts.Step.POWER, Parts.stepFor(Parts.GENERATOR));
		assertNull(Parts.stepFor(Parts.DESK));
	}
}
