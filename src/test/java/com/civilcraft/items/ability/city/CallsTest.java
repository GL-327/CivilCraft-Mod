package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.UUID;
import org.junit.jupiter.api.Test;

class CallsTest {
	private static final UUID A = new UUID(0, 1);
	private static final UUID B = new UUID(0, 2);

	@Test
	void everyThirdHitOnTheSameTargetIsTheLast() {
		Calls calls = new Calls();
		assertEquals(1, calls.hit(A, 0));
		assertEquals(2, calls.hit(A, 25));
		assertEquals(3, calls.next(A, 50));
		assertEquals(3, calls.hit(A, 50));
		assertEquals(1, calls.hit(A, 75));
	}

	@Test
	void targetsAreCountedApart() {
		Calls calls = new Calls();
		calls.hit(A, 0);
		calls.hit(A, 10);
		assertEquals(1, calls.hit(B, 20));
		assertEquals(3, calls.hit(A, 30));
	}

	@Test
	void aPauseOfMoreThanSixSecondsStartsAgain() {
		Calls calls = new Calls();
		calls.hit(A, 0);
		assertEquals(2, calls.hit(A, Calls.WINDOW));
		assertEquals(1, calls.hit(A, 2L * Calls.WINDOW + 1));
	}

	@Test
	void askingDoesNotCount() {
		Calls calls = new Calls();
		assertEquals(1, calls.next(A, 0));
		assertEquals(1, calls.next(A, 1));
		assertEquals(1, calls.hit(A, 2));
	}

	@Test
	void targetsNobodyHitsAnyMoreAreForgotten() {
		Calls calls = new Calls();
		for (int i = 0; i < 50; i++) {
			calls.hit(new UUID(1, i), i);
		}
		calls.hit(A, 1000);
		assertEquals(1, calls.targets());
	}
}
