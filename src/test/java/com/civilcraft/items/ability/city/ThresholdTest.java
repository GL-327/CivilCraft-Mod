package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.UUID;
import org.junit.jupiter.api.Test;

class ThresholdTest {
	private static final UUID A = new UUID(0, 1);
	private static final UUID B = new UUID(0, 2);

	private static Threshold door() {
		return new Threshold(0.7, 3.5);
	}

	@Test
	void whoeverWalksInGoesThroughOnce() {
		Threshold door = door();
		int through = 0;
		for (double at = 2; at > 0; at -= 0.2) {
			through += door.enters(A, at, 0.1, 0) ? 1 : 0;
			door.next();
		}
		assertEquals(1, through);
	}

	@Test
	void itWorksFromBehindAndAtAnySpeed() {
		Threshold door = door();
		assertFalse(door.enters(A, -3, 0, 0));
		assertTrue(door.enters(A, 3, 0, 0), "somebody who flies through in one tick");
		assertFalse(door.enters(B, -0.5, 0, 0));
		assertTrue(door.enters(B, -0.2, 0, 0));
	}

	@Test
	void walkingPastItOrOverItIsNotGoingIn() {
		Threshold door = door();
		assertFalse(door.enters(A, 1, 1.2, 0));
		assertFalse(door.enters(A, 0.1, 1.2, 0));
		assertFalse(door.enters(B, 1, 0, 4));
		assertFalse(door.enters(B, -1, 0, 4));
	}

	@Test
	void whoeverStandsInItHasToStepOutFirst() {
		Threshold door = door();
		assertFalse(door.enters(A, 0.1, 0, 0), "it opened on them");
		door.next();
		assertFalse(door.enters(A, 0.12, 0, 0));
		door.next();
		assertFalse(door.enters(A, 0.6, 0, 0));
		door.next();
		assertTrue(door.enters(A, 0.2, 0, 0));
	}

	@Test
	void whoeverWentAwayIsForgotten() {
		Threshold door = door();
		assertFalse(door.enters(A, 1, 0, 0));
		door.next();
		door.next();
		assertFalse(door.enters(A, -1, 0, 0), "they came back from somewhere else");
	}

	@Test
	void itFitsUnderACeiling() {
		assertEquals(2, Threshold.size(20), 1e-6);
		assertEquals(1.3f, Threshold.size(2), 1e-6);
		assertTrue(Threshold.size(3.6) * 2.16 <= 3.6);
	}
}
